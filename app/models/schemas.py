import re
from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional

class ContactForm(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, description="Имя пользователя")
    phone: str = Field(..., description="Номер телефона в формате +7XXXXXXXXXX")
    email: EmailStr = Field(..., description="Электронная почта")
    comment: str = Field(..., min_length=1, max_length=1000, description="Текст обращения")

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        # Простая проверка для российских номеров (+7XXXXXXXXXX)
        pattern = r"^\+7\d{10}$"
        if not re.match(pattern, value):
            raise ValueError("Телефон должен быть в формате +7XXXXXXXXXX (11 цифр)")
        return value

# Модель для AI-анализа (внутренняя, но может быть частью ответа)
class AIAnalysis(BaseModel):
    sentiment: str  # positive / neutral / negative / unknown
    category: str   # question / complaint / suggestion / other / unknown

# Модель ответа на POST /contact
class ContactResponse(BaseModel):
    status: str = "success"
    message: str = "Ваше обращение отправлено. Скоро мы свяжемся с вами."
    analysis: Optional[AIAnalysis] = None

# Модель для /health
class HealthResponse(BaseModel):
    status: str
    timestamp: str

# Модель для /metrics
class MetricsResponse(BaseModel):
    total_requests: int
    today_requests: int