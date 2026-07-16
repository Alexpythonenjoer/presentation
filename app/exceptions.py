class RateLimitException(Exception):
    """Превышен лимит запросов (429)"""
    def __init__(self, message: str = "Слишком много запросов. Попробуйте позже."):
        self.message = message
        super().__init__(self.message)

class AIUnavailableException(Exception):
    """AI-сервис временно недоступен (но мы падаем мягко, статус 200 с пометкой)"""
    def __init__(self, message: str = "AI-анализ временно недоступен."):
        self.message = message
        super().__init__(self.message)

class EmailSendException(Exception):
    """Ошибка при отправке письма (500)"""
    def __init__(self, message: str = "Не удалось отправить письмо."):
        self.message = message
        super().__init__(self.message)

class ValidationException(Exception):
    """Кастомная ошибка валидации (422), если нужна дополнительная логика"""
    def __init__(self, message: str = "Ошибка валидации данных."):
        self.message = message
        super().__init__(self.message)