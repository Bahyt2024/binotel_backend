import logging
from datetime import datetime
from typing import Dict, Any
from app.models import BinotelCall, CallType

logger = logging.getLogger(__name__)

class BinotelWebhookService:
    """
    Сервис для обработки webhook уведомлений от Binotel API-CALL-COMPLETED
    """
    
    def __init__(self):
        self.logger = logger
    
    async def process_call_completed(self, webhook_data: Dict[str, Any]) -> BinotelCall:
        """
        Обрабатывает webhook уведомление о завершенном звонке
        """
        try:
            # Логируем полученные данные
            self.logger.info(f"Получен webhook о завершенном звонке: {webhook_data}")
            
            # Парсим данные звонка
            call_type = webhook_data.get('callType', 'outbound')
            # Преобразуем в правильный формат для enum
            if call_type == 'incoming':
                call_type = 'inbound'
            elif call_type == 'outgoing':
                call_type = 'outbound'
            
            call_data = {
                'generalCallID': webhook_data.get('generalCallID', ''),
                'externalNumber': webhook_data.get('externalNumber', ''),
                'internalNumber': webhook_data.get('internalNumber', ''),
                'callType': call_type,
                'callDuration': webhook_data.get('callDuration', 0),
                'callStartTime': webhook_data.get('callStartTime', ''),
                'callEndTime': webhook_data.get('callEndTime', ''),
                'callStatus': webhook_data.get('callStatus', ''),
                'callCost': webhook_data.get('callCost', 0.0)
            }
            
            # Создаем объект звонка
            call = BinotelCall(**call_data)
            
            self.logger.info(f"Обработан звонок: {call}")
            return call
            
        except Exception as e:
            self.logger.error(f"Ошибка обработки webhook: {e}")
            raise
    
    async def log_webhook_data(self, webhook_data: Dict[str, Any]) -> None:
        """
        Логирует данные webhook в файл
        """
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_entry = f"[{timestamp}] Webhook data: {webhook_data}\n"
            
            with open('binotel_webhooks.log', 'a', encoding='utf-8') as f:
                f.write(log_entry)
                
        except Exception as e:
            self.logger.error(f"Ошибка логирования webhook: {e}")
    
    def is_incoming_call(self, call_type: str) -> bool:
        """
        Проверяет, является ли звонок входящим
        """
        return call_type.lower() == 'incoming' 