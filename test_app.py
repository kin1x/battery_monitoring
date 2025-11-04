#!/usr/bin/env python3
# Тестовый скрипт для проверки работы Battery Monitoring API
# Этот скрипт проверяет все основные endpoints API и выводит результаты.
import requests
import json
import time
import sys

BASE_URL = "http://localhost:8000/api"

def print_colored(text, color):
    """Печать цветного текста"""
    colors = {
        'green': '\033[92m',
        'red': '\033[91m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'reset': '\033[0m'
    }
    print(f"{colors.get(color, '')}{text}{colors['reset']}")

def print_response(response, operation):
    """Печать ответа сервера"""
    print(f"\n{'='*50}")
    print_colored(f"📡 {operation}", 'blue')
    print(f"{'='*50}")
    print(f"Status: {response.status_code}")
    
    if response.status_code >= 400:
        print_colored(f"Error: {response.status_code}", 'red')
        if response.content:
            try:
                error_data = response.json()
                print_colored(f"Detail: {error_data.get('detail', 'Unknown error')}", 'red')
            except:
                print_colored(f"Response: {response.text}", 'red')
    else:
        print_colored("Success!", 'green')
        if response.content:
            data = response.json()
            if isinstance(data, list):
                print_colored(f"📊 Items count: {len(data)}", 'green')
                if data and len(data) <= 5:
                    for i, item in enumerate(data, 1):
                        print(f"  {i}. {item.get('name', 'Unnamed')} (ID: {item.get('id', 'N/A')})")
            else:
                print(json.dumps(data, indent=2, ensure_ascii=False, default=str))

def wait_for_server(max_retries=10, delay=2):
    """Ожидание запуска сервера"""
    print_colored("Ожидание запуска сервера...", 'yellow')
    
    for attempt in range(max_retries):
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print_colored("Сервер запущен и готов к работе!", 'green')
                return True
        except requests.exceptions.ConnectionError:
            print_colored(f"Попытка {attempt + 1}/{max_retries}...", 'yellow')
            time.sleep(delay)
        except Exception as e:
            print_colored(f"Ошибка при проверке сервера: {e}", 'yellow')
            time.sleep(delay)
    
    print_colored("Не удалось подключиться к серверу", 'red')
    return False

def test_api():
    """Основная функция тестирования API"""
    print_colored("Тестирование Battery Monitoring API", 'blue')
    print_colored("=" * 50, 'blue')
    
    # Проверяем доступность сервера
    if not wait_for_server():
        sys.exit(1)
    
    try:
        # 1. Тест здоровья системы
        response = requests.get("http://localhost:8000/health")
        print_response(response, "Health Check")
        
        # 2. Тест создания устройства
        device_data = {
            "name": "Тестовое устройство API",
            "firmware_version": "v1.0.0",
            "is_active": True
        }
        
        response = requests.post(f"{BASE_URL}/devices/", json=device_data)
        print_response(response, "Создание устройства")
        device_id = response.json().get('id') if response.status_code == 201 else None
        
        # 3. Тест создания АКБ
        battery_data = {
            "name": "Тестовая АКБ API",
            "nominal_voltage": 12.5,
            "residual_capacity": 85.0,
            "service_life": 365
        }
        
        response = requests.post(f"{BASE_URL}/batteries/", json=battery_data)
        print_response(response, "Создание АКБ")
        battery_id = response.json().get('id') if response.status_code == 201 else None
        
        # 4. Тест получения списка устройств
        response = requests.get(f"{BASE_URL}/devices/")
        print_response(response, "Получение списка устройств")
        
        # 5. Тест получения списка АКБ
        response = requests.get(f"{BASE_URL}/batteries/")
        print_response(response, "Получение списка АКБ")
        
        # 6. Тест подключения АКБ к устройству (если оба созданы успешно)
        if device_id and battery_id:
            response = requests.post(f"{BASE_URL}/devices/{device_id}/batteries/{battery_id}")
            print_response(response, "Подключение АКБ к устройству")
        
        # 7. Тест получения АКБ устройства
        if device_id:
            response = requests.get(f"{BASE_URL}/devices/{device_id}/batteries/")
            print_response(response, "Получение АКБ устройства")
        
        # 8. Тест статистики
        response = requests.get(f"{BASE_URL}/stats/")
        print_response(response, "Получение статистики системы")
        
        # 9. Тест получения конкретного устройства
        if device_id:
            response = requests.get(f"{BASE_URL}/devices/{device_id}")
            print_response(response, "Получение устройства по ID")
        
        # 10. Тест получения конкретной АКБ
        if battery_id:
            response = requests.get(f"{BASE_URL}/batteries/{battery_id}")
            print_response(response, "Получение АКБ по ID")
        
        # 11. Тест обновления устройства
        if device_id:
            update_data = {
                "name": "Обновленное устройство API",
                "firmware_version": "v1.1.0",
                "is_active": False
            }
            response = requests.put(f"{BASE_URL}/devices/{device_id}", json=update_data)
            print_response(response, "Обновление устройства")
        
        # 12. Тест обновления АКБ
        if battery_id:
            battery_update = {
                "name": "Обновленная АКБ API",
                "nominal_voltage": 24.0,
                "residual_capacity": 90.0,
                "service_life": 400
            }
            response = requests.put(f"{BASE_URL}/batteries/{battery_id}", json=battery_update)
            print_response(response, "Обновление АКБ")
        
        # 13. Тест отключения АКБ от устройства
        if device_id and battery_id:
            response = requests.delete(f"{BASE_URL}/devices/{device_id}/batteries/{battery_id}")
            print_response(response, "Отключение АКБ от устройства")
        
        # 14. Тест удаления АКБ
        if battery_id:
            response = requests.delete(f"{BASE_URL}/batteries/{battery_id}")
            print_response(response, "Удаление АКБ")
        
        # 15. Тест удаления устройства
        if device_id:
            response = requests.delete(f"{BASE_URL}/devices/{device_id}")
            print_response(response, "Удаление устройства")
        
        print_colored("\nВсе тесты завершены!", 'green')
        print_colored("Проверьте результаты выше.", 'blue')
        
    except requests.exceptions.ConnectionError:
        print_colored("Ошибка: Не удалось подключиться к серверу", 'red')
        print_colored("Убедитесь, что сервер запущен на http://localhost:8000", 'yellow')
    except KeyboardInterrupt:
        print_colored("\nТестирование прервано пользователем", 'yellow')
    except Exception as e:
        print_colored(f"Произошла непредвиденная ошибка: {e}", 'red')
        import traceback
        traceback.print_exc()

def test_web_interface():
    """Тест веб-интерфейса"""
    print_colored("\nТестирование веб-интерфейса...", 'blue')
    
    try:
        response = requests.get("http://localhost:8000/")
        if response.status_code == 200:
            print_colored("Веб-интерфейс доступен", 'green')
            print_colored("Откройте http://localhost:8000 в браузере", 'blue')
        else:
            print_colored(f"Веб-интерфейс недоступен: {response.status_code}", 'red')
    except Exception as e:
        print_colored(f"Ошибка при проверке веб-интерфейса: {e}", 'red')

if __name__ == "__main__":
    test_api()
    test_web_interface()