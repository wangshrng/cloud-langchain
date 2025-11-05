# 项目配置类
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    
    # redis配置
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_MAX_CONNECTIONS: int = 10

    # mysql配置
    MYSQL_HOST: str = ""
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = ""
    MYSQL_DB: str = ""
    MYSQL_CHAR_SET: str = "utf8mb4"


    # 应用配置
    APP_NAME: str = ""
    DEBUG: bool = True

    # jwt配置
    JWT_SECRET: str = ""
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_LOGIN_SUBJECT: str = ""

    # LLM配置
    LLM_MODEL_NAME: str = "qwen-plus"
    LLM_BASE_URL: str = ""
    LLM_API_KEY: str = ""
    LLM_TEMPERATURE: float = 0.7
    LLM_STREAMING: bool = True


    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()