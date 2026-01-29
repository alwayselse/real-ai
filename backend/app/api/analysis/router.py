"""
Analysis API Router - Endpoints for LLM Generation + Hallucination Analysis

This module provides HTTP endpoints for:
- Generating text with master LLM
- Running multi-LLM probe analysis
- Retrieving probe execution logs
- Getting analysis summaries
"""
from typing import Optional
from datetime import datetime
import uuid
import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.api.analysis.schemas import (
    GenerateWithProbesRequest,
    GenerateWithProbesResponse,
    AnalysisResultResponse,
    AnalysisSummaryResponse,
    ProbeReportsResponse,
    ProbeReportResponse,
    ProbeSignalResponse,
    ProbeSummaryResponse,
    ConfidenceBreakdownResponse,
    ErrorResponse,
)
from app.db.deps import get_db
from app.db.models.probe_execution_log import ProbeExecutionLog
from app.services.llm_providers.registry import llm_registry
from app.services.multi_llm.orchestrator import run_all_probes_parallel
from app.services.hallucination.claim_extraction import extract_claims
from app.services.verification.overconfidence import detect_overconfidence
from app.services.verification.memory_grounding import check_memory_grounding
from app.services.memory_retrieval import get_effective_memory


router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"],
)


# ============================================================================
# Helper Functions
# ============================================================================

def generate_request_id() -> str:
    """Generate unique request ID."""
    return f"req-{uuid.uuid4().hex[:12]}"


async def run_baseline_detection(answer: str, db: Session, project_id: Optional[int]):
    """
    Run baseline (deterministic) hallucination detection.
    
    Returns:
        dict: Detection results with overconfidence, grounding, etc.
    """
    # Get memory context
    memory = {}
    if project_id:
        memory_dict = get_effective_memory(db, project_id=str(project_id))
        memory = {"project": memory_dict}
    
    # Extract claims
    claims_report = extract_claims(answer)
    
    # Detect overconfidence
    overconfidence_report = detect_overconfidence(answer)
    
    # Check memory grounding
    grounding_report = check_memory_grounding(answer, memory)
    
    return {
        "claims": claims_report.claims,
        "overconfidence": overconfidence_report,
        "grounding": grounding_report,
        "memory": memory,
    }


def calculate_baseline_confidence(overconfidence_detected: bool, memory_grounded: bool) -> float:
    """Calculate baseline confidence score (without probe penalties)."""
    score = 0.5  # Base
    
    if memory_grounded:
        score += 0.3
    else:
        score -= 0.2
    
    if overconfidence_detected:
        score -= 0.2
    
    return max(0.0, min(1.0, score))


# ============================================================================
# API Endpoints
# ============================================================================

