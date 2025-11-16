import httpx
import json
from typing import Dict, List
from dotenv import load_dotenv
import os
from config.data_for_ai_models import *


async def check_rep(report: str, client_data: Dict) -> Dict:
    """
    Анализирует отчёт и информацию о клиенте через _DeepSeek_ _API_, возвращает результат в формате словаря.

    :param report: Отчёт (результат транскрибации).
    :type report: str

    :param client_data: Данные клиента.
    :type client_data: Dict

    :return: Результат проверки отчета и данных клиента.

        Ключ-значение:
        * `mentioned` - упомянутые пункты.
        * `missing` - неупомянутые пункты.
        * `completeness`- полнота отчёта в процентах.

    :rtype: Dict
    """
    load_dotenv()
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_API_URL = os.getenv("DEEPSEEK_API_URL")

    prompt = (
        f"Проанализируй отчёт и определи, какие из пунктов в нём упомянуты. "
        f"Также оцени в процентах (от 0 до 100), насколько полный отчёт.\n\n"
        f"Отчёт:\n{report}\n\n"
        f"Также по клиенту есть следующие данные:\n{client_data}\n\n"
        f"Здесь:"
        f'  "id_client" - "ID Клиента", '
        f'  "purpose" - "Цель выезда", '
        f'  "business_address" - "Адрес места ведения бизнеса", '
        f'  "client_address" - "Адрес места жительства должника (ИП, представителя юр. лица)", '
        f'  "client_phone_number" - "Актуальный номер телефона должника", '
        f'  "information_loan_agreement" - "Информация по кредитному договору, по которому есть просроченная задолженность", '
        f'  "problematic_criteria" - "Категория проблемной зоны и критерии проблемности", '
        f'  "availability_agreement_r_m" - "Наличие ранее заключенных соглашений реструктуризации/медиации", '
        f'  "availability_deposit" - "Наличие залога", '
        f'  "deposit_things" - "Краткое описание залогового имущества"\n\n'
        f"Список пунктов:\n"
        + "\n".join(f"- {point}" for point in necessary_report_items)
        + "\n\n"
        "Ответь ТОЛЬКО в формате JSON, без пояснений:\n"
        '{"mentioned": ["пункт 1"], "missing": ["пункт 2"], "completeness": 75}'
    )

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    payload = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "system",
                "content": "Ты - профессиональный аналитик текстов. Отвечай строго в JSON.",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.4,
        "response_format": {"type": "json_object"},
    }

    async with httpx.AsyncClient(timeout=300.0) as client:
        try:
            response = await client.post(
                DEEPSEEK_API_URL, headers=headers, json=payload
            )
            response.raise_for_status()

            result = response.json()
            content = result["choices"][0]["message"]["content"]

            parsed = json.loads(content)
            if not all(k in parsed for k in ["mentioned", "missing", "completeness"]):
                return {"error": "Неверный формат ответа"}

            return parsed

        except json.JSONDecodeError:
            raise {"error": "Ошибка декодирования JSON"}
        except httpx.HTTPStatusError as e:
            raise {"error": f"HTTP ошибка: {e.response.status_code}"}
        except Exception as e:
            raise {"error": f"Ошибка: {str(e)}"}


async def get_answer_from_model(messages: List[Dict]) -> Dict:
    """
    Функция для общения с _DeepSeek_ через _API_.

    :param messages: Массив, хранящий историю диалога пользователя и его последний на данный момент запрос.
    :type param: List[Dict]

    :return: Ответ _DeepSeek_.

        Ключ-значение:
            * `role` - роль, прописанная _DeepSeek_ в диалоге.
            * `content` - ответ _DeepSeek_.

    :rtype: Dict

    """

    load_dotenv()
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_API_URL = os.getenv("DEEPSEEK_API_URL")

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    payload = {
        "model": "deepseek-chat",
        "messages": messages,
        "temperature": 0,
    }

    async with httpx.AsyncClient(timeout=300.0) as client:

        response = await client.post(
            DEEPSEEK_API_URL, headers=headers, json=payload
        )
        response.raise_for_status()
        result = response.json()

        return result["choices"][0]["message"]

