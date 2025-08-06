import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class BinotelCallSettingsService:
    """
    Сервис для работы с API CALL SETTINGS
    Используется для управления звонками и интеграции АТС Binotel с CRM
    """
    
    def __init__(self):
        self.logger = logger
    
    def create_customer_card_on_call(self, phone_number: str, call_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Создание карточки клиента при входящем звонке
        """
        try:
            # Форматируем номер телефона
            formatted_phone = self._format_phone_number(phone_number)
            
            # Создаем данные клиента
            customer_data = {
                'customerData': {
                    'name': f'Клиент {formatted_phone}',
                    'description': f'Автоматически создан при звонке {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
                    'linkToCrmUrl': f'https://your-crm.com/client/{formatted_phone}',
                    'linkToCrmTitle': 'Открыть в CRM',
                    'assignedToEmployeeEmail': 'marketing@appfood1.kz'  # Привязка к сотруднику
                }
            }
            
            self.logger.info(f"Создана карточка клиента для номера {formatted_phone}")
            return customer_data
            
        except Exception as e:
            self.logger.error(f"Ошибка создания карточки клиента: {e}")
            return {'error': str(e)}
    
    def assign_customer_to_employee(self, phone_number: str, employee_email: str) -> Dict[str, Any]:
        """
        Привязка клиент-сотрудник
        """
        try:
            formatted_phone = self._format_phone_number(phone_number)
            
            customer_data = {
                'customerData': {
                    'name': f'Клиент {formatted_phone}',
                    'assignedToEmployeeEmail': employee_email,
                    'description': f'Привязан к сотруднику {employee_email}',
                    'linkToCrmUrl': f'https://your-crm.com/client/{formatted_phone}',
                    'linkToCrmTitle': 'Открыть в CRM'
                }
            }
            
            self.logger.info(f"Клиент {formatted_phone} привязан к сотруднику {employee_email}")
            return customer_data
            
        except Exception as e:
            self.logger.error(f"Ошибка привязки клиента к сотруднику: {e}")
            return {'error': str(e)}
    
    def override_call_scenario(self, scenario_id: str) -> Dict[str, Any]:
        """
        Переопределение сценария входящего звонка
        """
        try:
            route_data = {
                'routeData': {
                    'type': 'route',
                    'id': scenario_id
                }
            }
            
            self.logger.info(f"Переопределен сценарий звонка на ID: {scenario_id}")
            return route_data
            
        except Exception as e:
            self.logger.error(f"Ошибка переопределения сценария: {e}")
            return {'error': str(e)}
    
    def pass_variables_to_scenario(self, variables: Dict[str, Any]) -> Dict[str, Any]:
        """
        Передача переменных в сценарий звонка
        """
        try:
            variables_data = {
                'variables': variables
            }
            
            self.logger.info(f"Переданы переменные в сценарий: {variables}")
            return variables_data
            
        except Exception as e:
            self.logger.error(f"Ошибка передачи переменных: {e}")
            return {'error': str(e)}
    
    def get_customer_info_on_call(self, phone_number: str, customer_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Получение информации о клиенте при входящем звонке
        """
        try:
            formatted_phone = self._format_phone_number(phone_number)
            
            customer_data = {
                'customerData': {
                    'name': customer_info.get('name', f'Клиент {formatted_phone}'),
                    'description': customer_info.get('description', 'Информация о клиенте'),
                    'assignedToEmployeeEmail': customer_info.get('employee_email', 'marketing@appfood1.kz'),
                    'linkToCrmUrl': customer_info.get('crm_url', f'https://your-crm.com/client/{formatted_phone}'),
                    'linkToCrmTitle': customer_info.get('crm_title', 'Перейти в CRM')
                }
            }
            
            self.logger.info(f"Получена информация о клиенте {formatted_phone}")
            return customer_data
            
        except Exception as e:
            self.logger.error(f"Ошибка получения информации о клиенте: {e}")
            return {'error': str(e)}
    
    def _format_phone_number(self, phone: str) -> str:
        """
        Форматирует номер телефона в стандартный формат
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