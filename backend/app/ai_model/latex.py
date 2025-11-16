from pylatex import Document, Section, Itemize, Command
from config.data_for_ai_models import *
from numpy.typing import NDArray
import urllib.parse
import re


def get_latex_template_string(fields: NDArray) -> str:
    """
    Функция для создания шаблона отчёта на языке вёрстки _LaTeX_.

    :param fields: Массив пунктов в отчёте.
    :type fields: NDArray

    :return: Строка, содержащая шаблон файла для дальнейшего заполнения.
    :rtype: str
    """

    geometry_options = {
        "left": "1.5cm",
        "right": "1.5cm",
        "top": "2cm",
        "bottom": "2cm",
    }
    doc = Document(
        documentclass="article",
        document_options=["12pt"],
        geometry_options=geometry_options,
    )

    doc.packages.append(Command("usepackage", "fontenc", options="T2A"))
    doc.packages.append(Command("usepackage", "inputenc", options="utf8"))
    doc.packages.append(Command("usepackage", "babel", "russian"))

    with doc.create(Section("Отчёт о выезде к клиенту от \\today", numbering=False)):
        with doc.create(Itemize()) as itemize:
            for field in fields:
                itemize.add_item(f"{field}:")

    latex_content = doc.dumps()
    return latex_content


def generate_latex_compile_url(
    latex_code: str, download: bool = False, filename: str = None
) -> str:
    """
    Функция для генерации URL для компиляции _LaTeX_ через _latexonline.cc_

    :param latex_code: исходный _LaTeX_-код.
    :type latex_code: str

    :param download: Нужно скачивать файл или нет.
    :type latex_code: bool

    :param filename: Имя файла для скачивания.
    :type filename: str

    :return: Ссылка для компиляции _LaTeX_-кода.
    :rtype: str
    """
    lines = latex_code.splitlines()
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped == "" or stripped.startswith("%"):
            continue
        cleaned_line = re.split(r"%", line, maxsplit=1)[0]
        cleaned_lines.append(cleaned_line.rstrip())
    result = "\n".join(cleaned_lines)
    if "\\begin{document}" not in result:
        result += "\n\\begin{document}\n"
    if "\\end{document}" not in result:
        result += "\n\\end{document}"

    cleaned_code = result
    encoded_code = urllib.parse.quote(cleaned_code)
    base_url = "https://latexonline.cc/compile"
    url = f"{base_url}?text={encoded_code}"

    if download:
        download_name = urllib.parse.quote(filename)
        url += f"&download={download_name}"

    return url
