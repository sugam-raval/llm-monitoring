"""Pydantic schemas for database tables and API responses."""
from datetime import datetime
from decimal import Decimal
from typing import Optional, Literal
from pydantic import BaseModel, Field


# Database Table Models

class CreditCost(BaseModel):
    """Credit cost configuration for features."""
    id: int
    cts: datetime
    uts: datetime
    feature: str
    cost_per_unit: Decimal = Field(alias="costPerUnit")
    description: Optional[str] = None
    is_active: bool = Field(alias="isActive")
    
    class Config:
        from_attributes = True
        populate_by_name = True


class CreditLedger(BaseModel):
    """Credit ledger entry for tracking usage."""
    id: int
    cts: datetime
    business_id: int = Field(alias="businessId")
    entry_type: str = Field(alias="entryType")
    feature: Optional[str] = None
    amount: Decimal
    balance_after: Decimal = Field(alias="balanceAfter")
    description: Optional[str] = None
    reference_id: Optional[str] = Field(None, alias="referenceId")
    metadata: Optional[dict] = None
    
    class Config:
        from_attributes = True
        populate_by_name = True


class CreditBalance(BaseModel):
    """Current credit balance for a business."""
    id: int
    cts: datetime
    uts: datetime
    business_id: int = Field(alias="businessId")
    balance: Decimal
    
    class Config:
        from_attributes = True
        populate_by_name = True


class LLMUsageLog(BaseModel):
    """LLM usage log entry."""
    id: int
    business_id: Optional[int] = None
    user_id: Optional[int] = None
    feature: str
    model: str
    endpoint: Optional[str] = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: Decimal = 0
    latency_ms: int = 0
    cached: bool = False
    success: bool = True
    error_message: Optional[str] = None
    request_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# API Request Models

class DateRangeFilter(BaseModel):
    """Date range filter for queries."""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=1000)


class BusinessFilter(BaseModel):
    """Business ID filter."""
    business_id: Optional[int] = None


# API Response Models

class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    environment: str
    database_status: dict


class EnvironmentInfo(BaseModel):
    """Environment information."""
    name: Literal["uat", "staging", "prod"]
    is_active: bool


class KPIOverview(BaseModel):
    """Overview KPI metrics."""
    total_cost_usd: Decimal
    total_requests: int
    active_businesses: int
    avg_latency_ms: float
    total_tokens_in: int
    total_tokens_out: int
    success_rate: float
    date_range: dict


class CostAnalysis(BaseModel):
    """Cost analysis metrics."""
    total_cost: Decimal
    cost_by_feature: list[dict]
    cost_by_business: list[dict]
    cost_by_model: list[dict]
    cost_over_time: list[dict]


class UsageAnalytics(BaseModel):
    """Usage analytics metrics."""
    total_tokens_in: int
    total_tokens_out: int
    model_distribution: list[dict]
    success_rate: float
    error_rate: float
    avg_latency_ms: float
    latency_by_feature: list[dict]
    usage_over_time: list[dict]


class FeatureStats(BaseModel):
    """Feature statistics."""
    feature: str
    cost_per_unit: Decimal
    total_usage: int
    total_cost_usd: Decimal
    avg_latency_ms: float
    success_rate: float
    is_active: bool


class BusinessStats(BaseModel):
    """Business statistics."""
    business_id: int
    current_balance: Decimal
    total_deductions: Decimal
    total_additions: Decimal
    total_requests: int
    total_cost_usd: Decimal
    last_activity: Optional[datetime]


class PaginatedResponse(BaseModel):
    """Paginated response wrapper."""
    data: list
    total: int
    page: int
    page_size: int
    total_pages: int


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
    environment: Optional[str] = None
