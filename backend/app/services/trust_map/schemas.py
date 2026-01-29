from pydantic import BaseModel
from typing import Dict


class TrustAggregate(BaseModel):
    model: str
    domain: str
    error_type: str
    count: int


class TrustAggregateWindow(BaseModel):
    window: str
    aggregates: list[TrustAggregate]


from pydantic import BaseModel


class TrustRate(BaseModel):
    model: str
    domain: str
    error_type: str
    error_count: int
    output_count: int
    rate: float


class TrustRateWindow(BaseModel):
    window: str
    rates: list[TrustRate]


class TrustSummary(BaseModel):
    window: str
    summaries: list[str]
