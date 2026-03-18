"""
Trust Metrics API - Dashboard and monitoring endpoints.
"""
from typing import Optional, List, Dict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from pydantic import BaseModel, Field

from app.db.deps import get_db
from app.db.models.trust_event import TrustEvent
from app.db.models.output_event import OutputEvent
from app.db.models.conversation_log import ConversationLog


router = APIRouter(
    prefix="/trust",
    tags=["trust"],
)


# ============================================================================
# Schemas
# ============================================================================

class TrustRateMetrics(BaseModel):
    """Trust rate metrics for a specific dimension."""
    total_events: int
    positive_events: int
    negative_events: int
    trust_rate: float = Field(..., ge=0.0, le=1.0, description="Positive events / Total events")


class TrustMetricsResponse(BaseModel):
    """Overall trust metrics dashboard."""
    
    # Time window
    window: str = Field(..., example="30d")
    start_date: Optional[datetime]
    end_date: datetime
    
    # Overall metrics
    total_conversations: int
    total_trust_events: int
    average_confidence: float
    
    # Trust rates by dimension
    model_trust: Optional[TrustRateMetrics] = None
    domain_trust: Optional[TrustRateMetrics] = None
    
    # Error analysis
    high_risk_outputs: int = Field(..., description="Outputs with confidence < 0.3")
    contradictions_found: int
    overclaims_found: int
    
    # Signal breakdown
    total_signals: int
    signals_by_type: Dict[str, int]


class ModelTrustMetrics(BaseModel):
    """Trust metrics for a specific model."""
    model_id: str
    total_uses: int
    average_confidence: float
    total_signals: int
    trust_rate: float


class DomainTrustMetrics(BaseModel):
    """Trust metrics for a specific domain."""
    domain: str
    total_uses: int
    average_confidence: float
    total_signals: int
    trust_rate: float


class TrustTrendPoint(BaseModel):
    """A single point in trust trend over time."""
    date: str
    trust_rate: float
    total_events: int


class TrustTrendsResponse(BaseModel):
    """Trust trends over time."""
    window: str
    data_points: List[TrustTrendPoint]


# ============================================================================
# Helper Functions
# ============================================================================

def parse_window(window: str) -> Optional[datetime]:
    """Parse time window string (e.g., '7d', '30d', '90d') to start datetime."""
    if window == "all":
        return None
    
    try:
        if window.endswith("d"):
            days = int(window[:-1])
            return datetime.utcnow() - timedelta(days=days)
        elif window.endswith("h"):
            hours = int(window[:-1])
            return datetime.utcnow() - timedelta(hours=hours)
    except ValueError:
        pass
    
    return None


# ============================================================================
# API Endpoints
# ============================================================================

