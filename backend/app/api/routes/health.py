"""Health check and environment management endpoints."""
from typing import Literal
from fastapi import APIRouter, HTTPException
from app.db.connection import db_manager
from app.models.schemas import HealthCheckResponse, EnvironmentInfo

router = APIRouter()


@router.get("/health", response_model=HealthCheckResponse)
async def health_check(env: Literal["uat", "staging", "prod"] = "uat"):
    """Check API and database health for specified environment."""
    try:
        db_status = await db_manager.check_connection(env)
        
        # If configuration is missing or connection failed
        if db_status["status"] == "error":
            error_msg = db_status.get("error", "Unknown error")
            if "configuration" in error_msg.lower() or "not properly configured" in error_msg.lower():
                raise HTTPException(
                    status_code=503,
                    detail={
                        "error": "Database not configured",
                        "message": f"LLM Monitoring is not available for {env.upper()} environment. Database configuration is missing or incomplete.",
                        "environment": env,
                        "config_required": True
                    }
                )
            raise HTTPException(
                status_code=503,
                detail={
                    "error": "Database connection failed",
                    "message": f"Unable to connect to {env.upper()} database: {error_msg}",
                    "environment": env
                }
            )
        
        return HealthCheckResponse(
            status="healthy",
            environment=env,
            database_status=db_status,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Health check failed",
                "message": str(e),
                "environment": env
            }
        )


@router.get("/environments", response_model=list[EnvironmentInfo])
async def list_environments():
    """List all available environments."""
    current_env = db_manager.get_current_env()
    return [
        EnvironmentInfo(name="uat", is_active=current_env == "uat"),
        EnvironmentInfo(name="staging", is_active=current_env == "staging"),
        EnvironmentInfo(name="prod", is_active=current_env == "prod"),
    ]


@router.post("/switch-environment")
async def switch_environment(env: Literal["uat", "staging", "prod"]):
    """Switch active database environment."""
    try:
        # Test connection to ensure environment is accessible
        db_status = await db_manager.check_connection(env)
        if db_status["status"] != "connected":
            raise HTTPException(
                status_code=400,
                detail=f"Cannot switch to {env}: {db_status.get('error', 'Connection failed')}"
            )
        
        db_manager.set_current_env(env)
        return {
            "success": True,
            "environment": env,
            "message": f"Switched to {env} environment",
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Environment switch failed: {str(e)}")
