"""
Cost Analytics API - Token usage and cost forecasting.
"""
from typing import Optional, List, Dict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from pydantic import BaseModel, Field

from app.db.deps import get_db
from app.db.models.conversation_log import ConversationLog
from app.core.pricing import get_all_pricing


router = APIRouter(
    prefix="/cost",
    tags=["cost"],
)


# ============================================================================
# Schemas
# ============================================================================

class TokenUsageStats(BaseModel):
    """Token usage statistics."""
    total_tokens: int
    input_tokens: int
    output_tokens: int
    requests_with_token_data: int
    total_requests: int


class CostBreakdown(BaseModel):
    """Cost breakdown by model or provider."""
    identifier: str  # model_id or provider name
    total_cost_usd: float
    request_count: int
    total_tokens: int
    avg_cost_per_request: float


class CostSummaryResponse(BaseModel):
    """Overall cost summary."""
    window: str
    start_date: Optional[datetime]
    end_date: datetime
    
    # Totals
    total_cost_usd: float
    total_requests: int
    total_tokens: int
    
    # Averages
    avg_cost_per_request: float
    avg_tokens_per_request: float
    
    # Token breakdown
    token_usage: TokenUsageStats
    
    # Cost breakdown
    by_model: List[CostBreakdown]
    by_provider: List[CostBreakdown]


class DailyCost(BaseModel):
    """Daily cost data point."""
    date: str
    cost_usd: float
    requests: int
    tokens: int


class CostTrendsResponse(BaseModel):
    """Cost trends over time."""
    window: str
    daily_costs: List[DailyCost]


class ForecastDataPoint(BaseModel):
    """Forecasted cost data point."""
    date: str
    forecasted_cost_usd: float
    confidence_interval_low: float
    confidence_interval_high: float
    is_historical: bool = False


class CostForecastResponse(BaseModel):
    """Cost forecast response."""
    forecast_days: int
    historical_days: int
    
    # Historical data
    historical_data: List[ForecastDataPoint]
    
    # Forecast
    forecast: List[ForecastDataPoint]
    
    # Predictions
    predicted_monthly_cost: float
    predicted_annual_cost: float
    
    # Insights
    trend: str  # "increasing", "decreasing", "stable"
    avg_daily_cost: float
    growth_rate_percent: Optional[float]


class ModelPricingResponse(BaseModel):
    """Model pricing information."""
    model_id: str
    provider: str
    pricing_type: str  # "per_token" or "per_request"
    input_per_1m: Optional[float] = None
    output_per_1m: Optional[float] = None
    per_request: Optional[float] = None


# ============================================================================
# Helper Functions
# ============================================================================

def parse_window(window: str) -> Optional[datetime]:
    """Parse time window string to start datetime."""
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


def simple_linear_forecast(daily_costs: List[float], forecast_days: int) -> List[float]:
    """
    Simple linear regression forecast.
    
    Uses least squares to fit y = mx + b
    """
    if len(daily_costs) < 2:
        # Not enough data, use average
        avg = sum(daily_costs) / len(daily_costs) if daily_costs else 0
        return [avg] * forecast_days
    
    n = len(daily_costs)
    x = list(range(n))
    y = daily_costs
    
    # Calculate slope (m) and intercept (b)
    x_mean = sum(x) / n
    y_mean = sum(y) / n
    
    numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
    denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
    
    if denominator == 0:
        # Flat line
        return [y_mean] * forecast_days
    
    m = numerator / denominator
    b = y_mean - m * x_mean
    
    # Forecast future values
    forecast = []
    for future_day in range(n, n + forecast_days):
        predicted_value = max(0, m * future_day + b)  # Don't allow negative costs
        forecast.append(predicted_value)
    
    return forecast


# ============================================================================
# API Endpoints
# ============================================================================