@router.get("/metrics", response_model=TrustMetricsResponse)
def get_trust_metrics(
    window: str = "30d",
    model_id: Optional[str] = None,
    domain: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get overall trust metrics dashboard.
    
    **Time Windows:**
    - `7d` - Last 7 days
    - `30d` - Last 30 days (default)
    - `90d` - Last 90 days
    - `all` - All time
    
    **Filters:**
    - `model_id`: Filter by specific model
    - `domain`: Filter by specific domain
    """
    start_date = parse_window(window)
    end_date = datetime.utcnow()
    
    # Base query for conversations
    conv_query = db.query(ConversationLog)
    if start_date:
        conv_query = conv_query.filter(ConversationLog.created_at >= start_date)
    if model_id:
        conv_query = conv_query.filter(ConversationLog.model_id == model_id)
    if domain:
        conv_query = conv_query.filter(ConversationLog.domain == domain)
    
    # Count total conversations
    total_conversations = conv_query.count()
    
    # Calculate average confidence
    avg_confidence = conv_query.filter(
        ConversationLog.confidence_score.isnot(None)
    ).with_entities(
        func.avg(ConversationLog.confidence_score)
    ).scalar() or 0.0
    
    # Count high-risk outputs (confidence < 0.3)
    high_risk_outputs = conv_query.filter(
        ConversationLog.confidence_score < 0.3
    ).count()
    
    # Sum contradictions and overclaims (stored as integers in conversation_log)
    # Note: These are currently always 0, but will be populated once contradiction detection is integrated
    total_signals = conv_query.with_entities(
        func.sum(ConversationLog.total_signals)
    ).scalar() or 0
    
    # Aggregate signals by type
    signals_by_type = {
        "ambiguous_claim": conv_query.with_entities(func.sum(ConversationLog.ambiguous_claims)).scalar() or 0,
        "assumption": conv_query.with_entities(func.sum(ConversationLog.assumptions_detected)).scalar() or 0,
        "counterexample": conv_query.with_entities(func.sum(ConversationLog.counterexamples_found)).scalar() or 0,
    }
    
    # Count contradictions and overclaims
    # TODO: Add these columns to conversation_log model
    contradictions_found = 0
    overclaims_found = 0
    
    # Query trust events
    trust_query = db.query(TrustEvent)
    if start_date:
        trust_query = trust_query.filter(TrustEvent.created_at >= start_date)
    if model_id:
        trust_query = trust_query.filter(TrustEvent.model_name == model_id)
    if domain:
        trust_query = trust_query.filter(TrustEvent.domain == domain)
    
    total_trust_events = trust_query.count()
    
    # Calculate model trust rate
    model_trust = None
    if model_id:
        positive = trust_query.filter(TrustEvent.event_type == "trust").count()
        negative = trust_query.filter(TrustEvent.event_type == "distrust").count()
        total = positive + negative
        
        if total > 0:
            model_trust = TrustRateMetrics(
                total_events=total,
                positive_events=positive,
                negative_events=negative,
                trust_rate=positive / total
            )
    
    # Calculate domain trust rate
    domain_trust = None
    if domain:
        positive = trust_query.filter(TrustEvent.event_type == "trust").count()
        negative = trust_query.filter(TrustEvent.event_type == "distrust").count()
        total = positive + negative
        
        if total > 0:
            domain_trust = TrustRateMetrics(
                total_events=total,
                positive_events=positive,
                negative_events=negative,
                trust_rate=positive / total
            )
    
    return TrustMetricsResponse(
        window=window,
        start_date=start_date,
        end_date=end_date,
        total_conversations=total_conversations,
        total_trust_events=total_trust_events,
        average_confidence=float(avg_confidence),
        model_trust=model_trust,
        domain_trust=domain_trust,
        high_risk_outputs=high_risk_outputs,
        contradictions_found=contradictions_found,
        overclaims_found=overclaims_found,
        total_signals=total_signals,
        signals_by_type=signals_by_type
    )


@router.get("/models", response_model=List[ModelTrustMetrics])
def get_model_trust_metrics(
    window: str = "30d",
    db: Session = Depends(get_db)
):
    """
    Get trust metrics grouped by model.
    
    Shows which models are most reliable.
    """
    start_date = parse_window(window)
    
    conv_query = db.query(ConversationLog)
    if start_date:
        conv_query = conv_query.filter(ConversationLog.created_at >= start_date)
    
    # Group by model and aggregate
    results = conv_query.with_entities(
        ConversationLog.model_id,
        func.count(ConversationLog.id).label("total_uses"),
        func.avg(ConversationLog.confidence_score).label("avg_confidence"),
        func.sum(ConversationLog.total_signals).label("total_signals")
    ).group_by(ConversationLog.model_id).all()
    
    model_metrics = []
    for row in results:
        # Calculate trust rate (placeholder - based on confidence)
        trust_rate = float(row.avg_confidence) if row.avg_confidence else 0.5
        
        model_metrics.append(ModelTrustMetrics(
            model_id=row.model_id,
            total_uses=row.total_uses,
            average_confidence=float(row.avg_confidence) if row.avg_confidence else 0.0,
            total_signals=int(row.total_signals) if row.total_signals else 0,
            trust_rate=trust_rate
        ))
    
    # Sort by total uses
    model_metrics.sort(key=lambda x: x.total_uses, reverse=True)
    
    return model_metrics


@router.get("/domains", response_model=List[DomainTrustMetrics])
def get_domain_trust_metrics(
    window: str = "30d",
    db: Session = Depends(get_db)
):
    """
    Get trust metrics grouped by domain.
    
    Shows which domains have the most/least reliable outputs.
    """
    start_date = parse_window(window)
    
    conv_query = db.query(ConversationLog)
    if start_date:
        conv_query = conv_query.filter(ConversationLog.created_at >= start_date)
    
    # Group by domain and aggregate
    results = conv_query.with_entities(
        ConversationLog.domain,
        func.count(ConversationLog.id).label("total_uses"),
        func.avg(ConversationLog.confidence_score).label("avg_confidence"),
        func.sum(ConversationLog.total_signals).label("total_signals")
    ).group_by(ConversationLog.domain).all()
    
    domain_metrics = []
    for row in results:
        # Calculate trust rate (placeholder - based on confidence)
        trust_rate = float(row.avg_confidence) if row.avg_confidence else 0.5
        
        domain_metrics.append(DomainTrustMetrics(
            domain=row.domain,
            total_uses=row.total_uses,
            average_confidence=float(row.avg_confidence) if row.avg_confidence else 0.0,
            total_signals=int(row.total_signals) if row.total_signals else 0,
            trust_rate=trust_rate
        ))
    
    # Sort by total uses
    domain_metrics.sort(key=lambda x: x.total_uses, reverse=True)
    
    return domain_metrics


@router.get("/trends", response_model=TrustTrendsResponse)
def get_trust_trends(
    window: str = "30d",
    model_id: Optional[str] = None,
    domain: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get trust trends over time (daily aggregates).
    
    Useful for visualization/charts showing trust improving/degrading.
    """
    start_date = parse_window(window)
    if not start_date:
        start_date = datetime.utcnow() - timedelta(days=30)
    
    conv_query = db.query(ConversationLog)
    conv_query = conv_query.filter(ConversationLog.created_at >= start_date)
    
    if model_id:
        conv_query = conv_query.filter(ConversationLog.model_id == model_id)
    if domain:
        conv_query = conv_query.filter(ConversationLog.domain == domain)
    
    # Group by date and calculate daily average confidence
    results = conv_query.with_entities(
        func.date(ConversationLog.created_at).label("date"),
        func.avg(ConversationLog.confidence_score).label("avg_confidence"),
        func.count(ConversationLog.id).label("total")
    ).group_by(func.date(ConversationLog.created_at)).order_by("date").all()
    
    data_points = []
    for row in results:
        data_points.append(TrustTrendPoint(
            date=row.date.isoformat() if row.date else "",
            trust_rate=float(row.avg_confidence) if row.avg_confidence else 0.0,
            total_events=row.total
        ))
    
    return TrustTrendsResponse(
        window=window,
        data_points=data_points
    )
