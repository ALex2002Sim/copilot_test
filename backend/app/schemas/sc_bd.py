from pydantic import BaseModel, model_validator, Field
from typing import Any, List, Dict, Optional


class ErrorDetail(BaseModel):
    code: str = Field(..., description="Код ошибки")
    message: str = Field(..., description="Сообщение об ошибке")
    details: Optional[Dict[str, Any]] = Field(
        None, description="Дополнительные детали ошибки"
    )


class CheckTgIdResponse(BaseModel):
    success: bool = Field(..., description="Успех или ошибка выполнения запроса")
    data: Optional[Dict[str, Any]] = Field(
        None, description="Основные данные (результат запроса)"
    )
    message: Optional[str] = Field(
        None, description="Сообщение для пользователя (опционально)"
    )
    errors: Optional[List[ErrorDetail]] = Field(
        [], description="Список ошибок (если есть)"
    )
