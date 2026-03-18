"""
Analytics API Router

Provides endpoints for researchers and developers to analyze AI usage:
- Conversation logs with filtering and pagination
- Performance statistics and trends
- Model comparison analytics
- Data export capabilities
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timedelta
from typing import Optional
import io
import csv

from app.db.deps import get_db
from app.db.models.conversation_log import ConversationLog
from app.db.models.probe_execution_log import ProbeExecutionLog
from app.db.models.trust_event import TrustEvent


router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/conversations")
def list_conversations(
    db: Session = Depends(get_db),
    limit: int = Query(50, le=500),
    offset: int = Query(0, ge=0),
    project_id: Optional[str] = None,
    session_id: Optional[str] = None,
    model_id: Optional[str] = None,
    min_confidence: Optional[float] = None,
    max_confidence: Optional[float] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    sort_by: Optional[str] = Query("created_at", regex="^(created_at|confidence_score|total_signals|execution_time_ms)$"),
    sort_order: Optional[str] = Query("desc", regex="^(asc|desc)$"),
):
    """
    Get paginated list of all conversations with filters and sorting.
    
    **Use Case:** Main analytics table showing all interactions
    
    **Filters:**
    - project_id: Filter by project
    - session_id: Filter by session
    - model_id: Filter by specific model
    - min_confidence/max_confidence: Confidence range
    - start_date/end_date: Date range
    """
    query = db.query(ConversationLog)
    
    # Apply filters
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    if session_id:
        query = query.filter(ConversationLog.session_id == session_id)
    if model_id:
        query = query.filter(ConversationLog.model_id == model_id)
    if min_confidence is not None:
        query = query.filter(ConversationLog.confidence_score >= min_confidence)
    if max_confidence is not None:
        query = query.filter(ConversationLog.confidence_score <= max_confidence)
    if start_date:
        query = query.filter(ConversationLog.created_at >= start_date)
    if end_date:
        query = query.filter(ConversationLog.created_at <= end_date)
    
    # Get total count
    total = query.count()
    
    # Apply sorting
    sort_column = getattr(ConversationLog, sort_by)
    if sort_order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(sort_column)
    
    # Get paginated results
    conversations = (
        query.offset(offset)
        .limit(limit)
        .all()
    )
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "conversations": [
            {
                "id": conv.id,
                "request_id": conv.request_id,
                "timestamp": conv.created_at,
                "model_id": conv.model_id,
                "provider": conv.provider,
                "user_query": conv.user_query[:200] + "..." if len(conv.user_query) > 200 else conv.user_query,
                "ai_answer": conv.ai_answer[:200] + "..." if len(conv.ai_answer) > 200 else conv.ai_answer,
                "confidence_score": conv.confidence_score,
                "total_signals": conv.total_signals,
                "execution_time_ms": conv.execution_time_ms,
                "probes_enabled": conv.probes_enabled == "true",
                "overconfidence_detected": conv.overconfidence_detected == "true",
                "memory_grounded": conv.memory_grounded == "true",
                "session_id": conv.session_id,
                "project_id": conv.project_id,
            }
            for conv in conversations
        ]
    }


@router.get("/filter-options")
def get_filter_options(
    db: Session = Depends(get_db)
):
    """
    Get available filter options for building frontend dropdowns.
    
    **Returns:** Lists of unique models, projects, sessions, providers, domains
    
    **Use Case:** Populate filter dropdowns in the UI
    """
    # Get distinct values
    models = db.query(ConversationLog.model_id).distinct().all()
    providers = db.query(ConversationLog.provider).distinct().all()
    projects = db.query(ConversationLog.project_id).filter(
        ConversationLog.project_id.isnot(None)
    ).distinct().all()
    domains = db.query(ConversationLog.domain).filter(
        ConversationLog.domain.isnot(None)
    ).distinct().all()
    
    return {
        "models": sorted([m[0] for m in models if m[0]]),
        "providers": sorted([p[0] for p in providers if p[0]]),
        "projects": sorted([p[0] for p in projects if p[0]]),
        "domains": sorted([d[0] for d in domains if d[0]]),
    }


@router.get("/conversations/{request_id}")
def get_conversation_detail(
    request_id: str,
    db: Session = Depends(get_db)
):
    """
    Get full details of a specific conversation including probe logs.
    
    **Use Case:** Drill-down view when researcher clicks on a row
    
    **Returns:**
    - Full conversation details
    - Associated probe execution logs
    - Related trust events
    """
    conversation = db.query(ConversationLog).filter(
        ConversationLog.request_id == request_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Get related probe logs
    probe_logs = db.query(ProbeExecutionLog).filter(
        ProbeExecutionLog.request_id == request_id
    ).all()
    
    # Get related trust events
    trust_events = db.query(TrustEvent).filter(
        TrustEvent.request_id == request_id
    ).all()
    
    return {
        "conversation": {
            "id": conversation.id,
            "request_id": conversation.request_id,
            "timestamp": conversation.created_at,
            "model_id": conversation.model_id,
            "provider": conversation.provider,
            "user_query": conversation.user_query,
            "ai_answer": conversation.ai_answer,
            "confidence_score": conversation.confidence_score,
            "total_signals": conversation.total_signals,
            "execution_time_ms": conversation.execution_time_ms,
            "probes_enabled": conversation.probes_enabled == "true",
            "domain": conversation.domain,
            "temperature": conversation.temperature,
            "max_tokens": conversation.max_tokens,
            "ambiguous_claims": conversation.ambiguous_claims,
            "assumptions_detected": conversation.assumptions_detected,
            "counterexamples_found": conversation.counterexamples_found,
            "overconfidence_detected": conversation.overconfidence_detected == "true",
            "memory_grounded": conversation.memory_grounded == "true",
            "user_corrected": conversation.user_corrected == "true",
            "user_rating": conversation.user_rating,
            "session_id": conversation.session_id,
            "project_id": conversation.project_id,
        },
        "probe_logs": [
            {
                "id": log.id,
                "probe_name": log.probe_name,
                "model_used": log.model_used,
                "execution_time_ms": log.execution_time_ms,
                "signal_count": log.signal_count,
                "success": log.success == "true",
                "reasoning_summary": log.reasoning_summary,
                "error_message": log.error_message,
            }
            for log in probe_logs
        ],
        "trust_events": [
            {
                "id": event.id,
                "model_name": event.model_name,
                "domain": event.domain,
                "error_type": event.error_type,
                "signal_source": event.signal_source,
                "created_at": event.created_at,
            }
            for event in trust_events
        ]
    }


@router.get("/stats/overview")
def get_analytics_overview(
    db: Session = Depends(get_db),
    days: int = Query(7, le=365),
    project_id: Optional[str] = None
):
    """
    Get high-level analytics overview.
    
    **Returns:**
    - Total interactions
    - Average confidence score
    - Model usage breakdown
    - Signal detection rates
    - Performance metrics
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    query = db.query(ConversationLog).filter(
        ConversationLog.created_at >= start_date
    )
    
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    
    conversations = query.all()
    total = len(conversations)
    
    if total == 0:
        return {
            "total_interactions": 0,
            "date_range_days": days,
            "average_confidence": None,
            "average_signals_per_interaction": 0,
            "model_usage": {},
            "detection_rates": {},
            "probes_usage_rate": 0,
        }
    
    # Calculate stats
    conversations_with_confidence = [c for c in conversations if c.confidence_score is not None]
    avg_confidence = (
        sum(c.confidence_score for c in conversations_with_confidence) / len(conversations_with_confidence)
        if conversations_with_confidence else None
    )
    avg_signals = sum(c.total_signals for c in conversations) / total
    avg_execution_time = sum(c.execution_time_ms for c in conversations) / total
    
    # Model breakdown
    model_usage = {}
    for conv in conversations:
        model_usage[conv.model_id] = model_usage.get(conv.model_id, 0) + 1
    
    # Signal rates
    overconfidence_rate = sum(1 for c in conversations if c.overconfidence_detected == "true") / total
    assumption_rate = sum(1 for c in conversations if c.assumptions_detected > 0) / total
    counterexample_rate = sum(1 for c in conversations if c.counterexamples_found > 0) / total
    memory_grounded_rate = sum(1 for c in conversations if c.memory_grounded == "true") / total
    
    return {
        "date_range_days": days,
        "total_interactions": total,
        "average_confidence": round(avg_confidence, 3) if avg_confidence else None,
        "average_signals_per_interaction": round(avg_signals, 2),
        "average_execution_time_ms": round(avg_execution_time, 0),
        "model_usage": model_usage,
        "detection_rates": {
            "overconfidence_rate": round(overconfidence_rate, 3),
            "assumption_rate": round(assumption_rate, 3),
            "counterexample_rate": round(counterexample_rate, 3),
            "memory_grounded_rate": round(memory_grounded_rate, 3),
        },
        "probes_usage_rate": round(sum(1 for c in conversations if c.probes_enabled == "true") / total, 3)
    }


