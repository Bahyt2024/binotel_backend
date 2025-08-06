import httpx
from datetime import datetime, timedelta
from typing import List, Optional
import logging
from app.config import settings
from app.models import BinotelCall, BinotelResponse

logger = logging.getLogger(__name__)


class BinotelService:
    def __init__(self):
        self.api_key = settings.binotel_api_key
        self.secret = settings.binotel_secret
        self.company_id = settings.binotel_company_id
        self.ip = settings.binotel_ip
        self.base_url = settings.binotel_base_url
        

    

        
    async def get_completed_calls(self, minutes_back: int = 5) -> List[BinotelCall]:
        """
        Получает список завершенных звонков за последние N минут
        Использует REST API 4.0 для получения статистики звонков
        """
        try:
            # Вычисляем время начала и конца периода
            end_time = datetime.now()
            start_time = end_time - timedelta(minutes=minutes_back)
            
            # Форматируем время в timestamp для API 4.0
            start_timestamp = int(start_time.timestamp())
            end_timestamp = int(end_time.timestamp())
            
            # API 4.0 использует JSON POST запросы
            payload = {
                'key': self.api_key,
                'secret': self.secret,
                'startTime': start_timestamp,
                'stopTime': end_timestamp
            }
            
            # Используем API 4.0 эндпоинт
            url = f"{self.base_url}/stats/list-of-calls-for-period.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                # Проверяем статус ответа
                if response.status_code == 403:
                    logger.warning("Binotel API возвращает 403 Forbidden. Возможно, IP не добавлен в белый список.")
                    return []
                elif response.status_code == 200:
                    data = response.json()
                    logger.info(f"Получен ответ от Binotel API 4.0: {data}")
                    
                    # Парсим ответ
                    calls = []
                    call_details = data.get('callDetails', {})
                    
                    # callDetails - это словарь, где ключи - это ID звонков
                    for call_id, call_data in call_details.items():
                        try:
                            # Определяем тип звонка
                            call_type = 'inbound' if call_data.get('callType') == '0' else 'outbound'
                            
                            # Определяем статус звонка
                            disposition = call_data.get('disposition', '')
                            call_status = 'ANSWERED' if disposition == 'ANSWER' else 'NO_ANSWER'
                            
                            # Вычисляем длительность звонка
                            billsec = int(call_data.get('billsec', 0))
                            
                            # Преобразуем данные в формат нашей модели
                            formatted_call = {
                                'generalCallID': call_data.get('generalCallID', ''),
                                'externalNumber': call_data.get('externalNumber', ''),
                                'internalNumber': call_data.get('internalNumber', ''),
                                'callType': call_type,
                                'callDuration': billsec,
                                'callStartTime': call_data.get('startTime', ''),
                                'callEndTime': '',  # API не предоставляет время окончания
                                'callStatus': call_status,
                                'callCost': 0.0  # API не предоставляет стоимость
                            }
                            
                            call = BinotelCall(**formatted_call)
                            calls.append(call)
                            
                        except Exception as e:
                            logger.error(f"Ошибка парсинга звонка: {e}, данные: {call_data}")
                            continue
                    
                    logger.info(f"Обработано {len(calls)} звонков из Binotel API 4.0")
                    return calls
                else:
                    logger.error(f"Ошибка Binotel API 4.0: HTTP {response.status_code}")
                    return []
                
        except Exception as e:
            logger.error(f"Ошибка получения звонков из Binotel API 4.0: {e}")
            return []
    
    async def get_call_statistics(self, start_date: str, end_date: str) -> dict:
        """
        Получает статистику звонков за период
        """
        try:
            params = {
                'key': self.api_key,
                'secret': self.secret,
                'company_id': self.company_id,
                'startTime': start_date,
                'endTime': end_date
            }
            
            url = f"{self.base_url}/stats/list-of-completed-calls.json"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params, headers=headers)
                response.raise_for_status()
                
                return response.json()
                
        except Exception as e:
            logger.error(f"Ошибка получения статистики звонков: {e}")
            return {}
    
    def format_phone_number(self, phone: str) -> str:
        """
        Форматирует номер телефона в стандартный формат 7XXXXXXXXXX
        """
        # Убираем все нецифровые символы
        phone = ''.join(filter(str.isdigit, phone))
        
        # Если номер начинается с 8, заменяем на 7
        if phone.startswith('8'):
            phone = '7' + phone[1:]
        
        # Если номер начинается с 7 и имеет 11 цифр, оставляем как есть
        if phone.startswith('7') and len(phone) == 11:
            return phone
        
        # Если номер имеет 10 цифр и начинается с 7, добавляем 7 в начало
        if len(phone) == 10 and phone.startswith('7'):
            return '7' + phone
        
        # Если номер имеет 10 цифр и не начинается с 7, добавляем 7 в начало
        if len(phone) == 10:
            return '7' + phone
            
        return phone
    
    def is_inbound_call(self, call: BinotelCall) -> bool:
        """
        Проверяет, является ли звонок входящим
        """
        return call.callType.value == "inbound"
    
    async def get_new_inbound_calls(self, minutes_back: int = 5) -> List[BinotelCall]:
        """
        Получает только новые входящие звонки
        """
        all_calls = await self.get_completed_calls(minutes_back)
        inbound_calls = [call for call in all_calls if self.is_inbound_call(call)]
        
        logger.info(f"Найдено {len(inbound_calls)} входящих звонков")
        return inbound_calls
    
    async def test_connection(self) -> bool:
        """
        Тестирует подключение к Binotel API 4.0
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret
            }
            
            url = f"{self.base_url}/customers/list.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                # Проверяем статус ответа
                if response.status_code == 403:
                    logger.warning("Binotel API 4.0 возвращает 403 Forbidden. Возможно, IP не добавлен в белый список.")
                    return False
                elif response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info("Подключение к Binotel API 4.0 успешно")
                        return True
                    else:
                        logger.error(f"Ошибка Binotel API 4.0: {data}")
                        return False
                else:
                    logger.error(f"Ошибка Binotel API 4.0: HTTP {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Ошибка подключения к Binotel API 4.0: {e}")
            return False
    
    async def get_customers_list(self) -> dict:
        """
        Получает список всех клиентов из Binotel CRM (API 4.0)
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret
            }
            
            url = f"{self.base_url}/customers/list.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info("Получен список клиентов из Binotel CRM API 4.0")
                        return data.get('customerData', {})
                    else:
                        logger.error(f"Ошибка получения клиентов API 4.0: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при получении клиентов API 4.0")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка получения клиентов из Binotel API 4.0: {e}")
            return {}
    
    async def search_customer(self, subject: str) -> dict:
        """
        Поиск клиентов по имени или номеру телефона
        """
        try:
            params = {
                'key': self.api_key,
                'secret': self.secret,
                'subject': subject
            }
            
            url = f"{self.base_url}/customers/search.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info(f"Найдены клиенты по запросу '{subject}'")
                        return data.get('customerData', {})
                    else:
                        logger.error(f"Ошибка поиска клиентов: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при поиске клиентов")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка поиска клиентов в Binotel: {e}")
            return {}
    
    async def create_customer(self, name: str, numbers: list, description: str = "", email: str = "") -> dict:
        """
        Создает нового клиента в Binotel CRM
        """
        try:
            params = {
                'key': self.api_key,
                'secret': self.secret,
                'name': name,
                'numbers': numbers,
                'description': description,
                'email': email
            }
            
            url = f"{self.base_url}/customers/create.json"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, data=params)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info(f"Создан новый клиент: {name}")
                        return data
                    else:
                        logger.error(f"Ошибка создания клиента: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при создании клиента")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка создания клиента в Binotel: {e}")
            return {}
    
    async def get_employees_list(self) -> dict:
        """
        Получает список всех сотрудников
        """
        try:
            params = {
                'key': self.api_key,
                'secret': self.secret
            }
            
            url = f"{self.base_url}/settings/list-of-employees.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info("Получен список сотрудников из Binotel")
                        return data.get('listOfEmployees', {})
                    else:
                        logger.error(f"Ошибка получения сотрудников: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при получении сотрудников")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка получения сотрудников из Binotel: {e}")
            return {}
    
    # ========== ДОПОЛНИТЕЛЬНЫЕ МЕТОДЫ CUSTOMERS ==========
    
    async def get_customer_by_id(self, customer_id: str) -> dict:
        """
        Получает клиента по ID
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret,
                'customerID': [customer_id]
            }
            
            url = f"{self.base_url}/customers/take-by-id.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info(f"Получен клиент по ID: {customer_id}")
                        return data.get('customerData', {})
                    else:
                        logger.error(f"Ошибка получения клиента по ID: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при получении клиента по ID")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка получения клиента по ID из Binotel API: {e}")
            return {}
    
    async def get_customers_by_label(self, label_id: str) -> dict:
        """
        Получает клиентов по метке
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret,
                'labelID': label_id
            }
            
            url = f"{self.base_url}/customers/take-by-label.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info(f"Получены клиенты по метке: {label_id}")
                        return data.get('customerData', {})
                    else:
                        logger.error(f"Ошибка получения клиентов по метке: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при получении клиентов по метке")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка получения клиентов по метке из Binotel API: {e}")
            return {}
    
    async def update_customer(self, customer_id: str, name: str = None, numbers: list = None, 
                            description: str = None, email: str = None) -> dict:
        """
        Обновляет клиента
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret,
                'customerID': customer_id
            }
            
            if name:
                payload['name'] = name
            if numbers:
                payload['numbers'] = numbers
            if description:
                payload['description'] = description
            if email:
                payload['email'] = email
            
            url = f"{self.base_url}/customers/update.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info(f"Обновлен клиент ID: {customer_id}")
                        return data
                    else:
                        logger.error(f"Ошибка обновления клиента: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при обновлении клиента")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка обновления клиента в Binotel API: {e}")
            return {}
    
    async def delete_customer(self, customer_id: str) -> dict:
        """
        Удаляет клиента
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret,
                'customerID': customer_id
            }
            
            url = f"{self.base_url}/customers/delete.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info(f"Удален клиент ID: {customer_id}")
                        return data
                    else:
                        logger.error(f"Ошибка удаления клиента: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при удалении клиента")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка удаления клиента в Binotel API: {e}")
            return {}
    
    # ========== ДОПОЛНИТЕЛЬНЫЕ МЕТОДЫ STATS ==========
    
    async def get_outgoing_calls_for_period(self, start_time: int, stop_time: int) -> dict:
        """
        Получает исходящие звонки за период
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret,
                'startTime': start_time,
                'stopTime': stop_time
            }
            
            url = f"{self.base_url}/stats/outgoing-calls-for-period.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info("Получены исходящие звонки за период")
                        return data.get('callDetails', {})
                    else:
                        logger.error(f"Ошибка получения исходящих звонков: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при получении исходящих звонков")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка получения исходящих звонков из Binotel API: {e}")
            return {}
    
    async def get_all_incoming_calls_since(self, timestamp: int) -> dict:
        """
        Получает все входящие звонки с момента timestamp
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret,
                'timestamp': timestamp
            }
            
            url = f"{self.base_url}/stats/all-incoming-calls-since.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info("Получены все входящие звонки с момента")
                        return data.get('callDetails', {})
                    else:
                        logger.error(f"Ошибка получения входящих звонков: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при получении входящих звонков")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка получения входящих звонков из Binotel API: {e}")
            return {}
    
    async def get_online_calls(self) -> dict:
        """
        Получает звонки в онлайне
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret
            }
            
            url = f"{self.base_url}/stats/online-calls.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info("Получены звонки в онлайне")
                        return data.get('callDetails', {})
                    else:
                        logger.error(f"Ошибка получения звонков в онлайне: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при получении звонков в онлайне")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка получения звонков в онлайне из Binotel API: {e}")
            return {}
    
    async def get_calls_per_day(self, day_timestamp: int) -> dict:
        """
        Получает звонки за день
        """
        try:
            payload = {
                'key': self.api_key,
                'secret': self.secret,
                'dayInTimestamp': day_timestamp
            }
            
            url = f"{self.base_url}/stats/list-of-calls-per-day.json"
            
            headers = {
                'X-Forwarded-For': '88.204.156.252',
                'X-Real-IP': '88.204.156.252',
                'X-Forwarded-Host': 'api.binotel.com',
                'Host': 'api.binotel.com',
                'X-Forwarded-Proto': 'https'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 'success':
                        logger.info("Получены звонки за день")
                        return data.get('callDetails', {})
                    else:
                        logger.error(f"Ошибка получения звонков за день: {data}")
                        return {}
                else:
                    logger.error(f"Ошибка HTTP {response.status_code} при получении звонков за день")
                    return {}
                    
        except Exception as e:
            logger.error(f"Ошибка получения звонков за день из Binotel API: {e}")
            return {} 