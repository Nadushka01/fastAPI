from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TaskCreate(BaseModel):
    название: str = Field(..., min_length=1, max_length=100, description="Название задачи")
    описание: Optional[str] = Field(None, max_length=500, description="Описание задачи")

    class Config:
        populate_by_name = True
        alias_generator = None


class TaskUpdate(BaseModel):
    название: Optional[str] = Field(None, min_length=1, max_length=100)
    описание: Optional[str] = Field(None, max_length=500)
    выполнена: Optional[bool] = Field(None)


class TaskResponse(BaseModel):
    id: int
    название: str
    описание: Optional[str]
    выполнена: bool
    создана: datetime

    class Config:
        from_attributes = True
        populate_by_name = True


class TaskFilterParams(BaseModel):
    пропустить: int = Field(0, ge=0, description="Сколько записей пропустить")
    лимит: int = Field(10, ge=1, le=100, description="Сколько показать")
    выполнена: Optional[bool] = Field(None, description="Фильтр по статусу")