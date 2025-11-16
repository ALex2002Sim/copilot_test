from aiogram.types import (
    CallbackQuery,
    Message,
    FSInputFile,
    BufferedInputFile,
    Document,
)
from aiogram_dialog import DialogManager, StartMode, ShowMode
from aiogram_dialog.widgets.input import ManagedTextInput
from aiogram_dialog.widgets.kbd import Button, Select
from magic_filter import F
from tgbot.dialogs.states import *
from aiogram_dialog.widgets.input import TextInput, MessageInput
import httpx
import asyncio
from tgbot.config import *
import io
from datetime import datetime
import random
import pandas as pd
import os
import json
from openpyxl import load_workbook
from openpyxl.styles import Border, Side, Alignment, Font
from openpyxl.utils import get_column_letter

# Обработчик кнопки на новую сессию
async def on_audio(callback_query: CallbackQuery, widget: Button, dialog_manager: DialogManager):
    await dialog_manager.done()
    await dialog_manager.start(OneSession.client_data)

#Получение и преобразование входного файла
async def input_client_data(message: Message, message_input: MessageInput, dialog_manager: DialogManager):
    dialog_manager.dialog_data['audio_text'] = []
    dialog_manager.dialog_data['audio_text_len'] = 0
    file_id = message.document.file_id
    file_info = await message.bot.get_file(file_id)
    file_url = f"https://api.telegram.org/file/bot{message.bot.token}/{file_info.file_path}"
    url = f"{host}/pr/extract_client_input_data"
    data = {"file_url": file_url}
    async with httpx.AsyncClient(timeout=900) as client:
        response = await client.post(url, json=data)
    if response.status_code == 200:
        response = response.json()
        dialog_manager.dialog_data['client_info'] = response['data']
        await dialog_manager.next()
    else:
        await message.answer("Упс, что то пошло не так, либо файл некорретно собран, либо сервер не отвечает.")

#Обработка колбека записать голосовое заново
async def voice_again(callback_query: CallbackQuery, widget: Button, dialog_manager: DialogManager):
    dialog_manager.dialog_data['audio_text_len'] -= 1 
    dialog_manager.dialog_data['audio_text'].pop()
    await dialog_manager.switch_to(OneSession.audio)

#Обработка файла заново
async def excel_again(callback_query: CallbackQuery, widget: Button, dialog_manager: DialogManager):
    await dialog_manager.switch_to(OneSession.client_data)

#Отменить добавления текста в аудио
async def cancel_add_audio(callback_query: CallbackQuery, widget: Button, dialog_manager: DialogManager):
    dialog_manager.dialog_data['audio_text_len'] -= 1 
    dialog_manager.dialog_data['audio_text'].pop()
    await dialog_manager.switch_to(OneSession.rec)

#Подтверждение ввода текста
#Подтвердить добавление текста
async def confirm_add_audio_wait(callback_query: CallbackQuery, widget: Button, dialog_manager: DialogManager):
    dialog_manager.dialog_data['flag_rec'] = False
    await dialog_manager.switch_to(OneSession.rec)
    asyncio.create_task(confirm_add_audio(callback_query, dialog_manager.bg(), dialog_manager.dialog_data))  
#Подтверждение ввода текста для таски
async def confirm_add_audio(callback_query: CallbackQuery, dialog_manager: DialogManager, dialog_data):
    url = f"{host}/ai/dialog_rec/message"
    arr_mes = dialog_data['audio_text']
    data = {
        "message":arr_mes[-1],
        "token":dialog_data['token']
    }
    print(data)
    async with httpx.AsyncClient(timeout=900) as client:
        response = await client.post(url, json=data)

    if response.status_code == 200:
        response = response.json()
        await dialog_manager.update({"ai_message":response['message']['content'], "flag_rec":True})
    else:
        await callback_query.answer(text="Упс, с сервером что-то не так, рекомендации не скорректированны, попробуйте снова",show_alert=True)
        await dialog_manager.update({"flag_rec":True})
 

#Составление рекомендаций
#Функция ожидания
async def done_first_text_wait(callback_query: CallbackQuery, widget: Button, dialog_manager: DialogManager):
    dialog_manager.dialog_data['flag_rec'] = False
    await dialog_manager.switch_to(OneSession.rec)
    asyncio.create_task(done_first_text(callback_query, dialog_manager.bg(), dialog_manager.dialog_data))  
