#!/usr/bin/env python3
"""
WhatsApp Automation API - Все скрипты для тестирования API
===========================================================

Этот файл содержит все скрипты для тестирования различных компонентов системы.
Запустите нужную функцию для тестирования конкретного компонента.
"""

import asyncio
import json
import httpx
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, Any, List

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Цвета для вывода
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    PURPLE = '\033[0;35m'
    CYAN = '\033[0;36m'
    WHITE = '\033[1;37m'
    NC = '\033[0m'  # No Color

def print_header(title: str):
    """Выводит заголовок с цветом"""
    print(f"\n{Colors.BLUE}{'='*50}{Colors.NC}")
    print(f"{Colors.BLUE}{title}{Colors.NC}")
    print(f"{Colors.BLUE}{'='*50}{Colors.NC}")

def print_success(message: str):
    """Выводит успешное сообщение"""
    print(f"{Colors.GREEN}✅ {message}{Colors.NC}")

def print_error(message: str):
    """Выводит сообщение об ошибке"""
    print(f"{Colors.RED}❌ {message}{Colors.NC}")

def print_info(message: str):
    """Выводит информационное сообщение"""
    print(f"{Colors.CYAN}ℹ️  {message}{Colors.NC}")

def print_warning(message: str):
    """Выводит предупреждение"""
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.NC}")

# ========================================
# 1. ОСНОВНЫЕ API ТЕСТЫ
# ========================================

async def test_health_api():
    """Тест здоровья системы"""
    print_header("1. Тест здоровья системы")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/health")
            if response.status_code == 200:
                data = response.json()
                print_success("Health API работает")
                print(f"Статус: {data.get('status')}")
                print(f"Сервисы: {json.dumps(data.get('services', {}), indent=2)}")
            else:
                print_error(f"Health API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка Health API: {e}")

async def test_stats_api():
    """Тест статистики системы"""
    print_header("2. Тест статистики системы")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/stats")
            if response.status_code == 200:
                data = response.json()
                print_success("Stats API работает")
                print(f"Всего клиентов: {data.get('total_clients')}")
                print(f"Клиентов для повторной отправки: {data.get('clients_for_follow_up')}")
                print(f"Binotel статус: {data.get('binotel_status')}")
                print(f"Google Sheets статус: {data.get('google_sheets_status')}")
            else:
                print_error(f"Stats API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка Stats API: {e}")

# ========================================
# 2. BINOTEL API ТЕСТЫ
# ========================================

async def test_binotel_connection():
    """Тест подключения к Binotel API"""
    print_header("3. Тест подключения к Binotel API")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/binotel/test")
            if response.status_code == 200:
                data = response.json()
                print_success("Binotel API подключен")
                print(f"Сообщение: {data.get('message')}")
            else:
                print_error(f"Binotel API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка Binotel API: {e}")

async def test_binotel_customers():
    """Тест получения клиентов из Binotel"""
    print_header("4. Тест получения клиентов из Binotel")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/binotel/customers")
            if response.status_code == 200:
                data = response.json()
                print_success("Клиенты Binotel получены")
                customers = data.get('customers', {})
                print(f"Всего клиентов: {data.get('total')}")
                for customer_id, customer in customers.items():
                    print(f"  - {customer.get('name')} (ID: {customer_id})")
            else:
                print_error(f"Binotel customers API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка получения клиентов Binotel: {e}")

async def test_binotel_statistics():
    """Тест статистики Binotel"""
    print_header("5. Тест статистики Binotel")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/binotel/statistics")
            if response.status_code == 200:
                data = response.json()
                print_success("Статистика Binotel получена")
                print(f"Период: {data.get('period', {})}")
                print(f"Статистика: {json.dumps(data.get('statistics', {}), indent=2)}")
            else:
                print_error(f"Binotel statistics API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка получения статистики Binotel: {e}")

# ========================================
# 3. WHATSAPP API ТЕСТЫ
# ========================================

