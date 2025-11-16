from fastapi import Depends, FastAPI, HTTPException, Request
from routers.r_database import router as db_router
from routers.r_ai_model import router as ai_router
from routers.r_processing import router as pr_router
from redis.asyncio import Redis
from contextlib import asynccontextmanager
import uvicorn
import os

# Функция lifespan — для инициализации и закрытия Redis
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Используем имя сервиса из docker-compose вместо localhost
    redis_host = os.getenv("REDIS_HOST", "redis")
    redis_port = int(os.getenv("REDIS_PORT", "6379"))
    
    app.state.redis = Redis(
        host=redis_host, 
        port=redis_port, 
        db=0, 
        decode_responses=True
    )
    
    # Проверяем подключение к Redis
    try:
        await app.state.redis.ping()
        print("✅ Redis connected successfully")
    except Exception as e:
        print(f"❌ Redis connection failed: {e}")
        raise
    
    yield
    
    # Закрываем подключение
    await app.state.redis.close()

app = FastAPI(lifespan=lifespan)

app.include_router(db_router, prefix="/db", tags=["db"])
app.include_router(ai_router, prefix="/ai", tags=["ai"])
app.include_router(pr_router, prefix="/pr", tags=["pr"])

@app.get("/")
async def read_root():
    return {"GBU": "Мы едем выбивать долги, готовься."}

@app.get("/health")
async def health_check():
    """Эндпоинт для проверки здоровья сервиса"""
    try:
        # Проверяем Redis
        redis_ok = await app.state.redis.ping()
        return {
            "status": "healthy",
            "redis": "connected" if redis_ok else "disconnected"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {e}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)