#Подтверждение первого голосового
async def done_first_text(callback_query: CallbackQuery, dialog_manager: DialogManager, dialog_data):
    url = f"{host}/ai/dialog_rec/start"
    data = {
        "data":dialog_data['client_info'],
        "report_text":dialog_data['audio_text'][-1]
    }

    async with httpx.AsyncClient(timeout=900) as client:
        response = await client.post(url, json=data)

    if response.status_code == 200:
        response = response.json()
        await dialog_manager.update({"ai_message": response['message']['content'], "token": response['token'], "flag_rec":True})
    else:
        await callback_query.answer(text=mes_error_server, show_alert=True)
        await dialog_manager.switch_to(OneSession.text_from_audio)


#Хендлер для определения что отправлено голосове
#Функция ожидания
async def voice_handler_wait(message: Message, message_input: MessageInput, dialog_manager: DialogManager):
    dialog_manager.dialog_data['audio_text_len'] += 1
    if dialog_manager.dialog_data['audio_text_len'] == 1:
        await dialog_manager.switch_to(OneSession.text_from_audio)
    else:
        await dialog_manager.switch_to(OneSession.rec_add_audio_text)
    asyncio.create_task(voice_handler(message, dialog_manager.bg(), dialog_manager.dialog_data))  
#Функция запрос
async def voice_handler(message: Message, dialog_manager: DialogManager, dialog_data):
    audio_text = dialog_data['audio_text']
    file_id = message.voice.file_id
    file_info = await message.bot.get_file(file_id)
    file_url = f"https://api.telegram.org/file/bot{message.bot.token}/{file_info.file_path}"
    url = f"{host}/ai/transcribe_voice"

    async with httpx.AsyncClient(timeout=900) as client:
        response = await client.post(url, json={"file_url": file_url})
    
    if response.status_code == 200:
        response = response.json()
        audio_text.append(response['data']['audio_text'])
        await dialog_manager.update({"audio_text": audio_text})
    else:
        #await message.answer(text=mes_error_server)
        await dialog_manager.switch_to(OneSession.audio, show_mode=ShowMode.DELETE_AND_SEND)


#Хендлер для итогового отчёта
#Функция для итогового отчёта
async def rez_report_wait(callback: CallbackQuery, message_input: MessageInput, dialog_manager: DialogManager):
    dialog_manager.dialog_data['flag_rez_report'] = False
    await dialog_manager.switch_to(OneSession.rez_report)
    asyncio.create_task(rez_report(callback, dialog_manager.bg(), dialog_manager.dialog_data, callback.from_user.id))  
#Функция сохранения excel файла в tmp
async def report_excel_save(data, tg_id):
    for filename in os.listdir(path_to_tmp):
        if filename.startswith(str(tg_id)) and os.path.isfile(os.path.join(path_to_tmp, filename)):
            os.remove(os.path.join(path_to_tmp, filename))
    
    path = f'{path_to_tmp}/{tg_id}_{str(datetime.now().strftime("%Y-%m-%d_%H%M%S")).replace(" ", "")}_{random.randrange(0, 9999999)}.xlsx'
    rows = [{"Параметр": key, "Значение": value} for key, value in data.items()]
    df = pd.DataFrame(rows)

    df.to_excel(path, index=False)

    wb = load_workbook(path)
    ws = wb.active

    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    wrap_alignment = Alignment(wrap_text=True, vertical='center', horizontal='left')

    for row in ws.iter_rows():
        for cell in row:
            cell.border = thin_border
            cell.alignment = wrap_alignment

    ws = wb.active
    for col in ws.columns:
        if (col[0].column_letter) == "A":
            ws.column_dimensions[col[0].column_letter].width = 50
        else:
            ws.column_dimensions[col[0].column_letter].width = 70

    wb.save(path)
    return path
#Функция запрос
async def rez_report(callback: CallbackQuery, dialog_manager: DialogManager, dialog_data, tg_id):

    url = f"{host}/ai/final_report_json"

    all_voice_text = ' '.join(f'Аудио {i+1}: {text}\n' for i, text in enumerate(dialog_data['audio_text']))
    ai_recommendations = dialog_data['ai_message']
    client_data = dialog_data['client_info']
    
    async with httpx.AsyncClient(timeout=900) as client:
        response = await client.post(url, json={"all_voice_text":all_voice_text, "ai_recommendations":ai_recommendations, "client_data":client_data})
    
    if response.status_code == 200:
        response = response.json()
        data = json.loads(response['message'])
        excel_path = await report_excel_save(data, tg_id)
        await dialog_manager.update({"rez_report":response['message'], "rez_report_excel_path":excel_path ,"flag_rez_report":True})
    else:
        # await callback.answer(text=mes_error_server)
        await dialog_manager.switch_to(OneSession.rec)