@router.get("/stats/model-comparison")
def compare_models(
    db: Session = Depends(get_db),
    days: int = Query(30, le=365),
    project_id: Optional[str] = None
):
    """
    Compare performance across different models.
    
    **Returns:** Model-by-model breakdown of confidence, signals, performance, etc.
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    query = db.query(ConversationLog).filter(
        ConversationLog.created_at >= start_date
    )
    
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    
    conversations = query.all()
    
    if not conversations:
        return {
            "date_range_days": days,
            "models": []
        }
    
    # Group by model
    model_stats = {}
    for conv in conversations:
        if conv.model_id not in model_stats:
            model_stats[conv.model_id] = {
                "count": 0,
                "total_confidence": 0,
                "confidence_count": 0,
                "total_signals": 0,
                "total_execution_time": 0,
                "overconfidence_count": 0,
                "memory_grounded_count": 0,
                "probes_enabled_count": 0,
            }
        
        stats = model_stats[conv.model_id]
        stats["count"] += 1
        if conv.confidence_score is not None:
            stats["total_confidence"] += conv.confidence_score
            stats["confidence_count"] += 1
        stats["total_signals"] += conv.total_signals
        stats["total_execution_time"] += conv.execution_time_ms
        if conv.overconfidence_detected == "true":
            stats["overconfidence_count"] += 1
        if conv.memory_grounded == "true":
            stats["memory_grounded_count"] += 1
        if conv.probes_enabled == "true":
            stats["probes_enabled_count"] += 1
    
    # Calculate averages
    comparison = []
    for model_id, stats in model_stats.items():
        avg_confidence = (
            round(stats["total_confidence"] / stats["confidence_count"], 3)
            if stats["confidence_count"] > 0 else None
        )
        
        comparison.append({
            "model_id": model_id,
            "interaction_count": stats["count"],
            "avg_confidence": avg_confidence,
            "avg_signals": round(stats["total_signals"] / stats["count"], 2),
            "avg_execution_time_ms": round(stats["total_execution_time"] / stats["count"], 0),
            "overconfidence_rate": round(stats["overconfidence_count"] / stats["count"], 3),
            "memory_grounded_rate": round(stats["memory_grounded_count"] / stats["count"], 3),
            "probes_usage_rate": round(stats["probes_enabled_count"] / stats["count"], 3),
        })
    
    return {
        "date_range_days": days,
        "models": sorted(comparison, key=lambda x: x["interaction_count"], reverse=True)
    }


@router.get("/stats/trends")
def get_trends(
    db: Session = Depends(get_db),
    days: int = Query(30, le=365),
    project_id: Optional[str] = None
):
    """
    Get time-series trends for confidence and signals.
    
    **Returns:** Daily aggregates for charting
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    query = db.query(ConversationLog).filter(
        ConversationLog.created_at >= start_date
    )
    
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    
    conversations = query.order_by(ConversationLog.created_at).all()
    
    # Group by date
    daily_stats = {}
    for conv in conversations:
        date_key = conv.created_at.date().isoformat()
        
        if date_key not in daily_stats:
            daily_stats[date_key] = {
                "date": date_key,
                "count": 0,
                "total_confidence": 0,
                "confidence_count": 0,
                "total_signals": 0,
            }
        
        stats = daily_stats[date_key]
        stats["count"] += 1
        if conv.confidence_score is not None:
            stats["total_confidence"] += conv.confidence_score
            stats["confidence_count"] += 1
        stats["total_signals"] += conv.total_signals
    
    # Calculate daily averages
    trends = []
    for date_key, stats in sorted(daily_stats.items()):
        avg_confidence = (
            round(stats["total_confidence"] / stats["confidence_count"], 3)
            if stats["confidence_count"] > 0 else None
        )
        
        trends.append({
            "date": stats["date"],
            "interaction_count": stats["count"],
            "avg_confidence": avg_confidence,
            "avg_signals": round(stats["total_signals"] / stats["count"], 2) if stats["count"] > 0 else 0,
        })
    
    return {
        "date_range_days": days,
        "trends": trends
    }


