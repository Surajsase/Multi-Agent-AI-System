from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Multi-Agent AI Platform"
    
    # Database
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: str = "5432"
    POSTGRES_DB: str = "multi_agent_db"
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    
    # Security
    SECRET_KEY: str = "404E635266556A586E3272357538782F413F4428472B4B6250645367566B5970" # Use a secure key in prod
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440 # 1 day
    
    # LLM (Groq & OpenAI)
    GROQ_API_KEYS: str = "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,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"
    OPENAI_API_KEY: str = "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"

    # Search Engines
    TAVILY_API_KEY: str = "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"
    BRAVE_API_KEY: str = ""
    GOOGLE_API_KEY: str = "AIzaSyBev6QSZTCu06VL-NmlDOt19sQSyZRjYiE"
    GOOGLE_CX: str = "94f507e5028e045ea"
    
    # GitHub Integration
    GITHUB_TOKEN: str = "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"

    @property
    def async_database_url(self) -> str:
        return f"sqlite+aiosqlite:///./test.db"

settings = Settings()
