from fastapi import APIRouter, Depends
from schemas.sc_bd import *
from sql_func.sql_func import *
from config.database import *
from config.models import *

from fastapi import APIRouter, HTTPException

router = APIRouter()


@router.get("/")
async def read_users():
    return [{"router": "db"}]


@router.get("/is_employees_in_db/{tg_id}")
async def check_tg_id(tg_id: int, db: AsyncSession = Depends(get_db)):
    """
    Проверяет, существует ли пользователь с указанным tg_id в таблице employees.

    :param tg_id: ID пользователя (целое число).
    
    :return: Сообщение о наличии или отсутствии пользователя.
    """
    rez = await is_employee_in_db_by_tg_id(tg_id, db)
    if rez:
        return {
            "success": True,
            "data": {"employees": True},
            "message": "Пользователь успешно найден",
            "errors": [],
        }
    else:
        raise HTTPException(
            status_code=404,
            detail=CheckTgIdResponse(
                success=False,
                data=None,
                message="Пользователь не найден",
                errors=[
                    ErrorDetail(
                        code="USER_NOT_FOUND",
                        message="Пользователь с указанным tg_id не существует",
                        details={"tg_id": tg_id},
                    )
                ],
            ).model_dump(),
        )
