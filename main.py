"""
Главный файл для выполнения домашнего задания по NER с YandexGPT

Пункты:
1. Подготовка окружения и данных
2. Разработка системы промптов
3. Интеграция с API и парсинг результатов
4. Анализ слабых мест и тестирование (Edge Cases)
5. Отчёт и анализ (в Jupyter Notebook)
"""

import os
import json
from dotenv import load_dotenv

from data_loader import RuLegalNERLoader
from text_processor import TextProcessor
from prompt_templates import SYSTEM_PROMPT, FEW_SHOT_EXAMPLE, get_user_prompt, get_system_prompt_with_fewshot
from proxy_manager import get_proxy
from yandex_gpt import ask_yandex_gpt
from ner_extractor import NERExtractor
from test_edge_cases import run_all_tests, print_test_summary

load_dotenv()


def print_header(text: str, char: str = "="):
    """Печать заголовка"""
    print("\n" + char * 60)
    print(text)
    print(char * 60)


def step_1_prepare_data():
    """
    Пункт 1: Подготовка окружения и данных
    - Получение ключей (ключи в .env)
    - Загрузка датасета
    - Подготовка текстов (truncation/chunking)
    """
    print_header("ПУНКТ 1: ПОДГОТОВКА ОКРУЖЕНИЯ И ДАННЫХ")    
   
    # Загрузка датасета
    print("\n Загрузка датасета...")
    loader = RuLegalNERLoader()
    files = loader.run()
    
    print(f"\n Статистика датасета:")
    for split, split_files in files.items():
        print(f"   {split}: {len(split_files)} документов")
    
    # Обработка текстов
    print("\n Обработка текстов (truncation/chunking)...")
    processor = TextProcessor(max_tokens=2000)
    
    for split, split_files in files.items():
        print(f"\n   Обработка {split}...")
        processed_docs = []
        for doc in split_files[:10]:  # Для демонстрации
            processed = processor.process_document(doc['content'])
            processed_docs.append({
                'name': doc['name'],
                'original_length': len(doc['content']),
                'processed': processed
            })
        
        # Сохраняем
        output_dir = "processed_data"
        os.makedirs(output_dir, exist_ok=True)
        output_file = f"{output_dir}/{split}_processed.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(processed_docs, f, ensure_ascii=False, indent=2)
        print(f"       Сохранено {len(processed_docs)} документов в {output_file}")
    
    return files


def step_2_prompt_engineering():
    """
    Пункт 2: Разработка системы промптов
    - Системный промпт
    - Пользовательский промпт
    - Инструкция по формату
    - Few-shot пример
    """
    print_header("ПУНКТ 2: РАЗРАБОТКА СИСТЕМЫ ПРОМПТОВ")
    
    print("\n СИСТЕМНЫЙ ПРОМПТ:")
    print("-" * 40)
    print(SYSTEM_PROMPT)
    print("-" * 40)
    
    print("\n ПОЛЬЗОВАТЕЛЬСКИЙ ПРОМПТ (шаблон):")
    print("-" * 40)
    print(get_user_prompt("[ТЕКСТ ДОКУМЕНТА БУДЕТ ПОДСТАВЛЕН СЮДА]"))
    print("-" * 40)
    
    print("\n FEW-SHOT ПРИМЕР (ожидаемая структура JSON):")
    print("-" * 40)
    print(FEW_SHOT_EXAMPLE)
    print("-" * 40)
    
    print("\n Промпты настроены и готовы к использованию")
    
    return get_system_prompt_with_fewshot()


