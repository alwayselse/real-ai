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
from app.services.multi_llm.confidence_explainer import calculate_ai_confidence_score
from app.db.deps import get_db
from app.db.models.probe_execution_log import ProbeExecutionLog
from app.db.models.conversation_log import ConversationLog
from app.services.llm_providers.registry import llm_registry
from app.services.multi_llm.orchestrator import run_all_probes_parallel
from app.services.hallucination.claim_extraction import extract_claims
from app.services.verification.overconfidence import detect_overconfidence
from app.services.verification.memory_grounding import check_memory_grounding
from app.services.memory_retrieval import get_effective_memory
from app.services.hallucination.memory_contradiction import check_memory_contradictions
from app.services.hallucination.overclaim import classify_overclaims
from app.core.pricing import calculate_cost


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
        dict: Detection results with overconfidence, grounding, contradictions, overclaims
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
    
    # Check memory contradictions
    contradictions_report = check_memory_contradictions(claims_report.claims, memory)
    
    # Classify overclaims
    overclaims_report = classify_overclaims(claims_report.claims, memory, overconfidence_report)
    
    return {
        "claims": claims_report.claims,
        "overconfidence": overconfidence_report,
        "grounding": grounding_report,
        "contradictions": contradictions_report,
        "overclaims": overclaims_report,
        "memory": memory,
    }


