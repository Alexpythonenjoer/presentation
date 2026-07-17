import asyncio
from email.message import EmailMessage
from typing import Optional, Dict, Any
from aiosmtplib import SMTP
from app.core.config import settings
from app.core.logging import get_logger
from app.exceptions import EmailSendException

logger = get_logger(__name__)



async def send_smtp_email(
    to_email: str,
    subject: str,
    body: str,
    html_body: Optional[str] = None
) -> bool:
    """
    Отправляет письмо через SMTP асинхронно.
    Возвращает True при успехе, иначе False (и логирует ошибку).
    """
    try:
        msg = EmailMessage()
        msg["From"] = settings.SMTP_USER
        msg["To"] = to_email
        msg["Subject"] = subject

        if html_body:
            # Если передан HTML, используем альтернативную часть
            msg.set_content(body)  # plain text
            msg.add_alternative(html_body, subtype="html")
        else:
            msg.set_content(body)

        # Подключение к SMTP-серверу
        smtp = SMTP(
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            use_tls=(settings.SMTP_PORT == 587),  # STARTTLS для 587
        )
        await smtp.connect()
        await smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        await smtp.send_message(msg)
        await smtp.quit()

        logger.info(f"Email sent to {to_email} with subject '{subject}'")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        return False

async def send_owner_notification(
    name: str,
    phone: str,
    email: str,
    comment: str,
    ai_analysis: Optional[Dict[str, str]] = None
) -> bool:
    """
    Формирует письмо для владельца сайта.
    Включает все данные обращения и, если есть, результаты AI-анализа.
    """
    subject = f"Новое обращение с сайта от {name}"
    body = (
        f"Имя: {name}\n"
        f"Телефон: {phone}\n"
        f"Email: {email}\n"
        f"Комментарий:\n{comment}\n\n"
    )
    if ai_analysis:
        body += (
            f"AI-анализ:\n"
            f"Тональность: {ai_analysis.get('sentiment', 'unknown')}\n"
            f"Категория: {ai_analysis.get('category', 'unknown')}\n"
        )
    else:
        body += "AI-анализ: недоступен\n"

    return await send_smtp_email(
        to_email=settings.OWNER_EMAIL,
        subject=subject,
        body=body
    )

async def send_user_copy(
    name: str,
    email: str,
    comment: str
) -> bool:
    """
    Отправляет пользователю подтверждение получения обращения.
    """
    subject = "Ваше обращение получено"
    body = (
        f"Здравствуйте, {name}!\n\n"
        f"Мы получили ваше обращение:\n"
        f"\"{comment}\"\n\n"
        f"Спасибо за обращение. Мы свяжемся с вами в ближайшее время.\n\n"
        f"С уважением,\nКоманда сайта"
    )
    return await send_smtp_email(
        to_email=email,
        subject=subject,
        body=body
    )

# Опционально: массовая отправка (если нужно) – но для нашего задания достаточно одиночных.