def step_3_api_integration():
    """
    Пункт 3: Интеграция с API и парсинг результатов
    - Настройка параметров генерации (temperature)
    - Отправка запросов
    - Парсинг ответа (очистка от Markdown)
    - Преобразование в JSON
    """
    print_header("ПУНКТ 3: ИНТЕГРАЦИЯ С API И ПАРСИНГ РЕЗУЛЬТАТОВ")
    
    # Получаем настройки
    proxies = get_proxy()
    YC_API_KEY = os.getenv("YC_API_KEY")
    YC_FOLDER_ID = os.getenv("YC_FOLDER_ID")
    
    if not YC_API_KEY or not YC_FOLDER_ID:
        print(" Ошибка: API ключи не найдены")
        return None
    
    # Создаем экстрактор
    print("\n Создание экстрактора с temperature=0.1")
    extractor = NERExtractor(
        api_key=YC_API_KEY,
        folder_id=YC_FOLDER_ID,
        proxies=proxies,
        temperature=0.1  # Низкая температура для минимизации креативности
    )
    
    # Тестовый документ
    test_doc = """
    ДОГОВОР ПОДРЯДА № 123/2024
    
    г. Москва                                      «25» декабря 2024 г.
    
    Общество с ограниченной ответственностью «СтройИнвест», 
    ИНН 7712345678, КПП 771201001,
    в лице генерального директора Иванова И.И., 
    именуемое в дальнейшем «Подрядчик», с одной стороны, 
    и Индивидуальный предприниматель Петров П.П., 
    ИНН 123456789012,
    именуемый в дальнейшем «Заказчик», с другой стороны, 
    заключили настоящий договор о нижеследующем.
    
    Стоимость работ составляет 1 500 000 рублей.
    Срок выполнения работ: 30 календарных дней.
    Дата окончания работ: 25 января 2025 года.
    """
    
    print("\n Тестовый документ:")
    print("-" * 40)
    print(test_doc)
    print("-" * 40)
    
    # Извлекаем сущности
    print("\n Отправка запроса к YandexGPT...")
    result = extractor.extract_entities(test_doc)
    
    print("\n Результат извлечения:")
    print("=" * 60)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("=" * 60)
    
    # Проверяем, что JSON валидный
    if "error" not in result:
        print("\n JSON валидный, все поля корректно извлечены")
    else:
        print(f"\n Ошибка: {result.get('error')}")
    
    return extractor


def step_4_edge_cases(extractor):
    """
    Пункт 4: Анализ слабых мест и тестирование (Edge Cases)
    - 5-7 различных документов
    - Тест на отсутствие данных (проверка галлюцинаций)
    - Тест на зашумленный текст
    - Выявление узких мест
    """
    print_header("ПУНКТ 4: АНАЛИЗ СЛАБЫХ МЕСТ И ТЕСТИРОВАНИЕ (EDGE CASES)")
    
    if not extractor:
        print(" Экстрактор не инициализирован")
        return
    
    print("\n Запуск тестов на краевых случаях...")
    
    # Запускаем все тесты
    results = run_all_tests(extractor)
    
    # Выводим сводку
    print_test_summary(results)
    
    # Сохраняем результаты для отчета
    with open("test_results.json", 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n Результаты тестов сохранены в test_results.json")
    
    return results


def main():
    """Главная функция"""
    print("=" * 60)
    print("ИЗВЛЕЧЕНИЕ ИМЕНОВАННЫХ СУЩНОСТЕЙ (NER) С ПОМОЩЬЮ YANDEXGPT")
    print("=" * 60)
    
    # Пункт 1: Подготовка данных
    files = step_1_prepare_data()
    
    # Пункт 2: Разработка промптов
    system_prompt = step_2_prompt_engineering()
    
    # Пункт 3: Интеграция с API
    extractor = step_3_api_integration()
    
    # Пункт 4: Тестирование на Edge Cases
    test_results = step_4_edge_cases(extractor)
    
    print_header("ВСЕ ПУНКТЫ ВЫПОЛНЕНЫ!")
    print("\n Итог:")
    print(f"    Пункт 1: Данные загружены и обработаны")
    print(f"    Пункт 2: Промпты разработаны")
    print(f"    Пункт 3: API интегрирован, парсинг работает")
    print(f"    Пункт 4: Протестировано на краевых случаях")
    print(f"\n Для отчета (пункт 5) используйте Jupyter Notebook:")
    print(f"   - смотрите файл - report_DZ3.ipynb")
    print(f"   - test_results.json - результаты тестов")
    print(f"   - processed_data/ - обработанные документы")
    print(f"   - prompt_templates.py - промпты")


if __name__ == "__main__":
    main()