async def test_whatsapp_send():
    """Тест отправки WhatsApp сообщения"""
    print_header("6. Тест отправки WhatsApp сообщения")
    
    test_message = f"Тест API - {datetime.now().strftime('%H:%M:%S')}"
    
    try:
        async with httpx.AsyncClient() as client:
            payload = {
                "phone_number": "87773768757",
                "message": test_message
            }
            response = await client.post(
                "http://localhost:8000/api/v1/whatsapp/send",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            if response.status_code == 200:
                data = response.json()
                print_success("WhatsApp сообщение отправлено")
                print(f"Успех: {data.get('success')}")
                print(f"Message ID: {data.get('message_id')}")
                print(f"Ошибка: {data.get('error')}")
            else:
                print_error(f"WhatsApp API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка отправки WhatsApp: {e}")

async def test_whatsapp_different_formats():
    """Тест WhatsApp с разными форматами номеров"""
    print_header("7. Тест WhatsApp с разными форматами номеров")
    
    test_numbers = ["87773768757", "77773768757", "87773768757"]
    
    for i, number in enumerate(test_numbers, 1):
        print(f"\nТест {i}: Номер {number}")
        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "phone_number": number,
                    "message": f"Тест формата {number} - {datetime.now().strftime('%H:%M:%S')}"
                }
                response = await client.post(
                    "http://localhost:8000/api/v1/whatsapp/send",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )
                if response.status_code == 200:
                    data = response.json()
                    print_success(f"Сообщение отправлено на {number}")
                    print(f"  Message ID: {data.get('message_id')}")
                else:
                    print_error(f"Ошибка для номера {number}: {response.status_code}")
        except Exception as e:
            print_error(f"Ошибка для номера {number}: {e}")

# ========================================
# 4. GOOGLE SHEETS API ТЕСТЫ
# ========================================

async def test_google_sheets_clients():
    """Тест получения клиентов из Google Sheets"""
    print_header("8. Тест получения клиентов из Google Sheets")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/clients")
            if response.status_code == 200:
                data = response.json()
                print_success("Клиенты из Google Sheets получены")
                clients = data.get('clients', [])
                print(f"Всего клиентов: {data.get('total')}")
                for i, client in enumerate(clients[:5], 1):  # Показываем первые 5
                    print(f"  {i}. {client.get('phone_number')} - {client.get('status')}")
                if len(clients) > 5:
                    print(f"  ... и еще {len(clients) - 5} клиентов")
            else:
                print_error(f"Google Sheets API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка получения клиентов из Google Sheets: {e}")

async def test_google_sheets_follow_up():
    """Тест клиентов для повторной отправки"""
    print_header("9. Тест клиентов для повторной отправки")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/clients/follow-up")
            if response.status_code == 200:
                data = response.json()
                print_success("Клиенты для повторной отправки получены")
                clients = data.get('clients', [])
                print(f"Клиентов для повторной отправки: {data.get('total')}")
                for client in clients:
                    print(f"  - {client.get('phone_number')} (следующая отправка: {client.get('next_message_date')})")
            else:
                print_error(f"Follow-up API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка получения клиентов для повторной отправки: {e}")

