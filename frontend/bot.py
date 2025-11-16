import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram_dialog import setup_dialogs
from tgbot.dialogs import *
from tgbot.handlers import *
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
print(BOT_TOKEN)
bot = Bot(token=BOT_TOKEN)


async def main() -> None:

    dp = Dispatcher(storage=MemoryStorage())

    dp.include_routers(*routers_list)
    dp.include_routers(*router_list_dilog)

    setup_dialogs(dp)

    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Exit")
