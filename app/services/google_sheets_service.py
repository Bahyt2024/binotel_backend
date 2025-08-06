import gspread
from google.oauth2.service_account import Credentials
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime, timedelta
from app.config import settings
from app.models import ClientRecord, MessageStatus

logger = logging.getLogger(__name__)


class GoogleSheetsService:
    def __init__(self):
        self.credentials_file = settings.google_sheets_credentials_file
        self.spreadsheet_id = settings.google_sheets_spreadsheet_id
        self.sheet_name = settings.google_sheets_sheet_name
        self.client = None
        self.spreadsheet = None
        self.worksheet = None
        
    async def initialize(self):
        """
        Инициализирует подключение к Google Sheets
        """
        try:
            # Проверяем, существует ли файл credentials
            import os
            if not os.path.exists(self.credentials_file):
                logger.warning(f"Файл {self.credentials_file} не найден. Google Sheets будет отключен.")
                self.client = None
                self.spreadsheet = None
                self.worksheet = None
                return
            
            # Настройка области доступа
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            
            # Загружаем учетные данные
            credentials = Credentials.from_service_account_file(
                self.credentials_file, 
                scopes=scope
            )
            
            # Создаем клиент
            self.client = gspread.authorize(credentials)
            
            # Открываем таблицу
            self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)
            
            # Открываем лист
            try:
                self.worksheet = self.spreadsheet.worksheet(self.sheet_name)
            except gspread.WorksheetNotFound:
                # Создаем лист, если он не существует
                self.worksheet = self.spreadsheet.add_worksheet(
                    title=self.sheet_name, 
                    rows=1000, 
                    cols=10
                )
                # Добавляем заголовки
                headers = [
                    'PhoneNumber', 'Status', 'FirstMessageDate', 
                    'NextMessageDate', 'BinotelCallID', 'LastUpdate'
                ]
                self.worksheet.append_row(headers)
            
            logger.info("Google Sheets сервис инициализирован успешно")
            
        except Exception as e:
            logger.error(f"Ошибка инициализации Google Sheets: {e}")
            self.client = None
            self.spreadsheet = None
            self.worksheet = None
    
    async def find_client_by_phone(self, phone_number: str) -> Optional[ClientRecord]:
        """
        Ищет клиента по номеру телефона
        """
        try:
            if not self.worksheet:
                await self.initialize()
            
            # Если Google Sheets не настроен, возвращаем None
            if not self.worksheet:
                logger.warning("Google Sheets не настроен. Клиент не найден.")
                return None
            
            # Ищем номер в колонке PhoneNumber
            try:
                cell = self.worksheet.find(phone_number)
                row = cell.row
                
                # Получаем все данные из строки
                row_data = self.worksheet.row_values(row)
                
                if len(row_data) >= 6:
                    return ClientRecord(
                        phone_number=row_data[0],
                        status=MessageStatus(row_data[1]),
                        first_message_date=row_data[2],
                        next_message_date=row_data[3],
                        binotel_call_id=row_data[4],
                        last_update=row_data[5]
                    )
                    
            except gspread.CellNotFound:
                return None
                
        except Exception as e:
            logger.error(f"Ошибка поиска клиента по номеру {phone_number}: {e}")
            return None
    
    async def add_new_client(self, client: ClientRecord) -> bool:
        """
        Добавляет нового клиента в таблицу
        """
        try:
            if not self.worksheet:
                await self.initialize()
            
            # Если Google Sheets не настроен, логируем и возвращаем True
            if not self.worksheet:
                logger.warning(f"Google Sheets не настроен. Клиент {client.phone_number} не будет сохранен.")
                return True
            
            row_data = [
                client.phone_number,
                client.status.value,
                client.first_message_date,
                client.next_message_date,
                client.binotel_call_id,
                client.last_update
            ]
            
            self.worksheet.append_row(row_data)
            logger.info(f"Добавлен новый клиент: {client.phone_number}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка добавления клиента {client.phone_number}: {e}")
            return False
    
    async def update_client_status(self, phone_number: str, new_status: MessageStatus, 
                                 next_message_date: Optional[str] = None) -> bool:
        """
        Обновляет статус клиента
        """
        try:
            if not self.worksheet:
                await self.initialize()
            
            # Ищем строку с номером телефона
            cell = self.worksheet.find(phone_number)
            row = cell.row
            
            # Обновляем статус
            self.worksheet.update_cell(row, 2, new_status.value)
            
            # Обновляем дату следующего сообщения, если указана
            if next_message_date:
                self.worksheet.update_cell(row, 4, next_message_date)
            
            # Обновляем время последнего обновления
            self.worksheet.update_cell(row, 6, datetime.now().isoformat())
            
            logger.info(f"Обновлен статус клиента {phone_number}: {new_status.value}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка обновления статуса клиента {phone_number}: {e}")
            return False
    
    async def get_clients_for_follow_up(self) -> List[ClientRecord]:
        """
        Получает список клиентов, которым нужно отправить повторное сообщение
        """
        try:
            if not self.worksheet:
                await self.initialize()
            
            # Получаем все данные
            all_records = self.worksheet.get_all_records()
            current_date = datetime.now().date()
            
            clients_for_follow_up = []
            
            for record in all_records:
                try:
                    # Парсим дату следующего сообщения
                    next_message_date = datetime.fromisoformat(record['NextMessageDate']).date()
                    
                    # Проверяем, пора ли отправлять сообщение
                    if next_message_date <= current_date:
                        client = ClientRecord(
                            phone_number=str(record['PhoneNumber']),
                            status=MessageStatus(record['Status']),
                            first_message_date=str(record['FirstMessageDate']),
                            next_message_date=str(record['NextMessageDate']),
                            binotel_call_id=str(record['BinotelCallID']),
                            last_update=str(record['LastUpdate'])
                        )
                        clients_for_follow_up.append(client)
                        
                except Exception as e:
                    logger.error(f"Ошибка парсинга записи клиента: {e}")
                    continue
            
            logger.info(f"Найдено {len(clients_for_follow_up)} клиентов для повторной отправки")
            return clients_for_follow_up
            
        except Exception as e:
            logger.error(f"Ошибка получения клиентов для повторной отправки: {e}")
            return []
    
    async def get_all_clients(self) -> List[ClientRecord]:
        """
        Получает всех клиентов из таблицы
        """
        try:
            if not self.worksheet:
                await self.initialize()
            
            all_records = self.worksheet.get_all_records()
            clients = []
            
            for record in all_records:
                try:
                    client = ClientRecord(
                        phone_number=str(record['PhoneNumber']),
                        status=MessageStatus(record['Status']),
                        first_message_date=str(record['FirstMessageDate']),
                        next_message_date=str(record['NextMessageDate']),
                        binotel_call_id=str(record['BinotelCallID']),
                        last_update=str(record['LastUpdate'])
                    )
                    clients.append(client)
                except Exception as e:
                    logger.error(f"Ошибка парсинга записи клиента: {e}")
                    continue
            
            return clients
            
        except Exception as e:
            logger.error(f"Ошибка получения всех клиентов: {e}")
            return [] 