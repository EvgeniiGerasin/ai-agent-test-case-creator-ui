import streamlit as st
from scrape import get_page_html, extract_body_content, clean_body_content, split_dom_content
from parse import parse_content, test_case_generator


# === Инициализация session_state ===
# Инициализируем переменные состояния приложения
if "dom_content" not in st.session_state:
    st.session_state.dom_content = None  # Содержимое DOM после сбора данных
if "pars_description" not in st.session_state:
    st.session_state.pars_description = None  # Описание для обработки данных
if "urls" not in st.session_state:
    st.session_state.urls = [""]  # Список URL-адресов для сбора данных (по умолчанию один пустой)
if "input_method" not in st.session_state:
    st.session_state.input_method = "url"  # Метод ввода: 'url' или 'text'
if "direct_text" not in st.session_state:
    st.session_state.direct_text = ""  # Прямой ввод текста
if "pars_description_test_case" not in st.session_state:
    st.session_state.pars_description_test_case = None  # Описание для генерации тест-кейсов
if "generated_test_cases" not in st.session_state:
    st.session_state.generated_test_cases = None  # Сгенерированные тест-кейсы
if "generated_result" not in st.session_state:
    st.session_state.generated_result = None  # Результат обработки данных

# === CSS для прокрутки больших блоков ===
# Настройка CSS для корректного отображения больших блоков текста
st.markdown(
    """
    <style>
        /* Фикс прокрутки больших блоков в Streamlit */
        .main .block-container {
            max-width: 100%;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        /* Главный фикс: заставляем контент растягиваться и прокручиваться */
        section.main > div {
            height: auto !important;
            overflow: visible !important;
        }

        /* Если используется st.markdown или st.text для длинного текста */
        div[data-testid="stMarkdown"] {
            overflow: visible;
            height: auto;
        }

        /* Для expander'ов — разрешаем внутреннюю прокрутку */
        div[data-testid="stExpander"] div[role="region"] {
            overflow: auto;
            max-height: 70vh;
        }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("Генератор проверок. Alpha0.1")

# === Выбор метода ввода ===
# Пользователь может выбрать между вводом URL или прямым вводом текста
st.session_state.input_method = st.radio(
    "Выберите метод ввода:",
    options=["url", "text"],
    format_func=lambda x: "URL источника" if x == "url" else "Прямой ввод текста",
    index=0 if st.session_state.input_method == "url" else 1
)

# === Управление источниками данных (URL или текст) ===
if st.session_state.input_method == "url":
    # Добавляем возможность ввода нескольких URL-адресов для сбора данных
    if st.button("➕ Добавить источник данных", key="add_url_main"):
        st.session_state.urls.append("")  # Добавляем новый пустой URL в список

    # Отображаем поля ввода для каждого URL в списке
    for i in range(len(st.session_state.urls)):
        col1, col2 = st.columns([15, 1])
        with col1:
            st.session_state.urls[i] = st.text_input(
                f"Источник данных url {i+1}",
                value=st.session_state.urls[i],
                key=f"url_input_{i}",
                label_visibility="collapsed"
            )
        # Возможность удаления URL (пока что только добавление реализовано)
else:
    # Показываем текстовую область для прямого ввода
    st.session_state.direct_text = st.text_area(
        "Введите текст для обработки",
        value=st.session_state.direct_text,
        height=300,
        key="direct_text_input"
    )

# === Запуск сбора данных или обработки текста ===
# При нажатии кнопки "Запуск" либо собираем содержимое с URL, либо используем прямой ввод текста
if st.button("Запуск"):
    if st.session_state.input_method == "url":
        all_content = []  # Список для хранения содержимого со всех источников
        source_number = 1  # Номер текущего источника для заголовка
        for url in st.session_state.urls:
            if url.strip():  # Проверяем, что URL не пустой
                try:
                    # Получаем HTML-содержимое страницы
                    r = get_page_html(url=url)
                    # Извлекаем содержимое тега body
                    r = extract_body_content(r)
                    # Очищаем содержимое от ненужных элементов
                    r = clean_body_content(r)
                    # Добавляем заголовок с номером источника
                    source_header = f"\n\n=== Источник {source_number} ===\n"
                    all_content.append(source_header + r)
                    source_number += 1
                except Exception as e:
                    # Отображаем ошибку, если возникла проблема при обработке URL
                    st.error(f"Ошибка при обработке {url}: {str(e)}")
        # Сохраняем объединенное содержимое всех источников в состояние приложения
        st.session_state.dom_content = "\n".join(all_content)
    else:
        # Если выбран прямой ввод текста, используем его как содержимое
        if st.session_state.direct_text.strip():
            # Применяем ту же логику очистки, что и для HTML-содержимого
            # В этом случае просто используем введенный текст как есть
            st.session_state.dom_content = st.session_state.direct_text
        else:
            st.warning("Пожалуйста, введите текст для обработки.")

# === Отображение собранных данных ===
# Если содержимое DOM доступно, отображаем его и предоставляем функции обработки
if st.session_state.dom_content:
    # Отображаем собранные данные в раскрывающемся блоке
    with st.expander("Посмотреть данные из источников"):
        st.markdown(st.session_state.dom_content)

    # Поле для ввода уточнений, которые помогут AI лучше обработать информацию
    input_description = st.text_area(
        "Введи уточнения, которые помогут AI лучше обработать информацию",
        value=st.session_state.pars_description or "",
        key="description_input"
    )
    # Сохраняем уточнения в состояние приложения
    st.session_state.pars_description = input_description

    # Кнопка для запуска обработки данных
    if st.button("Обработать данные"):
        # Создаем placeholder для отображения прогресса
        generation_placeholder = st.empty()
        with generation_placeholder:
            st.write("Обработка...")

        try:
            # Вызываем функцию обработки содержимого с учетом уточнений пользователя
            generated_result = parse_content(
                dom_content=st.session_state.dom_content,
                user_request=st.session_state.pars_description
            )
            # Сохраняем результат обработки в состояние приложения
            st.session_state.generated_result = generated_result
        except Exception as e:
            # Отображаем ошибку, если возникла проблема при обработке
            st.error(f"Ошибка при обработке: {str(e)}")
        finally:
            # Очищаем placeholder после завершения обработки
            generation_placeholder.empty()

    # === Отображение результата обработки ===
    # Если результат обработки доступен, отображаем его и предоставляем функции генерации тест-кейсов
    if st.session_state.generated_result:
        # Отображаем обработанные данные в раскрывающемся блоке
        with st.expander("Посмотреть обработанные данные"):
            st.markdown(st.session_state.generated_result)

        # Поле для ввода уточнений, которые помогут AI создать тест-кейсы
        input_description_test_case = st.text_area(
            "Введи уточнения, которые помогут AI создать проверки",
            value=st.session_state.pars_description_test_case or "",
            key="description_input_test_case"
        )
        # Сохраняем уточнения для генерации тест-кейсов в состояние приложения
        st.session_state.pars_description_test_case = input_description_test_case

        # Кнопка для запуска генерации тест-кейсов
        if st.button("Сгенерировать проверки"):
            # Создаем placeholder для отображения прогресса генерации
            generation_placeholder = st.empty()
            with generation_placeholder:
                st.write("Генерация проверок...")

            try:
                # Вызываем функцию генерации тест-кейсов на основе обработанного содержимого
                generated_test_cases = test_case_generator(
                    dom_content=st.session_state.generated_result,
                    user_request=st.session_state.pars_description_test_case
                )
                # Сохраняем сгенерированные тест-кейсы в состояние приложения
                st.session_state.generated_test_cases = generated_test_cases
            except Exception as e:
                # Отображаем ошибку, если возникла проблема при генерации тест-кейсов
                st.error(f"Ошибка при генерации проверок: {str(e)}")
            finally:
                # Очищаем placeholder после завершения генерации
                generation_placeholder.empty()

        # === Отображение сгенерированных проверок ===
        # Если тест-кейсы сгенерированы, отображаем их
        if st.session_state.generated_test_cases:
            st.markdown(st.session_state.generated_test_cases)
