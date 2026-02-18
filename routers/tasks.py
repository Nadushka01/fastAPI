from fastapi import APIRouter, HTTPException, Depends, status, Query
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
import schemas
from crud import TaskRepository
from database import get_db

router = APIRouter(
    prefix="/tasks",
    tags=["Задачи"]
)


async def get_repository(db: AsyncSession = Depends(get_db)):
    return TaskRepository(db)


@router.get("/",
            response_model=List[schemas.TaskResponse],
            summary="Получить все задачи",
            description="Возвращает список задач с возможностью фильтрации и пагинации")
async def get_tasks(
        пропустить: int = Query(0, ge=0, description="Сколько задач пропустить"),
        лимит: int = Query(10, ge=1, le=100, description="Сколько задач показать"),
        выполнена: Optional[bool] = Query(None, description="Фильтр по статусу выполнения"),
        repo: TaskRepository = Depends(get_repository)
):
    задачи = await repo.get_all(skip=пропустить, limit=лимит, completed=выполнена)
    return задачи


@router.get("/stats",
            summary="Статистика задач",
            description="Показывает общую статистику по задачам")
async def get_statistics(repo: TaskRepository = Depends(get_repository)):
    всего = await repo.count()
    выполнено = await repo.count(completed=True)
    в_работе = await repo.count(completed=False)

    return {
        "всего_задач": всего,
        "выполнено": выполнено,
        "в_работе": в_работе,
        "прогресс": f"{round(выполнено / всего * 100, 2) if всего > 0 else 0}%"
    }


@router.get("/{task_id}",
            response_model=schemas.TaskResponse,
            summary="Получить задачу по ID")
async def get_task(
        task_id: int,
        repo: TaskRepository = Depends(get_repository)
):
    задача = await repo.get_by_id(task_id)
    if задача is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с id {task_id} не найдена"
        )
    return задача


@router.post("/",
             response_model=schemas.TaskResponse,
             status_code=status.HTTP_201_CREATED,
             summary="Создать новую задачу")
async def create_task(
        задача: schemas.TaskCreate,
        repo: TaskRepository = Depends(get_repository)
):
    return await repo.create(задача)


@router.put("/{task_id}",
            response_model=schemas.TaskResponse,
            summary="Обновить задачу")
async def update_task(
        task_id: int,
        задача: schemas.TaskUpdate,
        repo: TaskRepository = Depends(get_repository)
):
    обновленная_задача = await repo.update(task_id, задача)
    if обновленная_задача is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с id {task_id} не найдена"
        )
    return обновленная_задача


@router.delete("/{task_id}",
               status_code=status.HTTP_204_NO_CONTENT,
               summary="Удалить задачу")
async def delete_task(
        task_id: int,
        repo: TaskRepository = Depends(get_repository)
):
    удалена = await repo.delete(task_id)
    if not удалена:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача с id {task_id} не найдена"
        )
    return None