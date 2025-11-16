from aiogram import Router, F, types
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    ReplyKeyboardRemove,
    KeyboardButton,
    ContentType,
    Message,
    BufferedInputFile,
    Document,
    FSInputFile,
    ReplyKeyboardMarkup,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
)
from aiogram_dialog import DialogManager, StartMode
from tgbot.dialogs.states import MainMenu
from tgbot.config import *
import httpx

user_router = Router()


@user_router.message(CommandStart())
async def user_start(message: Message, dialog_manager: DialogManager):
    url = f"{host}/db/is_employees_in_db/{message.from_user.id}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        if response.status_code == 404:
            await message.answer(
                text="Вы не зарегестированны в системе, обратитесь к администраторам системы. (@Stefani25, @sasha_simakov)"
            )
        elif response.status_code == 200:
            await dialog_manager.start(MainMenu.main, mode=StartMode.RESET_STACK)
        else:
            await message.answer(
                text="Упс. Что то пошло не так в системе, мы активно работаем над тем чтобы починить её в кратчайшие сроки."
            )