async def test_add_client():
    """Тест добавления нового клиента"""
    print_header("10. Тест добавления нового клиента")
    
    try:
        async with httpx.AsyncClient() as client:
            payload = {
                "phone_number": "77777777777",
                "status": "sent_1",
                "first_message_date": "2025-08-06",
                "next_message_date": "2025-08-21",
                "binotel_call_id": "test_api_script",
                "last_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            response = await client.post(
                "http://localhost:8000/api/v1/clients",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            if response.status_code == 200:
                data = response.json()
                print_success("Новый клиент добавлен")
                print(f"Результат: {data.get('message', 'Клиент добавлен')}")
            else:
                print_error(f"Add client API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка добавления клиента: {e}")

# ========================================
# 5. WORKFLOW API ТЕСТЫ
# ========================================

async def test_workflow1():
    """Тест запуска Workflow 1"""
    print_header("11. Тест запуска Workflow 1")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post("http://localhost:8000/api/v1/workflow1/run")
            if response.status_code == 200:
                data = response.json()
                print_success("Workflow 1 запущен")
                print(f"Сообщение: {data.get('message')}")
            else:
                print_error(f"Workflow 1 API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка запуска Workflow 1: {e}")

async def test_workflow2():
    """Тест запуска Workflow 2"""
    print_header("12. Тест запуска Workflow 2")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post("http://localhost:8000/api/v1/workflow2/run")
            if response.status_code == 200:
                data = response.json()
                print_success("Workflow 2 запущен")
                print(f"Сообщение: {data.get('message')}")
            else:
                print_error(f"Workflow 2 API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка запуска Workflow 2: {e}")

# ========================================
# 6. ЗВОНКИ API ТЕСТЫ
# ========================================

async def test_recent_calls():
    """Тест получения последних звонков"""
    print_header("13. Тест получения последних звонков")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/v1/calls/recent")
            if response.status_code == 200:
                data = response.json()
                print_success("Последние звонки получены")
                calls = data.get('calls', [])
                print(f"Всего звонков: {data.get('total')}")
                print(f"Период: {data.get('minutes_back')} минут назад")
                for call in calls:
                    print(f"  - {call.get('externalNumber')} -> {call.get('internalNumber')} ({call.get('callStatus')})")
            else:
                print_error(f"Recent calls API вернул статус {response.status_code}")
    except Exception as e:
        print_error(f"Ошибка получения последних звонков: {e}")

# ========================================
# 7. КОМПЛЕКСНЫЕ ТЕСТЫ
# ========================================

async def run_all_tests():
    """Запуск всех тестов"""
    print_header("🚀 ЗАПУСК ВСЕХ ТЕСТОВ API")
    
    tests = [
        test_health_api,
        test_stats_api,
        test_binotel_connection,
        test_binotel_customers,
        test_binotel_statistics,
        test_whatsapp_send,
        test_whatsapp_different_formats,
        test_google_sheets_clients,
        test_google_sheets_follow_up,
        test_add_client,
        test_workflow1,
        test_workflow2,
        test_recent_calls,
    ]
    
    results = {"success": 0, "error": 0}
    
    for test in tests:
        try:
            await test()
            results["success"] += 1
        except Exception as e:
            print_error(f"Критическая ошибка в тесте {test.__name__}: {e}")
            results["error"] += 1
    
    print_header("📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print_success(f"Успешных тестов: {results['success']}")
    if results["error"] > 0:
        print_error(f"Ошибок: {results['error']}")
    else:
        print_success("Все тесты прошли успешно!")

async def test_specific_component(component: str):
    """Тест конкретного компонента"""
    component_tests = {
        "health": [test_health_api, test_stats_api],
        "binotel": [test_binotel_connection, test_binotel_customers, test_binotel_statistics],
        "whatsapp": [test_whatsapp_send, test_whatsapp_different_formats],
        "sheets": [test_google_sheets_clients, test_google_sheets_follow_up, test_add_client],
        "workflow": [test_workflow1, test_workflow2],
        "calls": [test_recent_calls],
    }
    
    if component not in component_tests:
        print_error(f"Неизвестный компонент: {component}")
        print_info("Доступные компоненты: health, binotel, whatsapp, sheets, workflow, calls")
        return
    
    print_header(f"Тестирование компонента: {component.upper()}")
    
    for test in component_tests[component]:
        try:
            await test()
        except Exception as e:
            print_error(f"Ошибка в тесте {test.__name__}: {e}")

# ========================================
# 8. ГЛАВНАЯ ФУНКЦИЯ
# ========================================

async def main():
    """Главная функция"""
    print_header("WhatsApp Automation API - Тестирование")
    
    if len(sys.argv) > 1:
        component = sys.argv[1].lower()
        await test_specific_component(component)
    else:
        print_info("Запуск всех тестов...")
        print_info("Для тестирования конкретного компонента используйте:")
        print_info("  python3 all_api_tests.py health")
        print_info("  python3 all_api_tests.py binotel")
        print_info("  python3 all_api_tests.py whatsapp")
        print_info("  python3 all_api_tests.py sheets")
        print_info("  python3 all_api_tests.py workflow")
        print_info("  python3 all_api_tests.py calls")
        print()
        await run_all_tests()

if __name__ == "__main__":
    asyncio.run(main()) 