@router.get("/stats/signal-heatmap")
def get_signal_heatmap(
    db: Session = Depends(get_db),
    days: int = Query(30, le=365),
    project_id: Optional[str] = None
):
    """
    Get signal distribution heatmap data for visualization.
    
    **Returns:** Matrix of signals by model and signal type
    
    **Use Case:** Heatmap showing which models produce which types of signals
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    query = db.query(ConversationLog).filter(
        ConversationLog.created_at >= start_date
    )
    
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    
    conversations = query.all()
    
    # Build heatmap data: model -> signal_type -> count
    heatmap_data = {}
    
    for conv in conversations:
        model = conv.model_id
        
        if model not in heatmap_data:
            heatmap_data[model] = {
                "ambiguous_claims": 0,
                "assumptions": 0,
                "counterexamples": 0,
                "overconfidence": 0,
                "total_interactions": 0
            }
        
        heatmap_data[model]["ambiguous_claims"] += conv.ambiguous_claims
        heatmap_data[model]["assumptions"] += conv.assumptions_detected
        heatmap_data[model]["counterexamples"] += conv.counterexamples_found
        if conv.overconfidence_detected == "true":
            heatmap_data[model]["overconfidence"] += 1
        heatmap_data[model]["total_interactions"] += 1
    
    # Convert to array format for frontend charts
    heatmap_array = []
    for model, signals in heatmap_data.items():
        heatmap_array.append({
            "model": model,
            "ambiguous_claims": signals["ambiguous_claims"],
            "assumptions": signals["assumptions"],
            "counterexamples": signals["counterexamples"],
            "overconfidence": signals["overconfidence"],
            "total_interactions": signals["total_interactions"],
            "avg_signals_per_interaction": round(
                (signals["ambiguous_claims"] + signals["assumptions"] + 
                 signals["counterexamples"] + signals["overconfidence"]) / 
                signals["total_interactions"], 2
            ) if signals["total_interactions"] > 0 else 0
        })
    
    return {
        "date_range_days": days,
        "heatmap": heatmap_array
    }


@router.get("/stats/confidence-distribution")
def get_confidence_distribution(
    db: Session = Depends(get_db),
    days: int = Query(30, le=365),
    project_id: Optional[str] = None,
    bins: int = Query(10, ge=5, le=50)
):
    """
    Get confidence score distribution for histogram visualization.
    
    **Returns:** Binned confidence scores for histogram chart
    
    **Use Case:** Show distribution of confidence scores
    """
    start_date = datetime.utcnow() - timedelta(days=days)
    
    query = db.query(ConversationLog).filter(
        ConversationLog.created_at >= start_date,
        ConversationLog.confidence_score.isnot(None)
    )
    
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    
    conversations = query.all()
    
    if not conversations:
        return {
            "date_range_days": days,
            "bins": [],
            "total_conversations": 0
        }
    
    # Create bins
    bin_size = 1.0 / bins
    bin_counts = [0] * bins
    
    for conv in conversations:
        if conv.confidence_score is not None:
            bin_index = min(int(conv.confidence_score / bin_size), bins - 1)
            bin_counts[bin_index] += 1
    
    # Format for frontend
    bin_data = []
    for i in range(bins):
        bin_start = i * bin_size
        bin_end = (i + 1) * bin_size
        bin_data.append({
            "range": f"{bin_start:.2f}-{bin_end:.2f}",
            "range_start": round(bin_start, 2),
            "range_end": round(bin_end, 2),
            "count": bin_counts[i]
        })
    
    return {
        "date_range_days": days,
        "bins": bin_data,
        "total_conversations": len(conversations)
    }


@router.get("/export/csv")
def export_conversations_csv(
    db: Session = Depends(get_db),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    project_id: Optional[str] = None,
    model_id: Optional[str] = None,
):
    """
    Export conversations as CSV for external analysis.
    
    **Use Case:** Researchers can download data for analysis in Excel, Python, R, etc.
    """
    from fastapi.responses import StreamingResponse
    
    query = db.query(ConversationLog)
    
    if start_date:
        query = query.filter(ConversationLog.created_at >= start_date)
    if end_date:
        query = query.filter(ConversationLog.created_at <= end_date)
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    if model_id:
        query = query.filter(ConversationLog.model_id == model_id)
    
    conversations = query.order_by(ConversationLog.created_at).all()
    
    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        "request_id", "timestamp", "model_id", "provider", "query", "answer",
        "confidence_score", "total_signals", "execution_time_ms",
        "overconfidence", "assumptions", "counterexamples", "ambiguous_claims",
        "memory_grounded", "probes_enabled", "domain", "temperature", "max_tokens",
        "session_id", "project_id"
    ])
    
    # Rows
    for conv in conversations:
        writer.writerow([
            conv.request_id,
            conv.created_at.isoformat(),
            conv.model_id,
            conv.provider,
            conv.user_query,
            conv.ai_answer,
            conv.confidence_score,
            conv.total_signals,
            conv.execution_time_ms,
            conv.overconfidence_detected,
            conv.assumptions_detected,
            conv.counterexamples_found,
            conv.ambiguous_claims,
            conv.memory_grounded,
            conv.probes_enabled,
            conv.domain,
            conv.temperature,
            conv.max_tokens,
            conv.session_id,
            conv.project_id,
        ])
    
    output.seek(0)
    
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode('utf-8')),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=conversations_export.csv"}
    )
