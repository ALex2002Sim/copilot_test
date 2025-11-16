from dataclasses import dataclass
from aiogram_dialog import Dialog, DialogManager, Window, SubManager
from aiogram_dialog.widgets.input import TextInput, MessageInput
from aiogram.types import ContentType
from aiogram_dialog.widgets.kbd import (
    Back,
    Button,
    Cancel,
    Column,
    Next,
    Row,
    ScrollingGroup,
    Select,
    Start,
    Multiselect,
    Group,
    Radio,
    NumberedPager,
    Url,
)
from aiogram_dialog.widgets.media import StaticMedia, DynamicMedia
from aiogram_dialog.widgets.text import Jinja, List
from aiogram_dialog.widgets.text import Const, Format, Multi, Case
from tgbot.dialogs.callbacks import *
from tgbot.dialogs.states import *
from tgbot.dialogs.getters import *
from aiogram import F
from tgbot.dialogs.phrases import *
import random

main_menu_dialog = Dialog(
    Window(
        Const("<b>Привет! Это главное меню бота ГРУ</b>"),
        Button(Const("Начать новую сессию"), id="new_ses", on_click=on_audio),
        Button(Const("История закрытых мною сессий"), id="histor_ses"),
        state=MainMenu.main,
        parse_mode="HTML"
    )
)

one_session = Dialog(
    Window(
        Const(f"<b>{random.choice(start_message)}</b>"),
        MessageInput(input_client_data, content_types=[ContentType.DOCUMENT]),
        state = OneSession.client_data,
        parse_mode="HTML"
    ),
    Window(
        Const(f"<b>{random.choice(document_parse_phrases)}</b>\n"),
        Format("<b>ID Клиента :</b>\n{id_client}\n"),
        Format("<b>Цель выезда :</b>\n{purpose}\n"),
        Format("<b>Адресс места ведения бизнеса :</b>\n{business_address}\n"),
        Format("<b>Адресс места жительства должника :</b>\n{client_address}\n"),
        Format("<b>Актуальный номер телефона должника :</b>\n{client_phone_number}\n"),
        Format("<b>Информация по кредитному договору :</b>\n{information_loan_agreement}\n"),
        Format("<b>Категория проблемной зоны и критерии проблемности :</b>\n{problematic_criteria}\n"),
        Format("<b>Наличие ранее заключённых соглашений реструктуризации/медиации :</b>\n{availability_agreement_r_m}\n"),
        Format("<b>Наличие залога :</b>\n{availability_deposit}\n"),
        Format("<b>Имущество :</b>\n{deposit_things}\n"),
        Const(f"<i>{random.choice(validation_messages)}</i>"),
        Button(Const("Отправить другой файл"),id="excel_again",on_click=excel_again),
        Next(Const("Далее")),
        state = OneSession.client_data_check,
        getter = get_client_info,
        parse_mode="HTML"
    ),
    Window(
        Const(f"<b>{random.choice(voice_report)}</b>"),
        MessageInput(voice_handler_wait, content_types=[ContentType.VOICE]),
        state=OneSession.audio,
        parse_mode="HTML"
    ),
    Window(
        Const(f"<b>{random.choice(voice_report_res)}</b>\n\n"),
        Format("<i>{audio_text}</i>"),
        Button(Const("Записать голосовое заново"), id="audio_again", on_click=voice_again, when="button_flag"),
        Button(Const("Подтвердить ввод текста"), id="audio_text_done", on_click=done_first_text_wait, when="button_flag"),
        state=OneSession.text_from_audio,
        getter=get_audio_text,
        parse_mode="HTML"
    ),

    # Рекомендации
    Window(
        # Format("<b>Рекомендации:</b>\n\n{ai_message}"),
        Format("{ai_message}"),
        Next(Const("Скорректировать рекомендации"), id="add_audio", when = "button_flag"),
        Button(Const("Сформировать итоговый отчёт"), id="rez_report", on_click = rez_report_wait, when="button_flag"),
        state=OneSession.rec,
        getter=get_ai_message,
        parse_mode="HTML"
    ),
    Window(
        Const("<b>Пришлите мне голосовое сообщение, на основе которого рекомендации будут скорректированны.</b>"),
        MessageInput(voice_handler_wait, content_types=[ContentType.VOICE]),
        state=OneSession.rec_add_audio,
        parse_mode="HTML"
    ),
    Window(
        Const(f"<b>{random.choice(voice_report_res)}</b>\n\n"),
        Format("<i>{audio_text}</i>"),
        Button(Const("Скорректировать рекомендации на основании текста"), id="audio_add_again", on_click=confirm_add_audio_wait, when="button_flag"),
        Button(Const("Отменить корректировку"), id="audio_add_text_done", on_click = cancel_add_audio, when="button_flag"),        
        state=OneSession.rec_add_audio_text,
        getter=get_audio_text,
        parse_mode="HTML"
    ),
    Window(
        Const("<b>Итоговый отчёт:</b>\n"),
        StaticMedia(path=Format("{rez_report}"), type=ContentType.DOCUMENT, when = F["button_flag"]),
        Format("<i>Создаю отчёт.\nПодождите, пожалуйста.</i>", when = ~F["button_flag"]),
        # Button(Const("Отправить в УВЗ"), id="save_rez"),
        state=OneSession.rez_report,
        getter=get_rez_report,
        parse_mode="HTML"
    )
)
