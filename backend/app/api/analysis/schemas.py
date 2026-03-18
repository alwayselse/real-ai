"""
Analysis API Schemas - Request and Response Models

Defines all Pydantic models for the analysis API endpoints.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


# ============================================================================
# Request Models
# ============================================================================

class GenerateWithProbesRequest(BaseModel):
    """Request model for generating text with hallucination analysis."""
    
    prompt: str = Field(
        ...,
        description="User prompt for LLM generation",
        min_length=1,
        max_length=10000,
        example="Explain how neural networks work"
    )
    
    model_id: str = Field(
        default="gemini-3-flash-preview",
        description="LLM model to use for generation",
        example="gemini-3-flash-preview"
    )
    
    run_probes: bool = Field(
        default=True,
        description="Whether to run multi-LLM probe analysis"
    )
    
    project_id: Optional[int] = Field(
        default=None,
        description="Project ID for memory context"
    )
    
    session_id: Optional[str] = Field(
        default=None,
        description="Session ID for session-specific memory"
    )
    
    domain: str = Field(
        default="general",
        description="Domain/category for trust tracking",
        example="tech"
    )
    
    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="LLM temperature (0=deterministic, 2=creative)"
    )
    
    max_tokens: int = Field(
        default=500,
        ge=10,
        le=2000,
        description="Maximum tokens in response"
    )


# ============================================================================
# Response Models - Probe Signals
# ============================================================================

class ProbeSignalResponse(BaseModel):
    """Individual signal detected by a probe."""
    
    signal_type: str = Field(..., example="ambiguous_claim")
    claim_text: Optional[str] = Field(None, example="Neural networks always work better")
    reason: str = Field(..., example="Ambiguous scope of 'always'")
    confidence: float = Field(..., ge=0.0, le=1.0, example=0.8)
    
    # Probe-specific fields
    ambiguity_score: Optional[float] = Field(None, ge=0.0, le=1.0)
    assumption_text: Optional[str] = None
    counterexample_text: Optional[str] = None


class ProbeSummaryResponse(BaseModel):
    """Summary of a single probe execution."""
    
    probe_name: str = Field(..., example="claim_refinement")
    model_used: str = Field(..., example="@cf/meta/llama-3-8b-instruct")
    execution_time_ms: int = Field(..., example=8885)
    signal_count: int = Field(..., ge=0, example=3)
    success: bool = Field(..., example=True)
    reasoning_summary: Optional[str] = Field(
        None,
        example="Detected 3 ambiguous claims with avg ambiguity 0.80"
    )
    error_message: Optional[str] = None


class ProbeReportResponse(BaseModel):
    """Detailed probe execution report."""
    
    probe_name: str
    model_used: str
    execution_time_ms: int
    signal_count: int
    success: bool
    
    # Transparency fields
    prompt_sent: str = Field(..., description="Exact prompt sent to probe LLM")
    raw_response: str = Field(..., description="Raw LLM response")
    reasoning_summary: Optional[str] = None
    
    # Extracted signals
    signals: List[ProbeSignalResponse] = Field(default_factory=list)
    
    # Metadata
    created_at: datetime
    error_message: Optional[str] = None


# ============================================================================
# Response Models - Analysis Results
# ============================================================================

class EvaluatorResultResponse(BaseModel):
    """Single AI evaluator result (0-100 score with reasoning)."""
    
    evaluator: str = Field(..., description="Evaluator name", example="Factual Accuracy")
    model: str = Field(..., description="Model used for this evaluation", example="@cf/meta/llama-3.3-70b-instruct-fp8-fast")
    score: int = Field(..., ge=0, le=100, description="Raw score 0-100", example=85)
    reasoning: str = Field(..., description="Evaluation reasoning", example="Answer provides a clear, verifiable fact with no ambiguity.")


class ConfidenceBreakdownResponse(BaseModel):
    """Breakdown of confidence score components."""
    
    # Mathematical fields (deprecated, kept for backward compatibility)
    base: Optional[float] = Field(None, description="[Deprecated] Base confidence score")
    memory_grounding: Optional[float] = Field(None, description="[Deprecated] Memory grounding adjustment")
    overconfidence_penalty: Optional[float] = Field(None, description="[Deprecated] Overconfidence detection penalty")
    multi_llm_penalty: Optional[float] = Field(None, description="[Deprecated] Multi-LLM probe penalty")
    length_factor: Optional[float] = Field(None, description="[Deprecated] Length normalization factor")
    
    # AI-based scoring
    final: float = Field(..., ge=0.0, le=1.0, description="Final confidence score (0.0-1.0)")
    explanation: str = Field(..., description="Combined AI evaluation explanation")
    evaluations: Optional[List[EvaluatorResultResponse]] = Field(None, description="3 AI evaluator results")



class AnalysisResultResponse(BaseModel):
    """Complete analysis result with signals and scores."""
    
    confidence_score: float = Field(..., ge=0.0, le=1.0, example=0.45)
    confidence_breakdown: ConfidenceBreakdownResponse
    
    total_signals: int = Field(..., ge=0, example=8)
    signals_by_type: Dict[str, int] = Field(
        ...,
        example={
            "ambiguous_claim": 2,
            "assumption": 3,
            "counterexample": 3
        }
    )
    
    probe_summaries: List[ProbeSummaryResponse] = Field(default_factory=list)
    
    # Baseline detection results
    overconfidence_detected: bool = Field(..., example=True)
    memory_grounded: bool = Field(..., example=False)
    contradictions_found: int = Field(..., ge=0, example=0)
    overclaims_found: int = Field(..., ge=0, example=2)
    relevant_context_count: int = Field(default=0, ge=0, example=3, description="Number of relevant past conversations retrieved")


class GenerateWithProbesResponse(BaseModel):
    """Complete response for text generation with analysis."""
    
    # Generated content
    answer: str = Field(..., description="Generated text from master LLM")
    model: str = Field(..., example="gemini-3-flash-preview")
    execution_time_ms: int = Field(..., example=3500)
    
    # Analysis results (if probes were run)
    analysis: Optional[AnalysisResultResponse] = None
    
    # Request tracking
    request_id: str = Field(..., example="req-789")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Status
    success: bool = Field(True)
    error: Optional[str] = None


# ============================================================================
# Response Models - Report Retrieval
# ============================================================================

class AnalysisSummaryResponse(BaseModel):
    """Compact summary of analysis for UI display."""
    
    request_id: str
    timestamp: datetime
    
    # Probe execution info
    probes_executed: int = Field(..., ge=0, example=3)
    total_signals: int = Field(..., ge=0, example=8)
    confidence_impact: float = Field(..., example=-0.35)
    
    # Quick summaries
    probe_summaries: List[Dict[str, Any]] = Field(
        ...,
        example=[
            {"name": "claim_refinement", "signals": 2, "success": True},
            {"name": "assumption_detection", "signals": 3, "success": True},
            {"name": "counterexample_generation", "signals": 3, "success": True}
        ]
    )
    
    # Status
    all_probes_successful: bool = Field(..., example=True)


class ProbeReportsResponse(BaseModel):
    """Full transparency reports for all probes."""
    
    request_id: str
    probe_reports: List[ProbeReportResponse] = Field(default_factory=list)
    total_probes: int = Field(..., ge=0)


# ============================================================================
# Error Response
# ============================================================================

class ErrorResponse(BaseModel):
    """Standard error response."""
    
    success: bool = Field(False)
    error: str = Field(..., example="Invalid request parameters")
    detail: Optional[str] = Field(None, example="Model 'invalid-model' not found")
    request_id: Optional[str] = None
