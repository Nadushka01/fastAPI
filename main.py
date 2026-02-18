from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import tasks
from database import engine, Base
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print(" База данных инициализирована")
    print(" Сервер запущен на http://localhost:8000")
    print(" Документация Swagger: http://localhost:8000/swagger")

    yield

    await engine.dispose()
    print(" База данных отключена")


app = FastAPI(
    title="Todo API",
    description="API для управления задачами на FastAPI",
    version="1.0.0",
    docs_url="/swagger",
    redoc_url="/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router)


@app.get("/")
async def root():
    return {
        "message": "Todo API",
        "version": "1.0.0",
        "endpoints": {
            "tasks": "/tasks",
            "stats": "/tasks/stats",
            "docs": "/swagger"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "connected"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )