import httpx
import json
from typing import Optional, Dict, Any, List
import logging
from datetime import datetime
from app.config import settings
from app.models import WhatsAppMessage, WhatsAppResponse

logger = logging.getLogger(__name__)


class WhatsAppService:
    def __init__(self):
        self.api_key = settings.whatsapp_api_key
        self.webhook_url = settings.whatsapp_webhook_url
        self.phone_number = settings.whatsapp_phone_number
        self.base_url = settings.whatsapp_base_url
        
    async def send_text_message(self, phone_number: str, message: str) -> WhatsAppResponse:
        """
        Отправляет текстовое сообщение через WhatsApp API
        """
        try:
            # Попробуем альтернативный URL
            url = "https://waba-v2.360dialog.io/messages"
            
            # Форматируем номер телефона в международный формат
            formatted_phone = self._format_phone_number(phone_number)
            
            headers = {
                "d360-api-key": self.api_key,
                "Content-Type": "application/json"
            }
            
            payload = {
                "messaging_product": "whatsapp",
                "to": formatted_phone,
                "type": "text",
                "text": {
                    "body": message
                }
            }
            
            async with httpx.AsyncClient() as client:
                logger.info(f"Отправляем запрос на {url}")
                logger.info(f"Headers: {headers}")
                logger.info(f"Payload: {payload}")
                response = await client.post(url, headers=headers, json=payload)
                logger.info(f"Ответ: {response.status_code} - {response.text}")
                response.raise_for_status()
                
                result = response.json()
                logger.info(f"Сообщение отправлено на {phone_number}: {result}")
                
                return WhatsAppResponse(
                    success=True,
                    message_id=result.get('messages', [{}])[0].get('id')
                )
                
        except Exception as e:
            logger.error(f"Ошибка отправки WhatsApp сообщения: {e}")
            return WhatsAppResponse(success=False, error=str(e))
    
    async def get_message_status(self, message_id: str) -> Dict[str, Any]:
        """
        Получает статус доставки сообщения по message_id
        """
        try:
            url = f"https://waba-v2.360dialog.io/messages/{message_id}"
            
            headers = {
                "d360-api-key": self.api_key,
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                logger.info(f"Запрашиваем статус сообщения: {message_id}")
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                
                result = response.json()
                logger.info(f"Статус сообщения {message_id}: {result}")
                
                return {
                    "success": True,
                    "message_id": message_id,
                    "status": result.get("status"),
                    "timestamp": result.get("timestamp"),
                    "recipient_id": result.get("recipient_id"),
                    "conversation": result.get("conversation"),
                    "pricing": result.get("pricing")
                }
                
        except Exception as e:
            logger.error(f"Ошибка получения статуса сообщения {message_id}: {e}")
            return {
                "success": False,
                "message_id": message_id,
                "error": str(e)
            }
    
    async def get_messages_history(self, phone_number: str = None, limit: int = 50) -> Dict[str, Any]:
        """
        Получает историю сообщений для номера телефона
        Примечание: 360dialog API не поддерживает получение истории через GET запрос
        """
        try:
            # 360dialog API не поддерживает получение истории сообщений через GET запрос
            # Вместо этого мы можем получить информацию о последних отправленных сообщениях
            # через webhook события или сохранять message_id в базе данных
            
            return {
                "success": True,
                "message": "360dialog API не поддерживает получение истории сообщений через GET запрос",
                "suggestion": "Используйте webhook события для отслеживания статуса сообщений",
                "messages": [],
                "total": 0,
                "paging": {}
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения истории сообщений: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_webhook_events(self, limit: int = 50) -> Dict[str, Any]:
        """
        Получает события webhook (статусы доставки)
        Примечание: 360dialog API может не поддерживать получение webhook событий через GET запрос
        """
        try:
            # 360dialog API может не поддерживать получение webhook событий через GET запрос
            # Webhook события обычно отправляются на наш сервер автоматически
            
            return {
                "success": True,
                "message": "Webhook события отправляются автоматически на наш сервер",
                "suggestion": "Настройте webhook URL в 360dialog для получения событий",
                "events": [],
                "total": 0,
                "paging": {}
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения webhook событий: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_phone_number_info(self, phone_number: str) -> Dict[str, Any]:
        """
        Получает информацию о номере телефона в WhatsApp
        Примечание: 360dialog API не поддерживает получение информации о номерах через GET запрос
        """
        try:
            # 360dialog API не поддерживает получение информации о номерах через GET запрос
            # Вместо этого мы можем проверить номер через отправку тестового сообщения
            
            formatted_phone = self._format_phone_number(phone_number)
            
            return {
                "success": True,
                "phone_number": phone_number,
                "formatted_phone": formatted_phone,
                "message": "360dialog API не поддерживает получение информации о номерах через GET запрос",
                "suggestion": "Используйте отправку тестового сообщения для проверки номера",
                "phone_info": {
                    "wa_id": formatted_phone,
                    "input": phone_number,
                    "status": "unknown"
                },
                "all_phones": []
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения информации о номере {phone_number}: {e}")
            return {
                "success": False,
                "phone_number": phone_number,
                "error": str(e)
            }
    
    async def send_template_message(self, phone_number: str, template_name: str, template_params: Optional[dict] = None) -> WhatsAppResponse:
        """
        Отправляет шаблонное сообщение через WhatsApp API
        """
        try:
            url = "https://waba-v2.360dialog.io/messages"
            
            formatted_phone = self._format_phone_number(phone_number)
            
            headers = {
                "d360-api-key": self.api_key,
                "Content-Type": "application/json"
            }
            
            # Получаем текст шаблона
            if template_name == "first_message":
                template_text = self.get_first_message_template()
            elif template_name == "second_message":
                template_text = self.get_second_message_template()
            elif template_name == "third_message":
                template_text = self.get_third_message_template()
            else:
                return WhatsAppResponse(success=False, error=f"Неизвестный шаблон: {template_name}")
            
            payload = {
                "messaging_product": "whatsapp",
                "to": formatted_phone,
                "type": "text",
                "text": {
                    "body": template_text
                }
            }
            
            async with httpx.AsyncClient() as client:
                logger.info(f"Отправляем шаблонное сообщение на {url}")
                logger.info(f"Headers: {headers}")
                logger.info(f"Payload: {payload}")
                response = await client.post(url, headers=headers, json=payload)
                logger.info(f"Ответ: {response.status_code} - {response.text}")
                response.raise_for_status()
                
                data = response.json()
                message_id = data.get("messages", [{}])[0].get("id")
                
                return WhatsAppResponse(success=True, message_id=message_id)
                
        except Exception as e:
            logger.error(f"Ошибка отправки шаблонного WhatsApp сообщения: {e}")
            return WhatsAppResponse(success=False, error=str(e))
    
    def _format_phone_number(self, phone: str) -> str:
        """
        Форматирует номер телефона в международный формат для WhatsApp
        """
        # Убираем все нецифровые символы
        phone = ''.join(filter(str.isdigit, phone))
        
        # Если номер начинается с 8, заменяем на 7
        if phone.startswith('8'):
            phone = '7' + phone[1:]
        
        # Если номер начинается с 7 и имеет 11 цифр, добавляем код страны
        if phone.startswith('7') and len(phone) == 11:
            return phone
        
        # Если номер имеет 10 цифр и начинается с 7, добавляем 7 в начало
        if len(phone) == 10 and phone.startswith('7'):
            return '7' + phone
        
        # Если номер имеет 10 цифр и не начинается с 7, добавляем 7 в начало
        if len(phone) == 10:
            return '7' + phone
            
        return phone
    
    def get_first_message_template(self, client_name: str = "клиент") -> str:
        """
        Возвращает текст первого сообщения
        """
        return f"""Здравствуйте! 

Спасибо за ваш звонок в нашу компанию. Мы рады, что вы обратились к нам!

Наша команда готова помочь вам с любыми вопросами. Если у вас есть дополнительные вопросы или вам нужна консультация, не стесняйтесь обращаться к нам.

С уважением,
Команда AppFood1

📞 8 (771) 486-24-64
🌐 www.appfood1.kz"""
    
    def get_second_message_template(self, client_name: str = "клиент") -> str:
        """
        Возвращает текст второго сообщения (через 15 дней)
        """
        return f"""Добрый день!

Напоминаем о нашем предложении. Возможно, у вас появились новые вопросы или потребности?

Мы готовы помочь вам с:
• Консультацией по нашим услугам
• Специальными предложениями
• Любыми вопросами

Обращайтесь к нам в любое время!

С уважением,
Команда AppFood1

📞 8 (771) 486-24-64
🌐 www.appfood1.kz"""
    
    def get_third_message_template(self, client_name: str = "клиент") -> str:
        """
        Возвращает текст третьего сообщения (еще через 15 дней)
        """
        return f"""Здравствуйте!

Это наше последнее напоминание о наших услугах. Возможно, сейчас самое время для сотрудничества?

Мы предлагаем:
• Индивидуальный подход
• Конкурентные цены
• Качественный сервис

Не упустите возможность!

С уважением,
Команда AppFood1

📞 8 (771) 486-24-64
🌐 www.appfood1.kz"""
    
    async def send_first_message(self, phone_number: str) -> WhatsAppResponse:
        """
        Отправляет первое сообщение новому клиенту (использует шаблон)
        """
        return await self.send_template_message(phone_number, "first_message")
    
    async def send_second_message(self, phone_number: str) -> WhatsAppResponse:
        """
        Отправляет второе сообщение (через 15 дней) (использует шаблон)
        """
        return await self.send_template_message(phone_number, "second_message")
    
    async def send_third_message(self, phone_number: str) -> WhatsAppResponse:
        """
        Отправляет третье сообщение (еще через 15 дней) (использует шаблон)
        """
        return await self.send_template_message(phone_number, "third_message")
    
    async def get_messages_history_from_db(self, phone_number: str = None) -> Dict[str, Any]:
        """
        Получает историю сообщений из нашей базы данных (Google Sheets)
        """
        try:
            from app.services.google_sheets_service import GoogleSheetsService
            
            sheets_service = GoogleSheetsService()
            await sheets_service.initialize()
            
            # Получаем всех клиентов из Google Sheets
            clients = await sheets_service.get_all_clients()
            
            # Фильтруем по номеру телефона, если указан
            if phone_number:
                formatted_phone = self._format_phone_number(phone_number)
                clients = [client for client in clients if client.phone_number == formatted_phone]
            
            # Преобразуем в формат истории сообщений
            messages_history = []
            for client in clients:
                if client.binotel_call_id:  # Если есть звонок, значит было отправлено сообщение
                    messages_history.append({
                        "phone_number": client.phone_number,
                        "status": client.status,
                        "first_message_date": client.first_message_date,
                        "next_message_date": client.next_message_date,
                        "binotel_call_id": client.binotel_call_id,
                        "last_update": client.last_update,
                        "message_type": "first_message" if client.status == "sent_1" else "follow_up"
                    })
            
            return {
                "success": True,
                "messages": messages_history,
                "total": len(messages_history),
                "phone_number": phone_number,
                "formatted_phone": self._format_phone_number(phone_number) if phone_number else None
            }
                
        except Exception as e:
            logger.error(f"Ошибка получения истории сообщений из БД: {e}")
            return {
                "success": False,
                "error": str(e)
            } 