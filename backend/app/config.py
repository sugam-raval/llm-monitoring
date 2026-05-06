"""Configuration management for multiple database environments."""
from typing import Literal
from pydantic_settings import BaseSettings
from pydantic import Field


class DatabaseConfig(BaseSettings):
    """Database configuration for a single environment."""
    
    host: str
    port: int = 5432
    database: str
    user: str
    password: str
    
    @property
    def dsn(self) -> str:
        """Generate PostgreSQL DSN."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


class Settings(BaseSettings):
    """Application settings with multi-environment database support."""
    
    # UAT Database
    uat_db_host: str = Field(default="localhost", alias="UAT_DB_HOST")
    uat_db_port: int = Field(default=5432, alias="UAT_DB_PORT")
    uat_db_database: str = Field(default="llm_monitoring_uat", alias="UAT_DB_DATABASE")
    uat_db_user: str = Field(default="postgres", alias="UAT_DB_USER")
    uat_db_password: str = Field(default="", alias="UAT_DB_PASSWORD")
    
    # Staging Database
    staging_db_host: str = Field(default="localhost", alias="STAGING_DB_HOST")
    staging_db_port: int = Field(default=5432, alias="STAGING_DB_PORT")
    staging_db_database: str = Field(default="llm_monitoring_staging", alias="STAGING_DB_DATABASE")
    staging_db_user: str = Field(default="postgres", alias="STAGING_DB_USER")
    staging_db_password: str = Field(default="", alias="STAGING_DB_PASSWORD")
    
    # Production Database
    prod_db_host: str = Field(default="localhost", alias="PROD_DB_HOST")
    prod_db_port: int = Field(default=5432, alias="PROD_DB_PORT")
    prod_db_database: str = Field(default="llm_monitoring_prod", alias="PROD_DB_DATABASE")
    prod_db_user: str = Field(default="postgres", alias="PROD_DB_USER")
    prod_db_password: str = Field(default="", alias="PROD_DB_PASSWORD")
    
    # API Settings
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:3001"],
        alias="CORS_ORIGINS"
    )
    api_prefix: str = Field(default="/api", alias="API_PREFIX")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def get_db_config(self, env: Literal["uat", "staging", "prod"]) -> DatabaseConfig:
        """Get database configuration for specified environment."""
        if env == "uat":
            config = DatabaseConfig(
                host=self.uat_db_host,
                port=self.uat_db_port,
                database=self.uat_db_database,
                user=self.uat_db_user,
                password=self.uat_db_password,
            )
        elif env == "staging":
            config = DatabaseConfig(
                host=self.staging_db_host,
                port=self.staging_db_port,
                database=self.staging_db_database,
                user=self.staging_db_user,
                password=self.staging_db_password,
            )
        elif env == "prod":
            config = DatabaseConfig(
                host=self.prod_db_host,
                port=self.prod_db_port,
                database=self.prod_db_database,
                user=self.prod_db_user,
                password=self.prod_db_password,
            )
        else:
            raise ValueError(f"Invalid environment: {env}")
        
        # Validate configuration is set
        if not config.host or (config.host == "localhost" and not config.password):
            raise ValueError(
                f"Database configuration for {env.upper()} environment is not properly configured. "
                f"Please set the required environment variables in .env file."
            )
        
        return config


# Global settings instance
settings = Settings()
