import time
import uuid
from fastapi.responses import FileResponse
from fastapi import FastAPI, Request, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import router
from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.exceptions import (
    RateLimitException,
    AIUnavailableException,
    EmailSendException,
    ValidationException
)
from app.core.context import request_id_var

# Настраиваем логирование ПЕРВЫМ делом
setup_logging()
logger = get_logger(__name__)

# Создаём приложение
app = FastAPI(
    title="Landing Backend API",
    description=(
        "API для лендинга с формой обратной связи, "
        "AI-анализом комментариев (OpenAI), отправкой email, "
        "rate limiting и сбором статистики."
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    contact={
        "name": "Alex",
        "email": "egenijbruks@gmail.com",
    },
    license_info={
        "name": "MIT",
    },
)
app.mount("/static", StaticFiles(directory="static"), name="static")
@app.get("/")
async def root():
    return FileResponse("static/index.html")

# Настройка CORS (для тестов разрешаем всё)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Глобальные обработчики исключений ----------
@app.exception_handler(RateLimitException)
async def rate_limit_exception_handler(request: Request, exc: RateLimitException):
    logger.warning(f"Rate limit exceeded for {request.client.host}: {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={"detail": exc.message}
    )


@app.exception_handler(EmailSendException)
async def email_send_exception_handler(request: Request, exc: EmailSendException):
    logger.error(f"Email send error: {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": exc.message}
    )


@app.exception_handler(ValidationException)
async def validation_exception_handler(request: Request, exc: ValidationException):
    logger.warning(f"Validation error: {exc.message}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.message}
    )


# Обработчик для всех остальных непредвиденных ошибок
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Внутренняя ошибка сервера."}
    )
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Возвращает красивое JSON-сообщение об ошибках валидации."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    logger.warning(f"Validation error for {request.url.path}: {errors}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Ошибка валидации данных.", "errors": errors}
    )

# ---------- Middleware для логирования запросов ----------
@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Проверяем заголовок или генерируем новый
    req_id = request.headers.get("X-Request-ID", str(uuid.uuid4())[:8])
    token = request_id_var.set(req_id)

    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url.path}")

    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        logger.info(
            f"Completed {request.method} {request.url.path} -> {response.status_code} (took {process_time:.4f}s)")
        # Прокидываем ID обратно в заголовок ответа для клиента
        response.headers["X-Request-ID"] = req_id
        return response
    except Exception as e:
        process_time = time.time() - start_time
        logger.error(f"Error processing {request.method} {request.url.path}: {e}")
        raise
    finally:
        request_id_var.reset(token)


# ---------- Корневой эндпоинт (для проверки) ----------
@app.get("/")
async def root():
    return {"message": "Landing Backend API is running. Go to /docs for Swagger."}

app.include_router(router, prefix="/api/v1")