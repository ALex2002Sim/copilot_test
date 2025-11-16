import httpx
import pandas as pd
from io import BytesIO
from typing import Dict

# async def get_dict_from_excel(file_url: str) -> Dict:
#     """
#     Функция, принимающая на вход ссылку на excel файл, преобразующая его в словарь.

#     :param file_url: Cсылка на _excel_ файл (генерируется _telegram_ _api_).
#     :type file_url: str

#     :return: Данные из excel файла в формате словаря.
#     :rtype: Dict
#     """
#     async with httpx.AsyncClient() as client:
#         response = await client.get(file_url)

#     df = pd.read_excel(BytesIO(response.content), header=0)
#     data = dict(zip(df['Параметр'], df['Пример']))

#     deposit_things = []
#     deposit_str = data["Краткое описание залогового имущества"]

#     if isinstance(deposit_str, str):
#         for line in deposit_str.split('\n'):
#             line = line.strip()
#             parts = line.split(';')
#             if len(parts) == 4:
#                 cost = int(parts[2].strip().replace(' ', ''))
#                 deposit_things.append({
#                     "type": parts[0].strip(),
#                     "thing": parts[1].strip(),
#                     "cost": cost,
#                     "adress": parts[3].strip()
#                 })

#     departure_info = {
#         "id_client": data["ID Клиента"],
#         "purpose": data["Цель выезда"],
#         "business_address": data["Адрес места ведения бизнеса"],
#         "client_address": data["Адрес места жительства должника (ИП, представителя юр. лица)"],
#         "client_phone_number": data["Актуальный номер телефона должника"],
#         "information_loan_agreement": data["Информация по кредитному договору, по кот. есть просроченная задолженность"],
#         "problematic_criteria": data["Категория проблемной зоны и критерии проблемности"],
#         "availability_agreement_r_m": data["Наличие ранее заключенных соглашений реструктуризации/медиации"],
#         "availability_deposit": data["Наличие залога"],
#         "deposit_things": deposit_things
#     }

#     return departure_info


async def get_dict_from_excel(file_url: str) -> Dict:
    """
    Функция, принимающая на вход ссылку на excel файл, преобразующая его в словарь.

    :param file_url: Cсылка на _excel_ файл (генерируется _telegram_ _api_).
    :type file_url: str

    :return: Данные из excel файла в формате словаря.
    :rtype: Dict
    """

    def split_table(df_):
        description_row_index = df_[df_.iloc[:, 0] == "Описание имущества"].index[0]
        upper_part = df_.iloc[:description_row_index]
        lower_part = df_.iloc[description_row_index + 1 :]
        upper_part = upper_part.iloc[:, :2]
        lower_part.columns = [
            "Тип(залоговое/не залоговое)",
            "Вид имущества",
            "Описание",
            "Цена",
            "Адрес имущества",
        ]
        lower_part = lower_part.drop(index=10)
        lower_part = lower_part.reset_index(drop=True)
        return upper_part, lower_part

    def parse_upper(df_):
        data = dict(zip(df_["Параметр"], df_["Пример"]))

        upper_info = {
            "id_client": data["ID Клиента"],
            "purpose": data["Цель выезда"],
            "business_address": data["Адрес места ведения бизнеса"],
            "client_address": data[
                "Адрес места жительства должника (ИП, представителя юр. лица)"
            ],
            "client_phone_number": data["Актуальный номер телефона должника"],
            "information_loan_agreement": data[
                "Информация по кредитному договору, по кот. есть просроченная задолженность"
            ],
            "problematic_criteria": data[
                "Категория проблемной зоны и критерии проблемности"
            ],
            "availability_agreement_r_m": data[
                "Наличие ранее заключенных соглашений реструктуризации/медиации"
            ],
            "availability_deposit": data["Наличие залога"],
        }
        return upper_info

    def parse_lower(df_):
        deposit_things = df_.apply(
            lambda row: {
                "zalog/nezalog": row["Тип(залоговое/не залоговое)"],
                "type": row["Вид имущества"],
                "thing": row["Описание"],
                "cost": row["Цена"],
                "address": row["Адрес имущества"],
            },
            axis=1,
        ).tolist()
        return {"deposit_things": deposit_things}

    async with httpx.AsyncClient() as client:
        response = await client.get(file_url)

    df = pd.read_excel(BytesIO(response.content))

    upper_info, lower_info = split_table(df)
    upper_info = parse_upper(upper_info)
    lower_info = parse_lower(lower_info)

    return upper_info | lower_info
