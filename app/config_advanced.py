"""
Advanced Configuration for Omnix Agent Enterprise System
Multi-agent orchestration with PostgreSQL, Redis, and Arize Phoenix observability
"""

import os
from typing import Optional, List
from pydantic_settings import BaseSettings
from functools import lru_cache


class DatabaseSettings(BaseSettings):
    """PostgreSQL database configuration"""
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    user: str = os.getenv("DB_USER", "omnix")
    password: str = os.getenv("DB_PASSWORD", "omnix_secure_password")
    database: str = os.getenv("DB_NAME", "omnix_agent")
    echo: bool = os.getenv("DB_ECHO", "False").lower() == "true"
    
    @property
    def url(self) -> str:
        return f"postgresql+psycopg://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


class RedisSettings(BaseSettings):
    """Redis cache configuration"""
    host: str = os.getenv("REDIS_HOST", "localhost")
    port: int = int(os.getenv("REDIS_PORT", "6379"))
    db: int = int(os.getenv("REDIS_DB", "0"))
    password: Optional[str] = os.getenv("REDIS_PASSWORD", None)
    ttl: int = int(os.getenv("REDIS_TTL", "3600"))
    
    @property
    def url(self) -> str:
        if self.password:
            return f"redis://:{self.password}@{self.host}:{self.port}/{self.db}"
        return f"redis://{self.host}:{self.port}/{self.db}"


class ObservabilitySettings(BaseSettings):
    """Arize Phoenix observability configuration"""
    enabled: bool = os.getenv("OBSERVABILITY_ENABLED", "True").lower() == "true"
    phoenix_api_key: Optional[str] = os.getenv("PHOENIX_API_KEY", None)
    phoenix_endpoint: Optional[str] = os.getenv("PHOENIX_ENDPOINT", None)
    sample_rate: float = float(os.getenv("OBSERVABILITY_SAMPLE_RATE", "1.0"))
    trace_enabled: bool = os.getenv("TRACE_ENABLED", "True").lower() == "true"
    jaeger_host: str = os.getenv("JAEGER_HOST", "localhost")
    jaeger_port: int = int(os.getenv("JAEGER_PORT", "6831"))


class MCPSettings(BaseSettings):
    """Model Context Protocol server configuration"""
    enabled: bool = os.getenv("MCP_ENABLED", "True").lower() == "true"
    host: str = os.getenv("MCP_HOST", "127.0.0.1")
    port: int = int(os.getenv("MCP_PORT", "3000"))
    sse_enabled: bool = True
    tools_path: str = os.path.join(os.path.dirname(__file__), "mcp", "tools")


class AgentSettings(BaseSettings):
    """Advanced agent configuration"""
    # Router Agent
    router_model: str = os.getenv("ROUTER_MODEL", "gpt-4-turbo-preview")
    router_temperature: float = float(os.getenv("ROUTER_TEMPERATURE", "0.3"))
    
    # Specialized Agents
    tool_agent_model: str = os.getenv("TOOL_AGENT_MODEL", "gpt-4-turbo-preview")
    knowledge_agent_model: str = os.getenv("KNOWLEDGE_AGENT_MODEL", "gpt-3.5-turbo")
    reasoning_agent_model: str = os.getenv("REASONING_AGENT_MODEL", "gpt-4-turbo-preview")
    creative_agent_model: str = os.getenv("CREATIVE_AGENT_MODEL", "gpt-4-turbo-preview")
    
    # Agent Parameters
    max_iterations: int = int(os.getenv("AGENT_MAX_ITERATIONS", "10"))
    timeout: int = int(os.getenv("AGENT_TIMEOUT", "300"))
    memory_window: int = int(os.getenv("MEMORY_WINDOW", "20"))
    
    # Orchestration
    enable_tool_agent: bool = True
    enable_knowledge_agent: bool = True
    enable_reasoning_agent: bool = True
    enable_creative_agent: bool = True


class AdvancedSettings(BaseSettings):
    """Main advanced configuration"""
    # Application
    app_name: str = "Omnix Agent - Advanced"
    app_version: str = "2.0.0-advanced"
    environment: str = os.getenv("ENVIRONMENT", "development")
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Server
    host: str = os.getenv("HOST", "0.0.0.0" if os.getenv("ENVIRONMENT") == "production" else "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))
    workers: int = int(os.getenv("WORKERS", "1" if os.getenv("ENVIRONMENT") == "development" else "4"))
    
    # API Keys
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: Optional[str] = os.getenv("ANTHROPIC_API_KEY", None)
    
    # Third-party Services
    google_maps_api_key: Optional[str] = os.getenv("GOOGLE_MAPS_API_KEY", None)
    twilio_account_sid: Optional[str] = os.getenv("TWILIO_ACCOUNT_SID", None)
    twilio_auth_token: Optional[str] = os.getenv("TWILIO_AUTH_TOKEN", None)
    stripe_api_key: Optional[str] = os.getenv("STRIPE_API_KEY", None)
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # CORS
    allowed_origins: List[str] = ["http://localhost:3000", "http://localhost:8000", "http://127.0.0.1:8000"]
    
    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Subsystems
    database: DatabaseSettings = DatabaseSettings()
    redis: RedisSettings = RedisSettings()
    observability: ObservabilitySettings = ObservabilitySettings()
    mcp: MCPSettings = MCPSettings()
    agents: AgentSettings = AgentSettings()
    
    class Config:
        env_file = ".env.advanced"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache(maxsize=1)
def get_advanced_settings() -> AdvancedSettings:
    """Get or create advanced settings (cached)"""
    return AdvancedSettings()


# Export for convenience
settings = get_advanced_settings()
