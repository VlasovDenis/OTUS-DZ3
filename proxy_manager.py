import os
import re
import urllib.request
import requests
from dotenv import load_dotenv

load_dotenv()

def get_proxy_from_wpad():
    """Получение прокси из WPAD"""
    WPAD_URL = os.getenv("WPAD_URL")
    if not WPAD_URL:
        return None
    
    try:
        print(f" Загрузка WPAD из: {WPAD_URL}")
        response = urllib.request.urlopen(WPAD_URL, timeout=10)
        wpad_content = response.read().decode('utf-8')
        
        proxy_match = re.search(r'PROXY\s+([^\s;]+)', wpad_content)
        if proxy_match:
            proxy = proxy_match.group(1).strip().strip('"').strip("'")
            print(f" Найден прокси из WPAD: {proxy}")
            proxy_url = f'http://{proxy}'
            return {
                'http': proxy_url,
                'https': proxy_url
            }
    except Exception as e:
        print(f" Не удалось получить прокси из WPAD: {e}")
    return None

def get_proxy_from_list():
    """Получение прокси из списка в .env"""
    PROXY_LIST = os.getenv("PROXY_LIST")
    if not PROXY_LIST:
        return None
    
    possible_proxies = [p.strip() for p in PROXY_LIST.split(',') if p.strip()]
    print(f" Пробуем прокси из списка: {possible_proxies}")
    
    for proxy in possible_proxies:
        print(f"    Пробуем прокси: {proxy}")
        try:
            proxy_clean = proxy.strip().strip('"').strip("'")
            proxy_url = f'http://{proxy_clean}'
            test_proxies = {
                'http': proxy_url,
                'https': proxy_url
            }
            
            # Тестируем прокси
            test_response = requests.get(
                "https://llm.api.cloud.yandex.net",
                proxies=test_proxies,
                timeout=5,
                verify=False
            )
            if test_response.status_code in [200, 403, 503]:
                print(f"   Работает прокси: {proxy_clean}")
                return test_proxies
        except Exception as e:
            print(f"   Не работает: {str(e)[:50]}")
            continue
    
    return None

def get_proxy():
    """Основная функция получения прокси"""
    # Сначала пробуем WPAD
    proxies = get_proxy_from_wpad()
    
    # Если не получилось - пробуем из списка
    if not proxies:
        proxies = get_proxy_from_list()
    
    # Если ничего не работает - пробуем без прокси
    if not proxies:
        print(" Прокси не найден, пробуем без прокси...")
        return None
    
    return proxies