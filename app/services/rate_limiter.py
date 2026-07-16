import time
from typing import Dict, List
from app.core.config import settings
from app.core.logging import get_logger
from app.utils.file_handlers import read_json, write_json
from app.exceptions import RateLimitException

logger = get_logger(__name__)

class RateLimiter:
    def __init__(self):
        self.filepath = settings.RATE_LIMIT_FILE
        self.max_requests = settings.RATE_LIMIT_REQUESTS
        self.period = settings.RATE_LIMIT_PERIOD  # секунд

    def _load_data(self) -> Dict[str, List[float]]:
        """Загружает данные из файла, возвращает словарь IP -> список timestamp."""
        data = read_json(self.filepath)
        if data is None:
            return {}
        return data

    def _save_data(self, data: Dict[str, List[float]]) -> None:
        """Сохраняет данные в файл."""
        write_json(self.filepath, data)

    def _clean_old_entries(self, data: Dict[str, List[float]]) -> Dict[str, List[float]]:
        """Удаляет записи старше period для всех IP."""
        now = time.time()
        for ip, timestamps in data.items():
            # Оставляем только те, что не старше period
            data[ip] = [ts for ts in timestamps if now - ts <= self.period]
        return data

    def check_and_update(self, ip: str) -> None:
        """
        Проверяет, может ли IP отправить запрос.
        Если превышен лимит – выбрасывает RateLimitException.
        Иначе добавляет текущий timestamp и сохраняет.
        """
        # Загружаем данные
        data = self._load_data()
        # Очищаем старые записи
        data = self._clean_old_entries(data)
        # Получаем список записей для данного IP
        timestamps = data.get(ip, [])
        # Проверяем лимит
        if len(timestamps) >= self.max_requests:
            logger.warning(f"Rate limit exceeded for IP {ip} (count={len(timestamps)})")
            raise RateLimitException(
                f"Превышен лимит запросов. Максимум {self.max_requests} за {self.period} секунд."
            )
        # Добавляем текущий timestamp
        timestamps.append(time.time())
        data[ip] = timestamps
        # Сохраняем обратно
        self._save_data(data)
        logger.info(f"Rate limit check passed for IP {ip}, count={len(timestamps)}")

# Создаём глобальный экземпляр (синглтон)
rate_limiter = RateLimiter()