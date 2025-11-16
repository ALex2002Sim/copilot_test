from fastapi import APIRouter, Depends
from schemas.sc_processing import *
from sql_func.sql_func import *
from config.database import *
from config.models import *
from processing.f_processing import *

from fastapi import APIRouter, HTTPException

router = APIRouter()


@router.get("/")
async def read_users():
    return [{"router": "pr"}]

@router.post("/extract_client_input_data")
async def extract_client_input_data(sch: ExcelFileUrl):
    try:
        info = await get_dict_from_excel(sch.file_url)
        return {
                "success": True,
                "data": info,
                "message": "Форматирование прошло успешно.",
                "errors": [],
            }
    except:
        raise HTTPException(status_code=500)