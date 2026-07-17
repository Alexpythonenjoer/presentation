import contextvars
import uuid
from typing import Optional

request_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("request_id", default=None)

def get_request_id() -> str:
    """Возвращает текущий request_id или генерирует новый, если его нет."""
    req_id = request_id_var.get()
    if req_id is None:
        req_id = generate_request_id()
        request_id_var.set(req_id)
    return req_id

def generate_request_id() -> str:
    return str(uuid.uuid4())[:8]  # Короткий ID для читаемости