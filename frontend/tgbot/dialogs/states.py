from aiogram.fsm.state import State, StatesGroup


# Основное меню
class MainMenu(StatesGroup):
    main = State()


class OneSession(StatesGroup):
    client_data = State()
    client_data_check = State()
    audio = State()
    text_from_audio = State()
    rec = State()
    rec_add_audio = State()
    rec_add_audio_text = State()
    rez_report = State()
