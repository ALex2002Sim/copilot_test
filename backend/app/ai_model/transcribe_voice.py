import assemblyai as aai
import httpx
from io import BytesIO
from dotenv import load_dotenv
from ai_model.ai_model_f import get_answer_from_model
import os

async def transcribe(file_url: str) -> str:
    """
    Функция для перевода аудиофайла по ссылке в текст с использованием распознавания речи.

    :param file_url: Cсылка на аудиофайл (генерируется api telegram)
    :type file_url: str

    :return: Распознанный текст из аудиофайла.
    :rtype: str
    """

    async with httpx.AsyncClient() as client:
        response = await client.get(file_url)

    if response.status_code == 200:
        file_data = BytesIO(response.content)
    else:
        return f"Ошибка загрузки файла: {response.status_code}"
    
    load_dotenv()

    aai.settings.api_key = os.getenv("ASSEMBLYAI_API_KEY")
    config = aai.TranscriptionConfig(language_code="ru")
    transcriber = aai.Transcriber(config=config)
    trans = transcriber.transcribe(file_data)

    # message = [
    #     {
    #         "role": "assistant",
    #         "content": (
    #             "Представь, что ты отлично разбираешься в том, что такое персональные данные, коммерческая тайна, банковская тайна."
    #             "Ты должен исключить из текста те данные, которые описаны выше."
    #         )
    #     },
    #     {
    #         "role": "user",
    #         "content": (
    #             f"Мне нужно, чтобы ты очистили от персональных данных, коммерческой тайны, банковской тайны следующий текст:\n{trans.text}"
    #             "Результатом твоей работы пусть будет только очищенный текст, не добавляй ничего лишнего."
    #         )
    #     }
    # ]

    # message_from_model = await get_answer_from_model(message)
    # filtered_text = message_from_model['content']
    # print(filtered_text)

    return trans.text