@router.get("/summary", response_model=CostSummaryResponse)
def get_cost_summary(
    window: str = "30d",
    project_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get overall cost summary with breakdowns.
    
    **Time Windows:**
    - `7d` - Last 7 days
    - `30d` - Last 30 days (default)
    - `90d` - Last 90 days
    - `all` - All time
    """
    start_date = parse_window(window)
    end_date = datetime.utcnow()
    
    # Base query
    query = db.query(ConversationLog)
    if start_date:
        query = query.filter(ConversationLog.created_at >= start_date)
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    
    # Total cost and requests
    total_cost = query.filter(
        ConversationLog.estimated_cost_usd.isnot(None)
    ).with_entities(
        func.sum(ConversationLog.estimated_cost_usd)
    ).scalar() or 0.0
    
    total_requests = query.count()
    
    # Total tokens
    total_tokens_result = query.filter(
        ConversationLog.total_tokens.isnot(None)
    ).with_entities(
        func.sum(ConversationLog.total_tokens),
        func.sum(ConversationLog.input_tokens),
        func.sum(ConversationLog.output_tokens),
        func.count(ConversationLog.id)
    ).first()
    
    total_tokens = int(total_tokens_result[0] or 0)
    input_tokens = int(total_tokens_result[1] or 0)
    output_tokens = int(total_tokens_result[2] or 0)
    requests_with_tokens = total_tokens_result[3]
    
    # Averages
    avg_cost_per_request = total_cost / total_requests if total_requests > 0 else 0.0
    avg_tokens_per_request = total_tokens / requests_with_tokens if requests_with_tokens > 0 else 0.0
    
    # Cost by model
    by_model_data = query.filter(
        ConversationLog.estimated_cost_usd.isnot(None)
    ).with_entities(
        ConversationLog.model_id,
        func.sum(ConversationLog.estimated_cost_usd).label("total_cost"),
        func.count(ConversationLog.id).label("request_count"),
        func.sum(ConversationLog.total_tokens).label("total_tokens")
    ).group_by(ConversationLog.model_id).all()
    
    by_model = [
        CostBreakdown(
            identifier=row.model_id,
            total_cost_usd=float(row.total_cost),
            request_count=row.request_count,
            total_tokens=int(row.total_tokens or 0),
            avg_cost_per_request=float(row.total_cost) / row.request_count
        )
        for row in by_model_data
    ]
    by_model.sort(key=lambda x: x.total_cost_usd, reverse=True)
    
    # Cost by provider
    by_provider_data = query.filter(
        ConversationLog.estimated_cost_usd.isnot(None)
    ).with_entities(
        ConversationLog.provider,
        func.sum(ConversationLog.estimated_cost_usd).label("total_cost"),
        func.count(ConversationLog.id).label("request_count"),
        func.sum(ConversationLog.total_tokens).label("total_tokens")
    ).group_by(ConversationLog.provider).all()
    
    by_provider = [
        CostBreakdown(
            identifier=row.provider,
            total_cost_usd=float(row.total_cost),
            request_count=row.request_count,
            total_tokens=int(row.total_tokens or 0),
            avg_cost_per_request=float(row.total_cost) / row.request_count
        )
        for row in by_provider_data
    ]
    by_provider.sort(key=lambda x: x.total_cost_usd, reverse=True)
    
    return CostSummaryResponse(
        window=window,
        start_date=start_date,
        end_date=end_date,
        total_cost_usd=float(total_cost),
        total_requests=total_requests,
        total_tokens=total_tokens,
        avg_cost_per_request=avg_cost_per_request,
        avg_tokens_per_request=avg_tokens_per_request,
        token_usage=TokenUsageStats(
            total_tokens=total_tokens,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            requests_with_token_data=requests_with_tokens,
            total_requests=total_requests
        ),
        by_model=by_model,
        by_provider=by_provider
    )


@router.get("/trends", response_model=CostTrendsResponse)
def get_cost_trends(
    window: str = "30d",
    project_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get daily cost trends over time.
    
    Useful for visualizing cost patterns and spikes.
    """
    start_date = parse_window(window)
    if not start_date:
        start_date = datetime.utcnow() - timedelta(days=30)
    
    query = db.query(ConversationLog)
    query = query.filter(ConversationLog.created_at >= start_date)
    
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    
    # Group by date
    daily_data = query.with_entities(
        func.date(ConversationLog.created_at).label("date"),
        func.sum(ConversationLog.estimated_cost_usd).label("cost"),
        func.count(ConversationLog.id).label("requests"),
        func.sum(ConversationLog.total_tokens).label("tokens")
    ).group_by(func.date(ConversationLog.created_at)).order_by("date").all()
    
    daily_costs = [
        DailyCost(
            date=row.date.isoformat() if row.date else "",
            cost_usd=float(row.cost or 0),
            requests=row.requests,
            tokens=int(row.tokens or 0)
        )
        for row in daily_data
    ]
    
    return CostTrendsResponse(
        window=window,
        daily_costs=daily_costs
    )


@router.get("/forecast", response_model=CostForecastResponse)
def get_cost_forecast(
    forecast_days: int = 30,
    historical_days: int = 30,
    project_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Forecast future costs based on historical trends.
    
    Uses simple linear regression on daily costs.
    
    **Parameters:**
    - `forecast_days` (default: 30) - Days to forecast into future
    - `historical_days` (default: 30) - Days of historical data to use
    - `project_id` (optional) - Filter by project
    """
    start_date = datetime.utcnow() - timedelta(days=historical_days)
    
    query = db.query(ConversationLog)
    query = query.filter(ConversationLog.created_at >= start_date)
    
    if project_id:
        query = query.filter(ConversationLog.project_id == project_id)
    
    # Get daily costs
    daily_data = query.with_entities(
        func.date(ConversationLog.created_at).label("date"),
        func.sum(ConversationLog.estimated_cost_usd).label("cost")
    ).group_by(func.date(ConversationLog.created_at)).order_by("date").all()
    
    # Extract costs as list
    daily_costs = [float(row.cost or 0) for row in daily_data]
    
    if not daily_costs:
        # No data available
        return CostForecastResponse(
            forecast_days=forecast_days,
            historical_days=historical_days,
            historical_data=[],
            forecast=[],
            predicted_monthly_cost=0.0,
            predicted_annual_cost=0.0,
            trend="no_data",
            avg_daily_cost=0.0,
            growth_rate_percent=None
        )
    
    # Calculate forecast
    forecasted_costs = simple_linear_forecast(daily_costs, forecast_days)
    
    # Build historical data points
    historical_data = []
    for i, row in enumerate(daily_data):
        cost = float(row.cost or 0)
        # Simple confidence interval: ±20% of value
        historical_data.append(ForecastDataPoint(
            date=row.date.isoformat() if row.date else "",
            forecasted_cost_usd=cost,
            confidence_interval_low=cost * 0.8,
            confidence_interval_high=cost * 1.2,
            is_historical=True
        ))
    
    # Build forecast data points
    last_date = daily_data[-1].date if daily_data else datetime.utcnow().date()
    forecast = []
    for i, cost in enumerate(forecasted_costs, 1):
        future_date = last_date + timedelta(days=i)
        # Wider confidence interval for future: ±30%
        forecast.append(ForecastDataPoint(
            date=future_date.isoformat(),
            forecasted_cost_usd=cost,
            confidence_interval_low=cost * 0.7,
            confidence_interval_high=cost * 1.3,
            is_historical=False
        ))
    
    # Calculate predictions
    avg_daily_cost = sum(daily_costs) / len(daily_costs)
    avg_forecasted_daily = sum(forecasted_costs) / len(forecasted_costs) if forecasted_costs else 0
    
    predicted_monthly_cost = avg_forecasted_daily * 30
    predicted_annual_cost = avg_forecasted_daily * 365
    
    # Determine trend
    if len(daily_costs) >= 2:
        first_half_avg = sum(daily_costs[:len(daily_costs)//2]) / (len(daily_costs)//2)
        second_half_avg = sum(daily_costs[len(daily_costs)//2:]) / (len(daily_costs) - len(daily_costs)//2)
        
        if second_half_avg > first_half_avg * 1.1:
            trend = "increasing"
            growth_rate = ((second_half_avg - first_half_avg) / first_half_avg * 100) if first_half_avg > 0 else 0
        elif second_half_avg < first_half_avg * 0.9:
            trend = "decreasing"
            growth_rate = ((second_half_avg - first_half_avg) / first_half_avg * 100) if first_half_avg > 0 else 0
        else:
            trend = "stable"
            growth_rate = 0.0
    else:
        trend = "insufficient_data"
        growth_rate = None
    
    return CostForecastResponse(
        forecast_days=forecast_days,
        historical_days=historical_days,
        historical_data=historical_data,
        forecast=forecast,
        predicted_monthly_cost=predicted_monthly_cost,
        predicted_annual_cost=predicted_annual_cost,
        trend=trend,
        avg_daily_cost=avg_daily_cost,
        growth_rate_percent=growth_rate
    )


@router.get("/pricing", response_model=List[ModelPricingResponse])
def get_model_pricing():
    """
    Get pricing information for all available models.
    
    Useful for displaying cost estimates to users.
    """
    pricing_data = get_all_pricing()
    
    result = []
    for model_id, pricing in pricing_data.items():
        if "per_request" in pricing:
            result.append(ModelPricingResponse(
                model_id=model_id,
                provider=pricing["provider"],
                pricing_type="per_request",
                per_request=pricing["per_request"]
            ))
        else:
            result.append(ModelPricingResponse(
                model_id=model_id,
                provider=pricing["provider"],
                pricing_type="per_token",
                input_per_1m=pricing.get("input_per_1m"),
                output_per_1m=pricing.get("output_per_1m")
            ))
    
    return result
