"""Analytics endpoints for overview, cost, and usage analysis."""
from typing import Optional, Literal
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Query
from app.db.connection import db_manager
from app.db import queries

router = APIRouter()


def handle_db_error(e: Exception, env: str):
    """Handle database errors with appropriate HTTP responses."""
    error_msg = str(e)
    
    # Configuration errors
    if isinstance(e, ValueError) or "configuration" in error_msg.lower() or "not properly configured" in error_msg.lower():
        raise HTTPException(
            status_code=503,
            detail={
                "error": "Database not configured",
                "message": f"LLM Monitoring is not available for {env.upper()} environment. Database configuration is missing or incomplete.",
                "environment": env,
                "config_required": True
            }
        )
    
    # Connection errors
    if isinstance(e, ConnectionError) or "connect" in error_msg.lower() or "connection" in error_msg.lower():
        raise HTTPException(
            status_code=503,
            detail={
                "error": "Database connection failed",
                "message": f"Unable to connect to {env.upper()} database: {error_msg}",
                "environment": env
            }
        )
    
    # General errors
    raise HTTPException(
        status_code=500,
        detail={
            "error": "Internal server error",
            "message": error_msg,
            "environment": env
        }
    )


@router.get("/overview")
async def get_overview(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    business_id: Optional[int] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
):
    """Get overview KPI metrics."""
    try:
        # Default to last 30 days if no dates provided
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        async with db_manager.get_connection(env) as conn:
            metrics = await queries.get_overview_metrics(
                conn, business_id, start_date, end_date
            )
            
            return {
                **metrics,
                "date_range": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                },
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)


@router.get("/cost-analysis")
async def get_cost_analysis(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    business_id: Optional[int] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    interval: Literal["hour", "day"] = Query(default="day"),
):
    """Get cost analysis with breakdowns by feature, business, and model."""
    try:
        # Default to last 30 days if no dates provided
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        async with db_manager.get_connection(env) as conn:
            cost_by_feature = await queries.get_cost_by_feature(
                conn, business_id, start_date, end_date
            )
            cost_by_business = await queries.get_cost_by_business(
                conn, start_date, end_date, limit=10
            )
            cost_by_model = await queries.get_cost_by_model(
                conn, business_id, start_date, end_date
            )
            cost_over_time = await queries.get_cost_over_time(
                conn, business_id, start_date, end_date, interval
            )
            
            # Calculate total cost
            total_cost = sum(item['total_cost'] for item in cost_by_feature)
            
            return {
                "total_cost": float(total_cost),
                "cost_by_feature": cost_by_feature,
                "cost_by_business": cost_by_business if business_id is None else [],
                "cost_by_model": cost_by_model,
                "cost_over_time": cost_over_time,
                "date_range": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                },
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)


@router.get("/usage-analytics")
async def get_usage_analytics(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    business_id: Optional[int] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
):
    """Get usage analytics with model distribution and success rates."""
    try:
        # Default to last 30 days if no dates provided
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        async with db_manager.get_connection(env) as conn:
            overview = await queries.get_overview_metrics(
                conn, business_id, start_date, end_date
            )
            usage_by_model = await queries.get_usage_by_model(
                conn, business_id, start_date, end_date
            )
            cost_by_feature = await queries.get_cost_by_feature(
                conn, business_id, start_date, end_date
            )
            
            return {
                "total_tokens_in": overview.get('total_tokens_in', 0),
                "total_tokens_out": overview.get('total_tokens_out', 0),
                "avg_latency_ms": float(overview.get('avg_latency_ms', 0)),
                "success_rate": float(overview.get('success_rate', 0)),
                "model_distribution": usage_by_model,
                "feature_usage": cost_by_feature,
                "date_range": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                },
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)


@router.get("/feature-stats")
async def get_feature_stats(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    business_id: Optional[int] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
):
    """Get detailed statistics for all features."""
    try:
        # Default to last 30 days if no dates provided
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        async with db_manager.get_connection(env) as conn:
            feature_stats = await queries.get_feature_statistics(
                conn, business_id, start_date, end_date
            )
            
            return {
                "features": feature_stats,
                "total_features": len(feature_stats),
                "date_range": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                },
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)


@router.get("/business-stats")
async def get_business_stats(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    business_id: Optional[int] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
):
    """Get detailed statistics for businesses."""
    try:
        # Default to last 30 days if no dates provided
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        async with db_manager.get_connection(env) as conn:
            business_stats = await queries.get_business_statistics(
                conn, business_id, start_date, end_date
            )
            
            return {
                "businesses": business_stats,
                "total_businesses": len(business_stats),
                "date_range": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                },
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)