@router.post(
    "/generate-with-probes",
    response_model=GenerateWithProbesResponse,
    summary="Generate text with hallucination analysis",
    description="""
    Generate text using a master LLM and optionally run multi-LLM probe analysis.
    
    **Process:**
    1. Generate answer with selected LLM (Gemini/Cloudflare)
    2. Run baseline detection (overconfidence, memory grounding)
    3. Run 3 probes in parallel (if enabled):
       - Probe 1: Claim boundary refinement (Llama-3-8b)
       - Probe 2: Assumption detection (Mistral-7b)
       - Probe 3: Counterexample generation (Llama-3-8b)
    4. Calculate confidence score with penalties
    5. Save full transparency logs to database
    
    **Returns:** Generated text + comprehensive analysis
    """
)
async def generate_with_probes(
    request: GenerateWithProbesRequest,
    db: Session = Depends(get_db)
):
    """
    Main endpoint for text generation with hallucination analysis.
    """
    request_id = generate_request_id()
    start_time = datetime.utcnow()
    
    try:
        # Step 1: Generate answer with master LLM
        print(f"[{request_id}] Generating with model: {request.model_id}")
        
        llm_response = await llm_registry.generate(
            prompt=request.prompt,
            model_id=request.model_id,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )
        
        if not llm_response.success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"LLM generation failed: {llm_response.error}"
            )
        
        answer = llm_response.text
        execution_time_ms = llm_response.execution_time_ms
        
        # Step 2: Run baseline detection
        print(f"[{request_id}] Running baseline detection...")
        baseline_results = await run_baseline_detection(
            answer=answer,
            db=db,
            project_id=request.project_id
        )
        
        baseline_confidence = calculate_baseline_confidence(
            overconfidence_detected=baseline_results["overconfidence"].detected,
            memory_grounded=baseline_results["grounding"].grounded
        )
        
        # Step 3: Run probes if enabled
        analysis_result = None
        if request.run_probes:
            print(f"[{request_id}] Running multi-LLM probes in parallel...")
            
            probe_result = await run_all_probes_parallel(
                answer_text=answer,
                request_id=request_id,
                db=db
            )
            
            # Calculate final confidence with probe penalties
            final_confidence = max(0.0, baseline_confidence - probe_result.confidence_penalty)
            
            # Build probe summaries
            probe_summaries = [
                ProbeSummaryResponse(
                    probe_name=report.probe_name,
                    model_used=report.model_used,
                    execution_time_ms=report.execution_time_ms,
                    signal_count=report.signal_count,
                    success=report.success,
                    reasoning_summary=report.reasoning_summary,
                    error_message=report.error_message if not report.success else None
                )
                for report in probe_result.probe_reports
            ]
            
            # Count signals by type
            signals_by_type = {}
            for report in probe_result.probe_reports:
                if report.success and report.extracted_signals:
                    for signal in report.extracted_signals:
                        signal_type = signal.get("signal_type", "unknown")
                        signals_by_type[signal_type] = signals_by_type.get(signal_type, 0) + 1
            
            # Build analysis response
            analysis_result = AnalysisResultResponse(
                confidence_score=final_confidence,
                confidence_breakdown=ConfidenceBreakdownResponse(
                    base=0.5,
                    memory_grounding=0.3 if baseline_results["grounding"].grounded else -0.2,
                    overconfidence_penalty=-0.2 if baseline_results["overconfidence"].detected else 0.0,
                    multi_llm_penalty=-probe_result.confidence_penalty,
                    final=final_confidence
                ),
                total_signals=probe_result.total_signals,
                signals_by_type=signals_by_type,
                probe_summaries=probe_summaries,
                overconfidence_detected=baseline_results["overconfidence"].detected,
                memory_grounded=baseline_results["grounding"].grounded,
                contradictions_found=0,  # TODO: Implement
                overclaims_found=0,  # TODO: Implement
            )
        
        # Step 4: Build response
        response = GenerateWithProbesResponse(
            answer=answer,
            model=llm_response.model,
            execution_time_ms=execution_time_ms,
            analysis=analysis_result,
            request_id=request_id,
            timestamp=start_time,
            success=True
        )
        
        print(f"[{request_id}] ✅ Complete in {(datetime.utcnow() - start_time).total_seconds():.2f}s")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[{request_id}] ❌ Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get(
    "/{request_id}/summary",
    response_model=AnalysisSummaryResponse,
    summary="Get compact analysis summary",
    description="Retrieve a compact summary of probe execution for a specific request."
)
async def get_analysis_summary(
    request_id: str,
    db: Session = Depends(get_db)
):
    """
    Get compact analysis summary for UI display.
    """
    # Query probe logs
    logs = db.query(ProbeExecutionLog).filter(
        ProbeExecutionLog.request_id == request_id
    ).all()
    
    if not logs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No analysis found for request_id: {request_id}"
        )
    
    # Calculate totals
    total_signals = sum(log.signal_count for log in logs)
    probes_executed = len(logs)
    all_successful = all(log.success == "true" for log in logs)
    
    # Calculate confidence impact
    confidence_penalty = 0.0
    for log in logs:
        if log.success == "true":
            if log.probe_name == "assumption_detection":
                confidence_penalty += log.signal_count * 0.15
            elif log.probe_name == "counterexample_generation":
                confidence_penalty += log.signal_count * 0.20
            elif log.probe_name == "claim_refinement":
                # Need to parse signals to get ambiguity scores
                try:
                    signals = json.loads(log.extracted_signals)
                    for signal in signals:
                        ambiguity = signal.get("ambiguity_score", 0.5)
                        confidence_penalty += ambiguity * 0.1
                except:
                    confidence_penalty += log.signal_count * 0.1
    
    confidence_penalty = min(confidence_penalty, 0.5)
    
    # Build summaries
    probe_summaries = [
        {
            "name": log.probe_name,
            "signals": log.signal_count,
            "success": log.success == "true",
            "execution_time_ms": log.execution_time_ms
        }
        for log in logs
    ]
    
    return AnalysisSummaryResponse(
        request_id=request_id,
        timestamp=logs[0].created_at,
        probes_executed=probes_executed,
        total_signals=total_signals,
        confidence_impact=-confidence_penalty,
        probe_summaries=probe_summaries,
        all_probes_successful=all_successful
    )


@router.get(
    "/{request_id}/probe-reports",
    response_model=ProbeReportsResponse,
    summary="Get detailed probe execution logs",
    description="""
    Retrieve full transparency logs for all probe executions.
    
    Includes:
    - Exact prompts sent to each probe
    - Raw LLM responses
    - Extracted signals with reasoning
    - Execution times and error details
    """
)
async def get_probe_reports(
    request_id: str,
    db: Session = Depends(get_db)
):
    """
    Get full transparency reports for all probes.
    """
    # Query probe logs
    logs = db.query(ProbeExecutionLog).filter(
        ProbeExecutionLog.request_id == request_id
    ).order_by(ProbeExecutionLog.created_at).all()
    
    if not logs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No probe reports found for request_id: {request_id}"
        )
    
    # Build detailed reports
    probe_reports = []
    for log in logs:
        # Parse extracted signals
        signals = []
        try:
            if log.extracted_signals:
                signals_data = json.loads(log.extracted_signals)
                signals = [ProbeSignalResponse(**signal) for signal in signals_data]
        except Exception as e:
            print(f"Warning: Failed to parse signals for {log.probe_name}: {e}")
        
        report = ProbeReportResponse(
            probe_name=log.probe_name,
            model_used=log.model_used,
            execution_time_ms=log.execution_time_ms,
            signal_count=log.signal_count,
            success=log.success == "true",
            prompt_sent=log.prompt_sent,
            raw_response=log.raw_response,
            reasoning_summary=log.reasoning_summary,
            signals=signals,
            created_at=log.created_at,
            error_message=log.error_message if log.success != "true" else None
        )
        probe_reports.append(report)
    
    return ProbeReportsResponse(
        request_id=request_id,
        probe_reports=probe_reports,
        total_probes=len(probe_reports)
    )


@router.get(
    "/health",
    summary="Check analysis service health",
    description="Verify that analysis service and database are operational."
)
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint for analysis service.
    """
    try:
        # Test database connection
        db.execute(text("SELECT 1"))
        
        # Test LLM registry
        models = llm_registry.get_all_available_models()
        
        return {
            "status": "healthy",
            "database": "connected",
            "available_models": len(models),
            "timestamp": datetime.utcnow()
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service unhealthy: {str(e)}"
        )