def calculate_baseline_confidence(
    overconfidence_detected: bool, 
    memory_grounded: bool,
    has_memory_context: bool = False
) -> float:
    """Calculate baseline confidence score (without probe penalties).
    
    New formula:
    - Base: 0.7 (increased from 0.5)
    - Memory bonus: +0.2 if grounded
    - Memory penalty: -0.1 if not grounded (ONLY if memory context exists)
    - Overconfidence penalty: -0.15 if detected
    """
    score = 0.7  # Increased base confidence
    
    # Memory scoring: Only apply penalty if memory context was provided
    if memory_grounded:
        score += 0.2  # Grounded in memory = bonus
    elif has_memory_context:
        score -= 0.1  # Not grounded but memory exists = small penalty
    # else: No memory context = no penalty (neutral)
    
    if overconfidence_detected:
        score -= 0.15  # Reduced from 0.2
    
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
        # Step 0: Session management - create or load session
        from app.services.session_manager import SessionManager
        session_manager = SessionManager(db)
        
        if request.session_id:
            # Check if session exists, create if not
            session = session_manager.get_session(request.session_id)
            if not session:
                print(f"[{request_id}] Creating new session: {request.session_id}")
                session_manager.create_session(
                    title="New Conversation",
                    is_temporary=False,
                    session_id=request.session_id
                )
            
            # Get turn number for this message
            turn_number = session_manager.get_next_turn_number(request.session_id)
        else:
            turn_number = None
        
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
        
        # Step 1.5: Retrieve relevant session context (if session_id provided)
        relevant_context = []
        if request.session_id:
            try:
                from app.services.embeddings import CloudflareEmbeddingGenerator, SessionChatEmbeddings
                from app.core.config import settings
                
                embedding_gen = CloudflareEmbeddingGenerator(
                    account_id=settings.CLOUDFLARE_ACCOUNT_ID,
                    api_token=settings.CLOUDFLARE_API_TOKEN
                )
                session_embeddings = SessionChatEmbeddings(db, embedding_gen)
                
                relevant_context = await session_embeddings.search_relevant_turns(
                    session_id=request.session_id,
                    query=request.prompt,
                    top_k=3,
                    similarity_threshold=0.7
                )
                
                if relevant_context:
                    print(f"[{request_id}] Found {len(relevant_context)} relevant context turns")
            except Exception as e:
                print(f"[{request_id}] Warning: Context retrieval failed: {e}")
        
        # Step 2: Run baseline detection
        print(f"[{request_id}] Running baseline detection...")
        baseline_results = await run_baseline_detection(
            answer=answer,
            db=db,
            project_id=request.project_id
        )
        
        # Check if memory context was provided
        has_memory_context = bool(request.project_id and baseline_results["memory"])
        
        # Step 3: Run probes if enabled
        analysis_result = None
        if request.run_probes:
            print(f"[{request_id}] Running multi-LLM probes in parallel...")
            
            probe_result = await run_all_probes_parallel(
                answer_text=answer,
                request_id=request_id
            )
            
            # Save probe logs to database
            from app.services.multi_llm.orchestrator import save_probe_reports_to_db
            save_probe_reports_to_db(db, probe_result.probe_reports, request_id)
            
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
            
            # Count signals by type for AI scorer
            signals_by_type = {}
            for report in probe_result.probe_reports:
                if report.success and report.extracted_signals:
                    for signal in report.extracted_signals:
                        signal_type = signal.signal_type
                        if signal_type not in signals_by_type:
                            signals_by_type[signal_type] = []
                        signals_by_type[signal_type].append({
                            "claim": signal.claim_text,
                            "reasoning": signal.reason  # Fixed: use 'reason' not 'reasoning'
                        })
            
            # Calculate AI-based confidence score with 3 evaluators
            print(f"[{request_id}] Calculating AI confidence score with 3 rotating evaluators...")
            ai_scoring = await calculate_ai_confidence_score(
                query=request.prompt,
                answer=answer,
                signals_by_type=signals_by_type
            )
            
            final_confidence = ai_scoring["confidence"]
            confidence_explanation = ai_scoring["explanation"]
            evaluations = ai_scoring["evaluations"]
            
            # Convert signals_by_type back to count format for response
            signals_count_by_type = {}
            for signal_type, signals in signals_by_type.items():
                signals_count_by_type[signal_type] = len(signals)
            
            # Build analysis response with AI evaluations
            analysis_result = AnalysisResultResponse(
                confidence_score=final_confidence,
                confidence_breakdown=ConfidenceBreakdownResponse(
                    base=None,  # No longer using mathematical baseline
                    memory_grounding=None,  # No longer using math adjustments
                    overconfidence_penalty=None,  # No longer using penalties
                    multi_llm_penalty=None,  # No longer using penalties
                    length_factor=None,  # No longer using length normalization
                    final=final_confidence,
                    explanation=confidence_explanation,
                    evaluations=evaluations  # New: 3 AI evaluator results
                ),
                total_signals=probe_result.total_signals,
                signals_by_type=signals_count_by_type,
                probe_summaries=probe_summaries,
                overconfidence_detected=baseline_results["overconfidence"].detected,
                memory_grounded=baseline_results["grounding"].grounded,
                contradictions_found=len(baseline_results["contradictions"].contradictions),
                overclaims_found=len(baseline_results["overclaims"].overclaims),
                relevant_context_count=len(relevant_context)
            )
        
        # Step 4: Store conversation turn with embedding (async)
        if request.session_id:
            try:
                from app.services.embeddings import CloudflareEmbeddingGenerator, SessionChatEmbeddings
                from app.core.config import settings
                
                embedding_gen = CloudflareEmbeddingGenerator(
                    account_id=settings.CLOUDFLARE_ACCOUNT_ID,
                    api_token=settings.CLOUDFLARE_API_TOKEN
                )
                session_embeddings = SessionChatEmbeddings(db, embedding_gen)
                
                turn_number = session_embeddings.get_next_turn_number(request.session_id)
                await session_embeddings.store_conversation_turn(
                    session_id=request.session_id,
                    turn_number=turn_number,
                    user_query=request.prompt,
                    ai_response=answer,
                    conversation_id=request_id
                )
                print(f"[{request_id}] Stored conversation turn #{turn_number} with embedding")
            except Exception as e:
                print(f"[{request_id}] Warning: Failed to store embedding: {e}")
        
        # Step 5: Calculate cost
        estimated_cost = calculate_cost(
            model_id=request.model_id,
            input_tokens=llm_response.input_tokens,
            output_tokens=llm_response.output_tokens,
            provider=llm_response.provider
        )
        
        # Step 6: Save conversation log for analytics
        conversation_log = ConversationLog(
            request_id=request_id,
            session_id=request.session_id,
            turn_number=turn_number,
            project_id=str(request.project_id) if request.project_id else None,
            model_id=request.model_id,
            provider=llm_response.model.split("/")[0] if "/" in llm_response.model else "unknown",
            user_query=request.prompt,
            ai_answer=answer,
            execution_time_ms=execution_time_ms,
            probes_enabled="true" if request.run_probes else "false",
            confidence_score=analysis_result.confidence_score if analysis_result else None,
            total_signals=analysis_result.total_signals if analysis_result else 0,
            ambiguous_claims=analysis_result.signals_by_type.get("ambiguous_claim", 0) if analysis_result else 0,
            assumptions_detected=analysis_result.signals_by_type.get("assumption", 0) if analysis_result else 0,
            counterexamples_found=analysis_result.signals_by_type.get("counterexample", 0) if analysis_result else 0,
            overconfidence_detected="true" if (analysis_result and analysis_result.overconfidence_detected) else "false",
            memory_grounded="true" if (analysis_result and analysis_result.memory_grounded) else "false",
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            domain=request.domain,
            # Token usage and cost
            input_tokens=llm_response.input_tokens,
            output_tokens=llm_response.output_tokens,
            total_tokens=llm_response.total_tokens,
            estimated_cost_usd=estimated_cost,
        )
        
        db.add(conversation_log)
        
        try:
            db.commit()
            
            # Step 6.5: Update session metadata (message count, last_message_at, auto-generate title)
            if request.session_id:
                session_manager.increment_message_count(request.session_id)
                
                # Auto-generate title from first message
                session = session_manager.get_session(request.session_id)
                if session and session.message_count == 1 and session.title == "New Conversation":
                    session_manager.auto_generate_title(request.session_id)
                    print(f"[{request_id}] Auto-generated session title")
                    
        except Exception as e:
            db.rollback()
            print(f"[{request_id}] Warning: Failed to save conversation log: {e}")
            # Continue anyway - the response is valid even if logging fails
        
        # Step 7: Build response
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
