from pydantic import BaseModel, Field


class Answer(BaseModel):
    summary: str = Field(description="Краткий ответ")
    confidence: float = Field(description="Уверенность от 0 до 1")
