"""
Модуль для извлечения именованных сущностей с помощью YandexGPT
Пункт 3: Интеграция с API и парсинг результатов
"""

import json
import re
import time
from typing import Dict, Any, Optional

from yandex_gpt import ask_yandex_gpt
from prompt_templates import get_system_prompt_with_fewshot, get_user_prompt


class NERExtractor:
    """
    Класс для извлечения именованных сущностей из юридических документов
    
    Пункт 3:
    - Настройка параметров генерации (temperature ~ 0.1 - 0.3)
    - Отправка запросов к YandexGPT
    - Парсинг ответа (очистка от Markdown)
    - Преобразование в JSON
    """
    
    def __init__(self, api_key: str, folder_id: str, proxies=None, temperature: float = 0.1):
        """
        Инициализация экстрактора
        
        Args:
            api_key: API ключ Yandex Cloud
            folder_id: ID папки в Yandex Cloud
            proxies: Настройки прокси
            temperature: Температура генерации (0.1 - 0.3 для минимизации креативности)
        """
        self.api_key = api_key
        self.folder_id = folder_id
        self.proxies = proxies
        self.temperature = temperature
        self.max_tokens = 2000
        
    def _clean_markdown(self, response: str) -> str:
        """
        Очистка ответа от Markdown-разметки
        
        Args:
            response: Ответ от LLM
            
        Returns:
            str: Очищенный текст
        """
        # Убираем блоки ```json ... ``` или ``` ... ```
        cleaned = re.sub(r'```(?:json)?\s*', '', response)
        cleaned = re.sub(r'```\s*$', '', cleaned)
        return cleaned.strip()
    
    def _extract_json(self, text: str) -> str:
        """
        Извлечение JSON объекта из текста
        
        Args:
            text: Текст с JSON
            
        Returns:
            str: Извлеченный JSON
        """
        # Ищем JSON объект
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            return json_match.group(0)
        return text
    
    def _try_fix_json(self, json_str: str) -> Optional[str]:
        """
        Попытка исправить распространенные ошибки в JSON
        
        Args:
            json_str: Строка с JSON
            
        Returns:
            Optional[str]: Исправленный JSON или None
        """
        fixes = [
            # Убираем trailing commas
            (r',\s*\}', '}'),
            (r',\s*\]', ']'),
            # Добавляем кавычки к ключам
            (r'([{,])\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":'),
        ]
        
        fixed = json_str
        for pattern, replacement in fixes:
            fixed = re.sub(pattern, replacement, fixed)
        
        try:
            json.loads(fixed)
            return fixed
        except json.JSONDecodeError:
            return None
    
    def parse_response(self, response: str) -> Dict[str, Any]:
        """
        Парсинг ответа от LLM (Пункт 3)
        
        Args:
            response: Ответ от LLM
            
        Returns:
            Dict: Распарсенные сущности
        """
        if not response:
            return {"error": "Empty response", "entities": None}
        
        # 1. Очищаем от Markdown
        cleaned = self._clean_markdown(response)
        
        # 2. Извлекаем JSON
        json_str = self._extract_json(cleaned)
        
        # 3. Парсим JSON
        try:
            result = json.loads(json_str)
            return result
        except json.JSONDecodeError as e:
            # Пробуем исправить JSON
            fixed_json = self._try_fix_json(json_str)
            if fixed_json:
                try:
                    result = json.loads(fixed_json)
                    print(" JSON восстановлен и распарсен")
                    return result
                except json.JSONDecodeError:
                    pass
            
            return {
                "error": f"Invalid JSON: {str(e)}",
                "raw_response": response[:500],
                "entities": None
            }
    
    def extract_entities(self, document_text: str) -> Dict[str, Any]:
        """
        Извлечение сущностей из текста документа (Пункт 3)
        
        Args:
            document_text: Текст документа
            
        Returns:
            Dict: Извлеченные сущности
        """
        # Формируем промпты
        system_prompt = get_system_prompt_with_fewshot()
        user_prompt = get_user_prompt(document_text)
        
        messages = [
            {"role": "system", "text": system_prompt},
            {"role": "user", "text": user_prompt}
        ]
        
        print(f" Отправка запроса к YandexGPT (temperature={self.temperature})...")
        
        # Отправляем запрос
        response = ask_yandex_gpt(
            api_key=self.api_key,
            folder_id=self.folder_id,
            messages=messages,
            proxies=self.proxies,
            max_tokens=self.max_tokens,
            temperature=self.temperature
        )
        
        # Парсим ответ
        return self.parse_response(response)