import asyncio
from database import AsyncSessionLocal, engine, Base
from crud import TaskRepository
from schemas import TaskCreate, TaskUpdate


async def заполнить_базу():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    print("Таблицы созданы")

    # Создаем сессию
    async with AsyncSessionLocal() as сессия:
        репозиторий = TaskRepository(сессия)

        тестовые_задачи = [
            TaskCreate(название="Купить продукты", описание="Молоко, хлеб, яйца"),
            TaskCreate(название="Сделать домашнее задание", описание="Решить задачи по математике"),
            TaskCreate(название="Позвонить родителям", описание="Узнать как дела"),
            TaskCreate(название="Сходить в спортзал", описание="Тренировка в 18:00"),
            TaskCreate(название="Почитать книгу", описание="Закончить главу 5"),
            TaskCreate(название="Заплатить за интернет", описание="До 25 числа"),
            TaskCreate(название="Убраться в квартире", описание="Влажная уборка"),
        ]

        созданные_задачи = []
        for задача in тестовые_задачи:
            созданная = await репозиторий.create(задача)
            созданные_задачи.append(созданная)
            print(f" Создана задача: {созданная.title} (ID: {созданная.id})")

        if len(созданные_задачи) >= 3:
            обновление1 = TaskUpdate(выполнена=True)
            обновление2 = TaskUpdate(выполнена=True)
            await репозиторий.update(созданные_задачи[0].id, обновление1)
            await репозиторий.update(созданные_задачи[2].id, обновление2)
            print(" Отмечены выполненные задачи")

        все_задачи = await репозиторий.get_all(limit=10)

        всего = await репозиторий.count()
        выполнено = await репозиторий.count(completed=True)
        в_работе = await репозиторий.count(completed=False)

        print(f"\n Статистика:")
        print(f"   Всего задач: {всего}")
        print(f"   ✅ Выполнено: {выполнено}")
        print(f"    В работе: {в_работе}")
        print(f"   Прогресс: {round(выполнено / всего * 100, 2) if всего > 0 else 0}%")

        # Показываем задачи
        print(f"\n Список задач:")
        for задача in все_задачи:
            статус = "✅" if задача.is_completed else "⏳"
            print(f"   {статус} [{задача.id}] {задача.title}")
            if задача.description:
                print(f"       📝 {задача.description}")


if __name__ == "__main__":
    asyncio.run(заполнить_базу())