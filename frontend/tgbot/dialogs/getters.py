from aiogram_dialog import DialogManager
from aiogram.types import (
    CallbackQuery,
    Message,
    FSInputFile,
    BufferedInputFile,
    Document,
    InputFile,
)
import asyncio

async def get_audio_text(dialog_manager: DialogManager, **kwargs):
    print(dialog_manager.dialog_data.get('audio_text'))
    if len(dialog_manager.dialog_data.get('audio_text')) != dialog_manager.dialog_data.get('audio_text_len'):
        return {
            "audio_text": "<i>Обрабатываю аудисообщение. Подождите, пожалуйста.</i>",
            "button_flag": False,
        }
    else:
        return{
            "audio_text": dialog_manager.dialog_data.get('audio_text')[-1],
            "button_flag": True,
        }

async def get_client_info(dialog_manager: DialogManager, **kwargs):
    result_text = "\n\n".join(
    f"<i>Залог/не залог:</i> {item['zalog/nezalog']}\n"
    f"<i>Тип:</i> {item['type']}\n"
    f"<i>Описание:</i> {item['thing']}\n"
    f"<i>Стоимость:</i> {item['cost']}\n"
    f"<i>Адрес:</i> {item['address']}"
    for item in dialog_manager.dialog_data['client_info']['deposit_things'])
    return {
        "id_client":dialog_manager.dialog_data['client_info']['id_client'],
        "purpose":dialog_manager.dialog_data['client_info']['purpose'],
        "business_address":dialog_manager.dialog_data['client_info']['business_address'],
        "client_address":dialog_manager.dialog_data['client_info']['client_address'],
        "client_phone_number":dialog_manager.dialog_data['client_info']['client_phone_number'],
        "information_loan_agreement":dialog_manager.dialog_data['client_info']['information_loan_agreement'],
        "problematic_criteria":dialog_manager.dialog_data['client_info']['problematic_criteria'],
        "availability_agreement_r_m":dialog_manager.dialog_data['client_info']['availability_agreement_r_m'],
        "availability_deposit":dialog_manager.dialog_data['client_info']['availability_deposit'],
        "deposit_things":result_text,
    }

async def get_ai_message(dialog_manager: DialogManager, **kwargs):
    if dialog_manager.dialog_data.get('flag_rec'):
        return {"ai_message":dialog_manager.dialog_data.get('ai_message'), "button_flag" : True}
    else:
        return {"ai_message":"<i>Думаю, что Вам порекомендовать.\nПодождите, пожалуйста.</i>", "button_flag" : False}

async def get_rez_report(dialog_manager: DialogManager, **kwargs):
    if dialog_manager.dialog_data.get('flag_rez_report'):
        return {"rez_report":dialog_manager.dialog_data["rez_report_excel_path"], "button_flag" : True}
    else:
        return {"rez_report":"", "button_flag" : False}

