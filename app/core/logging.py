import logging
from logging.handlers import RotatingFileHandler
import sys
from app.core.context import get_request_id
from app.core.config import settings

class RequestIdFilter(logging.Filter):
    def filter(self, record):
        record.request_id = get_request_id()
        return True


def setup_logging() -> None:
    """
    Настраивает корневой логгер:
    - Консоль: уровень INFO
    - Файл: уровень DEBUG с ротацией (макс. 5 МБ, хранить 3 бэкапа)
    """
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Очищаем существующие хендлеры (чтобы не дублировать при перезагрузке)
    if root_logger.hasHandlers():
        root_logger.handlers.clear()

    # Хендлер для консоли
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(log_format, date_format))
    console_handler.addFilter(RequestIdFilter())
    root_logger.addHandler(console_handler)

    # Хендлер для файла с ротацией
    file_handler = RotatingFileHandler(
        settings.LOG_FILE,
        maxBytes=5 * 1024 * 1024,  # 5 МБ
        backupCount=3,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(log_format, date_format))
    file_handler.addFilter(RequestIdFilter())
    root_logger.addHandler(file_handler)


# Функция для получения логгера по имени модуля
def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)