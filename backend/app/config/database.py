from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

# Вариант 1: Использовать переменные окружения из docker-compose
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql+asyncpg://myuser:mypassword@localhost:5432/mydatabase"
)

# Вариант 2: Собрать URL из отдельных переменных (рекомендуется)
db_user = os.getenv("POSTGRES_USER", "gbu_user")
db_password = os.getenv("POSTGRES_PASSWORD", "gbu_password")
db_host = os.getenv("POSTGRES_HOST", "postgres")  # важно: имя сервиса из docker-compose
db_port = os.getenv("POSTGRES_PORT", "5432")
db_name = os.getenv("POSTGRES_DB", "gbu_db")

DATABASE_URL = f"postgresql+asyncpg://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

engine = create_async_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def get_db():
    async with SessionLocal() as db:
        yield db