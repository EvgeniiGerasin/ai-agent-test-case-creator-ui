import requests
from bs4 import BeautifulSoup

"""
Модуль для скрапинга и обработки HTML-содержимого веб-страниц.

Этот модуль предоставляет функции для:
- получения HTML-содержимого страницы по URL
- извлечения содержимого тела страницы
- очистки содержимого от ненужных элементов
- разделения содержимого на части для обработки
"""

def get_page_html(url: str) -> str:
    """
    Получает HTML-содержимое страницы по URL с использованием requests.

    Args:
        url (str): URL страницы для получения.

    Returns:
        str: HTML-содержимое страницы или сообщение об ошибке.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        )
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # выбросит исключение при ошибке HTTP
        return response.text
    except requests.RequestException as e:
        return f"Ошибка при загрузке страницы: {e}"



def extract_body_content(html_content):
    """
    Извлекает содержимое тега body из HTML-кода.

    Args:
        html_content (str): Полный HTML-код страницы.

    Returns:
        str: Содержимое тега body или пустая строка, если тег отсутствует.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    body_content = soup.body
    if body_content:
        return str(body_content)
    return ""


def clean_body_content(body_content):
    """
    Очищает содержимое body от ненужных элементов (скрипты, стили и т.д.).

    Args:
        body_content (str): Содержимое тега body.

    Returns:
        str: Очищенное текстовое содержимое без HTML-тегов и ненужных элементов.
    """
    soup = BeautifulSoup(body_content, "html.parser")

    # Удаляем все теги script и style из содержимого
    for script_or_style in soup(["script", "style"]):
        script_or_style.extract()

    # Получаем текстовое содержимое с разделением строк
    cleaned_content = soup.get_text(separator="\n")
    # Убираем пустые строки и лишние пробелы
    cleaned_content = "\n".join(
        line.strip() for line in cleaned_content.splitlines() if line.strip()
    )

    return cleaned_content


def split_dom_content(dom_content, max_length=6000):
    """
    Разделяет DOM-содержимое на части заданной максимальной длины.

    Args:
        dom_content (str): Содержимое DOM для разделения.
        max_length (int): Максимальная длина каждой части (по умолчанию 6000).

    Returns:
        list: Список строк, каждая из которых имеет длину не более max_length.
    """
    return [
        dom_content[i : i + max_length] for i in range(0, len(dom_content), max_length)
    ]