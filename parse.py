from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# Загрузка переменных окружения из .env файла
load_dotenv()

# Инициализация модели языка
llm = ChatOpenAI(model="openai/gpt-oss-120b", base_url="https://integrate.api.nvidia.com/v1")


def parse_content(dom_content: str, user_request: str = None) -> str:
    """
    Парсит содержимое с использованием LLM для извлечения релевантной информации на основе запроса пользователя.
    
    Args:
        dom_content (str): Необработанное HTML-содержимое для парсинга
        user_request (str, optional): Конкретный запрос или уточнение пользователя
        
    Returns:
        str: Проанализированное и отфильтрованное содержимое, релевантное запросу пользователя
    """
    # Базовый промт для извлечения только релевантной информации
    base_prompt = """Извлеки всю релевантную информацию из следующего содержимого страницы.
    При этом исключи всю ненужную информацию типа рекламы, ссылок, навигационных элементов, 
    и других элементов, не относящихся к основному содержанию страницы.
    Оставь только ценную и релевантную информацию.
    
    Содержимое страницы:
    {dom_content}
    """
    
    # Если пользователь предоставил конкретный запрос, добавляем его в промт
    if user_request and user_request.strip():
        full_prompt = base_prompt + f"\n\nКроме того, пользователь уточнил, что ему нужно следующее: {user_request}\nУчитывай это уточнение при извлечении информации."
    else:
        full_prompt = base_prompt
    
    # Создаем шаблон промта
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Ты помощник, который извлекает полезную информацию из веб-страниц."),
        ("human", full_prompt)
    ])
    
    # Создаем цепочку с промтом и LLM
    chain = prompt | llm | StrOutputParser()
    
    # Вызываем цепочку для получения проанализированного содержимого
    result = chain.invoke({"dom_content": dom_content})
    
    return result

def test_case_generator(dom_content: str, user_request: str = None) -> str:
    """
    Генерирует тест-кейсы на основе содержимого DOM и запроса пользователя.
    
    Args:
        dom_content (str): Содержимое DOM для генерации тест-кейсов
        user_request (str, optional): Конкретный запрос или уточнение пользователя
        
    Returns:
        str: Сгенерированные тест-кейсы
    """
    base_prompt = """
        Используй данные для генерации тест-кейсов: {dom_content}
        """
    if user_request and user_request.strip():
        full_prompt = base_prompt + f"\n\nКроме того, пользователь уточнил, что ему нужно следующее: {user_request}\nУчитывай это уточнение при создании тест-кейсов."
    else:
        full_prompt = base_prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Ты специалист по тестированию программного обеспечивания, перед которым стоит задача по созданию текст-кейсов для проверки функционала"),
        ("human", full_prompt)
    ])
    chain = prompt | llm | StrOutputParser()
    result = chain.invoke({"dom_content": dom_content})
    return result
