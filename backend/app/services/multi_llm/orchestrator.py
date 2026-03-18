"""
Multi-LLM Orchestrator

Runs all 3 probes in parallel and aggregates results.
"""

import asyncio
import uuid
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session

from .claim_refinement import run_claim_refinement_probe
from .assumption_detection import run_assumption_detection_probe
from .counterexample_generation import run_counterexample_generation_probe
from .schemas import ProbeReport, MultiLLMAnalysisResult
from app.db.models.probe_execution_log import ProbeExecutionLog
import json


async def run_all_probes_parallel(
    answer_text: str,
    request_id: str | None = None
) -> MultiLLMAnalysisResult:
    """
    Execute all 3 probes in parallel.
    
    Returns aggregated results with full transparency.
    """
    
    if request_id is None:
        request_id = str(uuid.uuid4())
    
    # Run all 3 probes simultaneously
    probe_results = await asyncio.gather(
        run_claim_refinement_probe(answer_text, request_id),
        run_assumption_detection_probe(answer_text, request_id),
        run_counterexample_generation_probe(answer_text, request_id),
        return_exceptions=True  # Don't fail if one probe fails
    )
    
    # Filter out exceptions
    probe_reports: List[ProbeReport] = []
    for result in probe_results:
        if isinstance(result, Exception):
            # Log error but continue
            print(f"Probe failed with exception: {result}")
            continue
        probe_reports.append(result)
    
    # Calculate total signals
    total_signals = sum(report.signal_count for report in probe_reports)
    
    # Note: confidence_penalty is now calculated in router with length normalization
    # Keeping this for backward compatibility
    confidence_penalty = 0.0
    
    return MultiLLMAnalysisResult(
        request_id=request_id,
        master_answer=answer_text,
        probe_reports=probe_reports,
        total_signals=total_signals,
        confidence_penalty=confidence_penalty,
        executed_at=datetime.utcnow().isoformat()
    )


def calculate_confidence_penalty(
    probe_reports: List[ProbeReport],
    answer_length: int = 0
) -> float:
    """
    Calculate how much multi-LLM signals should reduce confidence.
    
    New formula:
    - Reduced penalty weights (assumptions: 0.08, counterexamples: 0.10)
    - Length normalization: Longer answers get tolerance
    - Max penalty cap: 0.4 (reduced from 0.5)
    """
    
    raw_penalty = 0.0
    
    for report in probe_reports:
        if not report.success:
            continue
        
        # Different probe types with REDUCED penalty weights
        if report.probe_name == "claim_refinement":
            # Ambiguous claims reduce confidence
            for signal in report.extracted_signals:
                if hasattr(signal, 'ambiguity_score'):
                    raw_penalty += signal.ambiguity_score * 0.05  # Reduced from 0.1
        
        elif report.probe_name == "assumption_detection":
            # Each assumption reduces confidence
            raw_penalty += report.signal_count * 0.08  # Reduced from 0.15
        
        elif report.probe_name == "counterexample_generation":
            # Each counterexample reduces confidence
            raw_penalty += report.signal_count * 0.10  # Reduced from 0.2
    
    # Length normalization: Longer answers get more tolerance
    word_count = answer_length // 5  # Rough word count (5 chars per word avg)
    
    if word_count < 20:
        # Short answer (< 100 chars): No reduction - should be precise
        length_factor = 1.0
    elif word_count < 100:
        # Medium answer (100-500 chars): Slight reduction
        length_factor = 0.85
    else:
        # Long answer (> 500 chars): More tolerance for complexity
        length_factor = 0.70
    
    # Apply length adjustment
    adjusted_penalty = raw_penalty * length_factor
    
    # Cap penalty at 0.4 (reduced from 0.5)
    return min(adjusted_penalty, 0.4)


def save_probe_reports_to_db(
    db: Session,
    probe_reports: List[ProbeReport],
    request_id: str
) -> None:
    """
    Save probe execution logs to database for transparency.
    """
    
    try:
        for report in probe_reports:
            # Serialize signals to JSON
            signals_json = json.dumps([
                {
                    "signal_type": s.signal_type,
                    "claim_text": s.claim_text,
                    "reason": s.reason,
                    "confidence": s.confidence,
                    **({"ambiguity_score": s.ambiguity_score} if hasattr(s, 'ambiguity_score') else {}),
                    **({"assumption_text": s.assumption_text} if hasattr(s, 'assumption_text') else {}),
                    **({"counterexample_text": s.counterexample_text} if hasattr(s, 'counterexample_text') else {})
                }
                for s in report.extracted_signals
            ])
            
            log = ProbeExecutionLog(
                request_id=request_id,
                probe_name=report.probe_name,
                model_used=report.model_used,
                prompt_sent=report.prompt_sent,
                raw_response=report.raw_response,
                execution_time_ms=report.execution_time_ms,
                signal_count=report.signal_count,
                reasoning_summary=report.reasoning_summary,
                extracted_signals=signals_json,
                success="true" if report.success else "false",
                error_message=report.error_message
            )
            
            db.add(log)
        
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Failed to save probe reports: {e}")
        # Don't raise - allow the main response to continue even if logging fails


async def analyze_with_probes(
    db: Session,
    answer_text: str,
    request_id: str | None = None
) -> MultiLLMAnalysisResult:
    """
    Main entry point for multi-LLM analysis.
    
    Runs all probes, saves results, and returns aggregated analysis.
    """
    
    # Run probes in parallel
    result = await run_all_probes_parallel(answer_text, request_id)
    
    # Save to database
    save_probe_reports_to_db(db, result.probe_reports, result.request_id)
    
    return result
