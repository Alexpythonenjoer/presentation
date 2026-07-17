import json
import openai
from typing import Optional, Dict
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


# Инициализация клиента OpenAI (используем новую версию библиотеки)
client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def analyze_comment(comment: str) -> Optional[Dict[str, str]]:
    """
    Отправляет запрос к OpenAI для анализа комментария.
    Возвращает словарь с полями 'sentiment' и 'category' или None при ошибке.
    """
    prompt = (
        "Проанализируй следующий комментарий пользователя. "
        "Определи:\n"
        "1) Тональность: позитивная (positive), нейтральная (neutral) или негативная (negative).\n"
        "2) Тип запроса: вопрос (question), жалоба (complaint), предложение (suggestion) или другое (other).\n"
        "Верни ответ строго в формате JSON с ключами 'sentiment' и 'category'.\n"
        "Например: {\"sentiment\": \"positive\", \"category\": \"suggestion\"}\n\n"
        f"Комментарий: \"{comment}\""
    )

    try:
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",  # или "gpt-4o-mini" для экономии
            messages=[
                {"role": "system", "content": "Ты помощник, анализирующий тексты."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=60,
            timeout=10.0  # таймаут 10 секунд
        )

        # Извлекаем ответ модели
        result_text = response.choices[0].message.content.strip()
        logger.debug(f"OpenAI response: {result_text}")

        # Пытаемся распарсить JSON
        # Иногда модель может вернуть текст с пояснениями, поэтому ищем JSON-блок
        # Попробуем найти фигурные скобки
        import re
        json_match = re.search(r"\{.*\}", result_text, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
        else:
            data = json.loads(result_text)

        # Проверяем наличие полей
        sentiment = data.get("sentiment")
        category = data.get("category")
        if sentiment not in ["positive", "neutral", "negative"]:
            sentiment = "unknown"
        if category not in ["question", "complaint", "suggestion", "other"]:
            category = "unknown"

        return {"sentiment": sentiment, "category": category}

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse OpenAI response: {e}. Response: {result_text}")
        return None
    except openai.APITimeoutError as e:
        logger.error(f"OpenAI API timeout: {e}")
        return None
    except openai.APIError as e:
        logger.error(f"OpenAI API error: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error in AI service: {e}", exc_info=True)
        return None