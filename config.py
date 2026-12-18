from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Multi-Agent AI Platform"
    
    # Database
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: str = ""
    POSTGRES_DB: str = "multi_agent_db"
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 
    
    # Security
    SECRET_KEY: str = "" # Use a secure key in prod
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440 # 1 day
    
    # LLM (Groq & OpenAI)
    GROQ_API_KEYS: str = ""
    OPENAI_API_KEY: str = ""

    # Search Engines
    TAVILY_API_KEY: str = ""
    BRAVE_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    GOOGLE_CX: str = ""
    
    # GitHub Integration
    GITHUB_TOKEN: str = ""

    @property
    def async_database_url(self) -> str:
        return f"sqlite+aiosqlite:///./test.db"

settings = Settings()
