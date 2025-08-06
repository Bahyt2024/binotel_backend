import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.workflows.workflow_manager import WorkflowManager
from app.config import settings

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Создаем экземпляр WorkflowManager
workflow_manager = WorkflowManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Контекстный менеджер для запуска и остановки приложения
    """
    # Запуск приложения
    logger.info("Запуск WhatsApp Automation API")
    
    try:
        # Инициализируем WorkflowManager
        await workflow_manager.initialize()
    except Exception as e:
        logger.error(f"Ошибка инициализации WorkflowManager: {e}")
    
    yield
    
    # Остановка приложения
    logger.info("Остановка WhatsApp Automation API")


# Создаем экземпляр FastAPI
app = FastAPI(
    title="WhatsApp Automation API",
    description="API для автоматизации отправки WhatsApp сообщений на основе звонков из Binotel",
    version="1.0.0",
    lifespan=lifespan
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем маршруты
app.include_router(router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    ) 