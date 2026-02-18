from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.sql import func
from typing import List, Optional
import models
import schemas


class TaskRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self, skip: int = 0, limit: int = 10, completed: Optional[bool] = None):
        query = select(models.Task)

        if completed is not None:
            query = query.where(models.Task.is_completed == completed)

        query = query.offset(skip).limit(limit).order_by(models.Task.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_by_id(self, task_id: int):
        query = select(models.Task).where(models.Task.id == task_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create(self, task: schemas.TaskCreate):
        db_task = models.Task(
            title=task.название,
            description=task.описание
        )
        self.db.add(db_task)
        await self.db.commit()
        await self.db.refresh(db_task)
        return db_task

    async def update(self, task_id: int, task: schemas.TaskUpdate):
        query = select(models.Task).where(models.Task.id == task_id)
        result = await self.db.execute(query)
        db_task = result.scalar_one_or_none()

        if db_task:
            update_data = {}
            if task.название is not None:
                update_data['title'] = task.название
            if task.описание is not None:
                update_data['description'] = task.описание
            if task.выполнена is not None:
                update_data['is_completed'] = task.выполнена

            for key, value in update_data.items():
                setattr(db_task, key, value)

            await self.db.commit()
            await self.db.refresh(db_task)
            return db_task
        return None

    async def delete(self, task_id: int):
        query = select(models.Task).where(models.Task.id == task_id)
        result = await self.db.execute(query)
        db_task = result.scalar_one_or_none()

        if db_task:
            await self.db.delete(db_task)
            await self.db.commit()
            return True
        return False

    async def count(self, completed: Optional[bool] = None):
        query = select(func.count()).select_from(models.Task)
        if completed is not None:
            query = query.where(models.Task.is_completed == completed)
        result = await self.db.execute(query)
        return result.scalar()