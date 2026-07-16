import time
from datetime import datetime
from typing import Dict, Any
from app.core.config import settings
from app.core.logging import get_logger
from app.utils.file_handlers import read_json, write_json

logger = get_logger(__name__)

class StatsService:
    def __init__(self):
        self.filepath = settings.STATS_FILE
        # Если файла нет – создаём с начальными данными
        if read_json(self.filepath) is None:
            self._init_stats()

    def _init_stats(self) -> None:
        """Инициализирует файл статистики."""
        initial_data = {
            "total": 0,
            "today_count": 0,
            "last_date": datetime.now().date().isoformat()
        }
        write_json(self.filepath, initial_data)

    def _load_stats(self) -> Dict[str, Any]:
        """Загружает статистику из файла."""
        data = read_json(self.filepath)
        if data is None:
            self._init_stats()
            data = read_json(self.filepath)
        return data

    def _save_stats(self, data: Dict[str, Any]) -> None:
        """Сохраняет статистику."""
        write_json(self.filepath, data)

    def increment(self) -> None:
        """Увеличивает общий счётчик и обновляет счётчик за сегодня."""
        data = self._load_stats()
        today = datetime.now().date().isoformat()
        # Если сегодняшняя дата не совпадает с last_date – сбрасываем today_count
        if data.get("last_date") != today:
            data["today_count"] = 0
            data["last_date"] = today
        # Увеличиваем
        data["total"] = data.get("total", 0) + 1
        data["today_count"] = data.get("today_count", 0) + 1
        self._save_stats(data)
        logger.info(f"Stats incremented: total={data['total']}, today={data['today_count']}")

    def get_stats(self) -> Dict[str, int]:
        """Возвращает текущую статистику."""
        data = self._load_stats()
        return {
            "total_requests": data.get("total", 0),
            "today_requests": data.get("today_count", 0)
        }

# Глобальный экземпляр
stats_service = StatsService()