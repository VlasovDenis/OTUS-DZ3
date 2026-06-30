import requests
import json

def ask_yandex_gpt(api_key, folder_id, messages, proxies=None, max_tokens=2000, temperature=0.6):
    """
    Отправка запроса к Yandex GPT
    
    Args:
        api_key: API ключ
        folder_id: ID папки в Yandex Cloud
        messages: список сообщений для чата
        proxies: настройки прокси
        max_tokens: максимальное количество токенов в ответе
        temperature: температура (0.1-1.0)
    
    Returns:
        str: ответ ассистента или None в случае ошибки
    """
    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    
    prompt = {
        "modelUri": f"gpt://{folder_id}/yandexgpt-lite",
        "completionOptions": {
            "stream": False,
            "temperature": temperature,
            "maxTokens": str(max_tokens)
        },
        "messages": messages
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Api-Key {api_key}"
    }
    
    try:
        response = requests.post(
            url,
            headers=headers,
            json=prompt,
            proxies=proxies,
            timeout=30,
            verify=False
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'result' in result and 'alternatives' in result['result']:
                return result['result']['alternatives'][0]['message']['text']
            else:
                print(f"⚠️ Неожиданный формат ответа: {json.dumps(result, indent=2, ensure_ascii=False)}")
                return None
        else:
            print(f"❌ Ошибка API: {response.status_code}")
            print(f"   Текст: {response.text}")
            return None
            
    except requests.exceptions.ProxyError as e:
        print(f"❌ Ошибка прокси: {e}")
        return None
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Ошибка соединения: {e}")
        return None
    except Exception as e:
        print(f"❌ Неизвестная ошибка: {e}")
        return None

def extract_entities_from_text(text, api_key, folder_id, proxies=None):
    """
    Извлечение именованных сущностей из текста с помощью Yandex GPT
    
    Args:
        text: текст для анализа
        api_key: API ключ
        folder_id: ID папки
        proxies: настройки прокси
    
    Returns:
        dict: извлеченные сущности или None
    """
    messages = [
        {
            "role": "system",
            "text": """Ты - профессиональный NER (Named Entity Recognition) ассистент. 
            Извлеки из текста следующие сущности:
            - PERSON: имена людей
            - ORG: названия организаций
            - DATE: даты
            - MONEY: суммы денег
            - LAW: названия законов
            - CRIME: составы преступлений
            - PENALTY: наказания
            
            Ответ предоставь в формате JSON."""
        },
        {
            "role": "user",
            "text": f"Извлеки сущности из текста:\n\n{text[:1000]}"  # Ограничиваем длину
        }
    ]
    
    response = ask_yandex_gpt(api_key, folder_id, messages, proxies)
    
    if response:
        try:
            # Пробуем распарсить JSON из ответа
            entities = json.loads(response)
            return entities
        except json.JSONDecodeError:
            # Если ответ не в JSON, пробуем извлечь структуру
            print(" Ответ не в JSON формате, пытаемся извлечь структуру...")
            return {"raw_response": response}
    
    return None