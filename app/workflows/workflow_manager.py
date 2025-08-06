import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional
from app.services.binotel_service import BinotelService
from app.services.whatsapp_service import WhatsAppService
from app.services.google_sheets_service import GoogleSheetsService
from app.models import MessageStatus, WorkflowStatus
from app.config import settings

logger = logging.getLogger(__name__)


class WorkflowManager:
    def __init__(self):
        self.binotel_service = BinotelService()
        self.whatsapp_service = WhatsAppService()
        self.sheets_service = GoogleSheetsService()
        self.status = WorkflowStatus()
        
    async def initialize(self):
        """
        Инициализирует все сервисы
        """
        try:
            await self.sheets_service.initialize()
            logger.info("WorkflowManager инициализирован успешно")
        except Exception as e:
            logger.error(f"Ошибка инициализации WorkflowManager: {e}")
            raise
    
    async def workflow1_capture_calls(self):
        """
        Workflow 1: Захват звонков и первая отправка
        Запускается каждые 5 минут
        """
        try:
            logger.info("Запуск Workflow 1: Захват звонков")
            
            # Получаем новые входящие звонки
            calls = await self.binotel_service.get_new_inbound_calls(
                minutes_back=settings.workflow1_interval_minutes
            )
            
            processed_calls = 0
            sent_messages = 0
            
            for call in calls:
                try:
                    # Форматируем номер телефона
                    formatted_phone = self.binotel_service.format_phone_number(call.externalNumber)
                    
                    # Проверяем, не отправляли ли мы уже сообщение этому клиенту
                    existing_client = await self.sheets_service.find_client_by_phone(formatted_phone)
                    
                    if existing_client is None:
                        # Отправляем первое сообщение
                        whatsapp_response = await self.whatsapp_service.send_first_message(formatted_phone)
                        
                        if whatsapp_response.success:
                            # Создаем запись в базе данных
                            new_client = {
                                'phone_number': formatted_phone,
                                'status': MessageStatus.SENT_1,
                                'first_message_date': datetime.now().isoformat(),
                                'next_message_date': (datetime.now() + timedelta(days=15)).isoformat(),
                                'binotel_call_id': call.generalCallID,
                                'last_update': datetime.now().isoformat()
                            }
                            
                            # Добавляем клиента в Google Sheets
                            from app.models import ClientRecord
                            client_record = ClientRecord(**new_client)
                            await self.sheets_service.add_new_client(client_record)
                            
                            sent_messages += 1
                            logger.info(f"Отправлено первое сообщение на {formatted_phone}")
                        else:
                            logger.error(f"Ошибка отправки сообщения на {formatted_phone}: {whatsapp_response.error}")
                    
                    processed_calls += 1
                    
                except Exception as e:
                    logger.error(f"Ошибка обработки звонка {call.generalCallID}: {e}")
                    continue
            
            # Обновляем статистику
            self.status.workflow1_last_run = datetime.now()
            self.status.total_calls_processed += processed_calls
            self.status.total_messages_sent += sent_messages
            
            logger.info(f"Workflow 1 завершен. Обработано звонков: {processed_calls}, отправлено сообщений: {sent_messages}")
            
        except Exception as e:
            logger.error(f"Ошибка выполнения Workflow 1: {e}")
    
    async def workflow2_follow_up(self):
        """
        Workflow 2: Повторные отправки (Follow-up)
        Запускается раз в день в 10:00
        """
        try:
            logger.info("Запуск Workflow 2: Повторные отправки")
            
            # Получаем клиентов, которым нужно отправить повторное сообщение
            clients_for_follow_up = await self.sheets_service.get_clients_for_follow_up()
            
            sent_messages = 0
            
            for client in clients_for_follow_up:
                try:
                    # Определяем, какое сообщение отправлять
                    if client.status == MessageStatus.SENT_1:
                        # Отправляем второе сообщение
                        whatsapp_response = await self.whatsapp_service.send_second_message(client.phone_number)
                        
                        if whatsapp_response.success:
                            # Обновляем статус
                            next_message_date = (datetime.now() + timedelta(days=15)).isoformat()
                            await self.sheets_service.update_client_status(
                                client.phone_number, 
                                MessageStatus.SENT_2, 
                                next_message_date
                            )
                            sent_messages += 1
                            logger.info(f"Отправлено второе сообщение на {client.phone_number}")
                        else:
                            logger.error(f"Ошибка отправки второго сообщения на {client.phone_number}: {whatsapp_response.error}")
                    
                    elif client.status == MessageStatus.SENT_2:
                        # Отправляем третье сообщение
                        whatsapp_response = await self.whatsapp_service.send_third_message(client.phone_number)
                        
                        if whatsapp_response.success:
                            # Обновляем статус на завершенный
                            await self.sheets_service.update_client_status(
                                client.phone_number, 
                                MessageStatus.COMPLETED
                            )
                            sent_messages += 1
                            logger.info(f"Отправлено третье сообщение на {client.phone_number}")
                        else:
                            logger.error(f"Ошибка отправки третьего сообщения на {client.phone_number}: {whatsapp_response.error}")
                    
                except Exception as e:
                    logger.error(f"Ошибка обработки клиента {client.phone_number}: {e}")
                    continue
            
            # Обновляем статистику
            self.status.workflow2_last_run = datetime.now()
            self.status.total_messages_sent += sent_messages
            
            logger.info(f"Workflow 2 завершен. Отправлено повторных сообщений: {sent_messages}")
            
        except Exception as e:
            logger.error(f"Ошибка выполнения Workflow 2: {e}")
    
    def get_status(self) -> WorkflowStatus:
        """
        Возвращает текущий статус рабочих процессов
        """
        return self.status
    
    def enable_workflow1(self, enabled: bool):
        """
        Включает/выключает Workflow 1
        """
        self.status.workflow1_enabled = enabled
        logger.info(f"Workflow 1 {'включен' if enabled else 'выключен'}")
    
    def enable_workflow2(self, enabled: bool):
        """
        Включает/выключает Workflow 2
        """
        self.status.workflow2_enabled = enabled
        logger.info(f"Workflow 2 {'включен' if enabled else 'выключен'}") 