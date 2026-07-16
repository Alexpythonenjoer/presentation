import json
import os
from typing import Any, Dict, List, Union
from filelock import FileLock

def read_json(filepath: str) -> Union[Dict, List, None]:
    """
    Безопасно читает JSON-файл. Если файл отсутствует или повреждён — возвращает None.
    """
    if not os.path.exists(filepath):
        return None

    lock = FileLock(f"{filepath}.lock")
    with lock:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None

def write_json(filepath: str, data: Union[Dict, List]) -> bool:
    """
    Безопасно записывает данные в JSON-файл (с блокировкой и временным файлом).
    """
    dir_path = os.path.dirname(filepath)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)

    lock = FileLock(f"{filepath}.lock")
    with lock:
        temp_file = f"{filepath}.tmp"
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(temp_file, filepath)  # атомарная замена
            return True
        except (IOError, TypeError):
            return False