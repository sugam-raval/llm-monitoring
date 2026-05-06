"""LLM usage logs endpoints."""
from typing import Optional, Literal
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Query, Response
from fastapi.responses import StreamingResponse
from app.db.connection import db_manager
from app.db import queries
import csv
import io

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


@router.get("/llm-logs")
async def get_llm_logs(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    business_id: Optional[int] = Query(default=None),
    user_id: Optional[int] = Query(default=None),
    feature: Optional[str] = Query(default=None),
    model: Optional[str] = Query(default=None),
    success: Optional[bool] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=1000),
    export: Optional[str] = Query(default=None),
):
    """Get LLM usage logs with pagination and filters. Set export=csv for CSV download."""
    try:
        # Default to last 30 days if no dates provided
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        async with db_manager.get_connection(env) as conn:
            if export == "csv":
                # For CSV export, get all matching records (with reasonable limit)
                logs, total = await queries.get_llm_usage_logs(
                    conn, business_id, user_id, feature, model, success,
                    start_date, end_date, limit=10000, offset=0
                )
                
                # Create CSV
                output = io.StringIO()
                if logs:
                    fieldnames = list(logs[0].keys())
                    writer = csv.DictWriter(output, fieldnames=fieldnames)
                    writer.writeheader()
                    for log in logs:
                        # Convert decimals and datetimes to strings
                        row = {
                            k: str(v) if isinstance(v, (datetime, type(None))) else v 
                            for k, v in log.items()
                        }
                        writer.writerow(row)
                
                output.seek(0)
                return StreamingResponse(
                    iter([output.getvalue()]),
                    media_type="text/csv",
                    headers={
                        "Content-Disposition": f"attachment; filename=llm_logs_{env}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                    }
                )
            else:
                # Regular paginated response
                offset = (page - 1) * page_size
                
                logs, total = await queries.get_llm_usage_logs(
                    conn, business_id, user_id, feature, model, success,
                    start_date, end_date, limit=page_size, offset=offset
                )
                
                total_pages = (total + page_size - 1) // page_size
                
                return {
                    "data": logs,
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


@router.get("/llm-logs/recent")
async def get_recent_llm_logs(
    env: Literal["uat", "staging", "prod"] = Query(default="uat"),
    limit: int = Query(default=20, ge=1, le=100),
):
    """Get recent LLM usage logs."""
    try:
        async with db_manager.get_connection(env) as conn:
            logs, _ = await queries.get_llm_usage_logs(
                conn, limit=limit, offset=0
            )
            
            return {
                "logs": logs,
                "count": len(logs),
                "environment": env,
            }
    except HTTPException:
        raise
    except Exception as e:
        handle_db_error(e, env)
