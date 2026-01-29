from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class ProbeSignal(BaseModel):
    """
    A single signal detected by a probe.
    Does NOT represent truth or correctness.
    """
    signal_type: str  # "ambiguous_claim", "assumption", "counterexample", etc.
    claim_text: str
    reason: str
    confidence: float  # 0-1, probe's confidence in detecting this signal
    span_start: Optional[int] = None
    span_end: Optional[int] = None


class ProbeReport(BaseModel):
    """
    Complete execution report for a single probe.
    Provides full transparency and auditability.
    """
    probe_name: str
    model_used: str
    execution_time_ms: int
    
    # Full transparency
    prompt_sent: str
    raw_response: str
    
    # Structured output
    extracted_signals: List[ProbeSignal]
    signal_count: int
    reasoning_summary: str
    
    # Metadata
    success: bool
    error_message: Optional[str] = None


class MultiLLMAnalysisResult(BaseModel):
    """
    Aggregated results from all probes.
    """
    request_id: str
    master_answer: str
    
    probe_reports: List[ProbeReport]
    total_signals: int
    
    # Impact on confidence
    confidence_penalty: float  # How much multi-LLM reduces confidence
    
    executed_at: str


class ClaimRefinementSignal(ProbeSignal):
    """Signal from Probe 1: Claim boundary refinement"""
    ambiguity_score: float = 0.0  # 0-1


class AssumptionSignal(ProbeSignal):
    """Signal from Probe 2: Unstated assumption detection"""
    assumption_text: str = ""


class CounterexampleSignal(ProbeSignal):
    """Signal from Probe 3: Plausible counterexample"""
    counterexample_text: str = ""
