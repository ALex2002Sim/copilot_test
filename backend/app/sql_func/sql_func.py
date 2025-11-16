from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from config.database import *
from config.models import *


async def is_employee_in_db_by_tg_id(tg_id: int, db) -> bool:
    """
    Функция для проверки существования пользователя в БД.

    :param tg_id: ID пользователя (целое число).
    :type tg_id: int
    :param db: База данных.

    :return: Сообщение о наличии или отсутствии пользователя.
    :rtype: bool
    """
    query = select(Employee).where(Employee.tg_id == tg_id)
    result = await db.execute(query)
    user = result.scalars().first()
    if user is None:
        return False
    else:
        return True