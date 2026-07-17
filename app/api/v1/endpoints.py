from fastapi import APIRouter, Request, status
from app.models.schemas import ContactForm, ContactResponse, HealthResponse, MetricsResponse, AIAnalysis
from app.services.ai_service import analyze_comment
from app.services.email_service import send_owner_notification, send_user_copy
from app.services.rate_limiter import rate_limiter
from app.services.stats_service import stats_service
from app.core.logging import get_logger
from app.exceptions import RateLimitException, EmailSendException
import datetime

logger = get_logger(__name__)
router = APIRouter()

@router.post("/contact", response_model=ContactResponse, status_code=status.HTTP_200_OK)
async def submit_contact(request: Request, form: ContactForm):
    """
    Обработка формы обратной связи:
    - Валидация данных
    - Rate limiting по IP
    - AI-анализ комментария (с fallback)
    - Отправка email-уведомлений
    - Обновление статистики
    """
    # 1. Получение IP-адреса клиента
    client_ip = request.client.host
    # Если за прокси, используем заголовок X-Forwarded-For (опционально)
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()

    logger.info(f"Processing contact from IP {client_ip}, email={form.email}")

    # 2. Rate limiting
    try:
        rate_limiter.check_and_update(client_ip)
    except RateLimitException as e:
        logger.warning(f"Rate limit exceeded for IP {client_ip}")
        raise  # пробрасываем для глобального обработчика

    # 3. AI-анализ (асинхронно)
    ai_result = await analyze_comment(form.comment)
    if ai_result:
        logger.info(f"AI analysis result: {ai_result}")
        analysis_model = AIAnalysis(**ai_result)
    else:
        analysis_model = None
        logger.warning("AI analysis returned None, using fallback")

    # 4. Отправка писем (параллельно)
    import asyncio
    owner_task = send_owner_notification(
        name=form.name,
        phone=form.phone,
        email=form.email,
        comment=form.comment,
        ai_analysis=ai_result  # может быть None
    )
    user_task = send_user_copy(
        name=form.name,
        email=form.email,
        comment=form.comment
    )
    # Ждём обе отправки, но не прерываем при ошибке (внутри они логируют)
    results = await asyncio.gather(owner_task, user_task, return_exceptions=True)
    # Можно проверить результаты для логирования
    for i, res in enumerate(results):
        if isinstance(res, Exception):
            logger.error(f"Email send error (task {i}): {res}")
        elif res is False:
            logger.warning(f"Email send failed (task {i})")

    # 5. Обновление статистики
    stats_service.increment()

    # 6. Формирование ответа
    response_data = {
        "status": "success",
        "message": "Ваше обращение отправлено. Скоро мы свяжемся с вами.",
        "analysis": analysis_model
    }
    return ContactResponse(**response_data)

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка состояния сервиса."""
    return HealthResponse(
        status="ok",
        timestamp=datetime.datetime.now().isoformat()
    )

@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Возвращает статистику обращений."""
    stats = stats_service.get_stats()
    return MetricsResponse(
        total_requests=stats["total_requests"],
        today_requests=stats["today_requests"]
    )