"""Multi-environment async database connection pool manager."""
from typing import Literal, Optional
import asyncpg
from contextlib import asynccontextmanager
from app.config import settings


class DatabaseManager:
    """Manages database connection pools for multiple environments."""
    
    def __init__(self):
        self._pools: dict[str, Optional[asyncpg.Pool]] = {
            "uat": None,
            "staging": None,
            "prod": None,
        }
        self._current_env: Literal["uat", "staging", "prod"] = "uat"
    
    async def get_pool(self, env: Literal["uat", "staging", "prod"]) -> asyncpg.Pool:
        """Get or create connection pool for specified environment."""
        if self._pools[env] is None:
            try:
                db_config = settings.get_db_config(env)
                self._pools[env] = await asyncpg.create_pool(
                    host=db_config.host,
                    port=db_config.port,
                    database=db_config.database,
                    user=db_config.user,
                    password=db_config.password,
                    min_size=2,
                    max_size=10,
                    command_timeout=60,
                )
            except ValueError as e:
                # Configuration error - raise it up
                raise ValueError(f"Database configuration error: {str(e)}")
            except Exception as e:
                # Connection error
                raise ConnectionError(f"Failed to connect to {env.upper()} database: {str(e)}")
        return self._pools[env]
    
    @asynccontextmanager
    async def get_connection(self, env: Optional[Literal["uat", "staging", "prod"]] = None):
        """Get a database connection from the pool."""
        target_env = env or self._current_env
        pool = await self.get_pool(target_env)
        async with pool.acquire() as connection:
            yield connection
    
    def set_current_env(self, env: Literal["uat", "staging", "prod"]):
        """Set the current active environment."""
        self._current_env = env
    
    def get_current_env(self) -> Literal["uat", "staging", "prod"]:
        """Get the current active environment."""
        return self._current_env
    
    async def check_connection(self, env: Literal["uat", "staging", "prod"]) -> dict:
        """Check database connection status for an environment."""
        try:
            pool = await self.get_pool(env)
            async with pool.acquire() as conn:
                result = await conn.fetchval("SELECT version()")
                return {
                    "status": "connected",
                    "environment": env,
                    "version": result,
                }
        except Exception as e:
            return {
                "status": "error",
                "environment": env,
                "error": str(e),
            }
    
    async def close_all(self):
        """Close all connection pools."""
        for env, pool in self._pools.items():
            if pool is not None:
                await pool.close()
                self._pools[env] = None


# Global database manager instance
db_manager = DatabaseManager()
