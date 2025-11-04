from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from app import crud, models, schemas
from app.database import SessionLocal, engine, get_db
from app.config import settings

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# НЕ создаем таблицы автоматически
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Система мониторинга аккумуляторных батарей",
    version=settings.PROJECT_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Настройка статических файлов и шаблонов
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Middleware для логирования
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"{request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response

# ===== ПРОСТЫЕ ENDPOINTS БЕЗ БД =====

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def read_root(request: Request):
    return templates.TemplateResponse("base.html", {"request": request})

@app.get("/health", include_in_schema=False)
async def health_check():
    return {"status": "healthy", "service": settings.PROJECT_NAME}

@app.get("/test-db")
async def test_db_connection(db: Session = Depends(get_db)):
    """Тестовый endpoint для проверки подключения к БД"""
    try:
        # Простая проверка подключения
        db.execute("SELECT 1")
        return {"status": "success", "message": "Подключение к БД работает"}
    except Exception as e:
        return {"status": "error", "message": f"Ошибка подключения к БД: {str(e)}"}

# ===== API ENDPOINTS (пока без сложной логики) =====

@app.get("/api/devices/", response_model=List[schemas.Device])
def read_devices(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список устройств - упрощенная версия"""
    try:
        return crud.get_devices(db=db, skip=skip, limit=limit)
    except Exception as e:
        logger.error(f"Ошибка получения устройств: {str(e)}")
        return []

@app.get("/api/batteries/", response_model=List[schemas.Battery])
def read_batteries(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список АКБ - упрощенная версия"""
    try:
        return crud.get_batteries(db=db, skip=skip, limit=limit)
    except Exception as e:
        logger.error(f"Ошибка получения АКБ: {str(e)}")
        return []

# Обработчик необработанных исключений
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Необработанное исключение: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Внутренняя ошибка сервера"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )