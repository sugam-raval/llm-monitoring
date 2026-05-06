"""Credit management endpoints."""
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


@router.get("/credit-costs")
async def get_credit_costs(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    is_active: Optional[bool] = Query(default=None),
):
    """Get credit cost configurations."""
    try:
        async with db_manager.get_connection(env) as conn:
            costs = await queries.get_credit_costs(conn, is_active)
            
            return {
                "costs": costs,
                "total": len(costs),
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)


@router.get("/credit-ledger")
async def get_credit_ledger(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    business_id: Optional[int] = Query(default=None),
    entry_type: Optional[str] = Query(default=None),
    feature: Optional[str] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=1000),
):
    """Get credit ledger entries with pagination and filters."""
    try:
        # Default to last 30 days if no dates provided
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        offset = (page - 1) * page_size
        
        async with db_manager.get_connection(env) as conn:
            ledger, total = await queries.get_credit_ledger(
                conn, business_id, entry_type, feature, start_date, end_date, 
                limit=page_size, offset=offset
            )
            
            total_pages = (total + page_size - 1) // page_size
            
            return {
                "data": ledger,
                "total": total,
                "page": page,
                "page_size": page_size,
                "total_pages": total_pages,
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)


@router.get("/credit-balances")
async def get_credit_balances(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    business_id: Optional[int] = Query(default=None),
):
    """Get current credit balances."""
    try:
        async with db_manager.get_connection(env) as conn:
            balances = await queries.get_credit_balances(conn, business_id)
            
            return {
                "balances": balances,
                "total": len(balances),
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)
