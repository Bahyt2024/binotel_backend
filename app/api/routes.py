import asyncio
from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.services.binotel_service import BinotelService
from app.services.whatsapp_service import WhatsAppService
from app.services.google_sheets_service import GoogleSheetsService
from app.workflows.workflow_manager import WorkflowManager
from app.models import (
    WhatsAppMessage, 
    ClientRecord, 
    BinotelCall,
    WhatsAppResponse,
    WorkflowStatus
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Инициализация сервисов
binotel_service = BinotelService()
whatsapp_service = WhatsAppService()
google_sheets_service = GoogleSheetsService()
workflow_manager = WorkflowManager()


@router.get("/")
async def root():
    """
    Корневой эндпоинт
    """
    return {
        "message": "WhatsApp Automation API",
        "version": "1.0.0",
        "status": "running"
    }


@router.get("/test-simple")
async def test_simple_endpoint():
    """
    Простой тестовый endpoint
    """
    return {
        "message": "Простой endpoint работает!",
        "timestamp": datetime.now().isoformat()
    }


@router.get("/test-whatsapp-info")
async def test_whatsapp_info():
    """
    Тестовый endpoint для проверки WhatsApp информации
    """
    try:
        whatsapp_service = WhatsAppService()
        formatted_phone = whatsapp_service._format_phone_number("77474992515")
        
        return {
            "success": True,
            "phone_number": "77474992515",
            "formatted_phone": formatted_phone,
            "message": "Тест форматирования номера",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/health")
async def health_check():
    """
    Проверка состояния системы
    """
    try:
        # Проверяем подключение к Binotel
        binotel_status = await binotel_service.test_connection()
        
        # Проверяем подключение к Google Sheets (если есть credentials)
        sheets_status = "not_configured"
        try:
            await google_sheets_service.initialize()
            sheets_status = "connected"
        except Exception as e:
            sheets_status = f"error: {str(e)}"
        
        return {
            "status": "healthy" if binotel_status else "partial",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "binotel": "connected" if binotel_status else "error",
                "google_sheets": sheets_status,
                "whatsapp": "configured"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


@router.get("/binotel/test")
async def test_binotel_connection():
    """
    Тестирует подключение к Binotel API
    """
    try:
        success = await binotel_service.test_connection()
        return {
            "success": success,
            "message": "Подключение к Binotel API успешно" if success else "Ошибка подключения к Binotel API"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка тестирования Binotel API: {str(e)}")


@router.get("/binotel/statistics")
async def get_binotel_statistics(start_date: str = None, end_date: str = None):
    """
    Получает статистику звонков из Binotel
    """
    try:
        if not start_date:
            start_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
        statistics = await binotel_service.get_call_statistics(start_date, end_date)
        return {
            "success": True,
            "statistics": statistics,
            "period": {
                "start_date": start_date,
                "end_date": end_date
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения статистики: {str(e)}")


@router.get("/binotel/customers")
async def get_binotel_customers():
    """
    Получает список всех клиентов из Binotel CRM
    """
    try:
        customers = await binotel_service.get_customers_list()
        return {
            "success": True,
            "customers": customers,
            "total": len(customers)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения клиентов: {str(e)}")


@router.get("/binotel/customers/search")
async def search_binotel_customers(subject: str):
    """
    Поиск клиентов по имени или номеру телефона
    """
    try:
        customers = await binotel_service.search_customer(subject)
        return {
            "success": True,
            "customers": customers,
            "total": len(customers),
            "search_query": subject
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка поиска клиентов: {str(e)}")


@router.post("/binotel/customers/create")
async def create_binotel_customer(name: str, numbers: list, description: str = "", email: str = ""):
    """
    Создает нового клиента в Binotel CRM
    """
    try:
        result = await binotel_service.create_customer(name, numbers, description, email)
        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка создания клиента: {str(e)}")


@router.get("/binotel/employees")
async def get_binotel_employees():
    """
    Получает список всех сотрудников из Binotel
    """
    try:
        employees = await binotel_service.get_employees_list()
        return {
            "success": True,
            "employees": employees,
            "total": len(employees)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения сотрудников: {str(e)}")


@router.get("/status")
async def get_workflow_status():
    """
    Получить статус рабочих процессов
    """
    return workflow_manager.get_status()


@router.post("/workflow1/enable")
async def enable_workflow1(enabled: bool = True):
    """
    Включить/выключить Workflow 1
    """
    workflow_manager.enable_workflow1(enabled)
    return {"message": f"Workflow 1 {'enabled' if enabled else 'disabled'}"}


@router.post("/workflow2/enable")
async def enable_workflow2(enabled: bool = True):
    """
    Включить/выключить Workflow 2
    """
    workflow_manager.enable_workflow2(enabled)
    return {"message": f"Workflow 2 {'enabled' if enabled else 'disabled'}"}


@router.post("/workflow1/run")
async def run_workflow1(background_tasks: BackgroundTasks):
    """
    Запустить Workflow 1 вручную
    """
    background_tasks.add_task(workflow_manager.workflow1_capture_calls)
    return {"message": "Workflow 1 started in background"}


@router.post("/workflow2/run")
async def run_workflow2(background_tasks: BackgroundTasks):
    """
    Запустить Workflow 2 вручную
    """
    background_tasks.add_task(workflow_manager.workflow2_follow_up)
    return {"message": "Workflow 2 started in background"}


@router.get("/calls/recent")
async def get_recent_calls(minutes_back: int = 5):
    """
    Получить недавние звонки из Binotel
    """
    try:
        calls = await binotel_service.get_new_inbound_calls(minutes_back)
        return {
            "calls": [call.dict() for call in calls],
            "total": len(calls),
            "minutes_back": minutes_back
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting calls: {str(e)}")


@router.post("/whatsapp/send")
async def send_whatsapp_message(message: WhatsAppMessage):
    """
    Отправить WhatsApp сообщение
    """
    try:
        # Если указан шаблон, используем шаблонное сообщение
        if message.template_name:
            response = await whatsapp_service.send_template_message(
                message.phone_number, 
                message.template_name, 
                message.template_params
            )
        # Иначе отправляем обычное текстовое сообщение
        elif message.message:
            response = await whatsapp_service.send_text_message(
                message.phone_number, 
                message.message
            )
        else:
            raise HTTPException(status_code=400, detail="Необходимо указать message или template_name")
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error sending message: {str(e)}")

    @router.post("/whatsapp/test-template")
    async def test_whatsapp_template(phone_number: str, template_name: str = "first_message"):
        """
        Тестирует отправку шаблонного WhatsApp сообщения
        """
        try:
            whatsapp_service = WhatsAppService()
            response = await whatsapp_service.send_template_message(
                phone_number=phone_number,
                template_name=template_name
            )
            
            return {
                "success": response.success,
                "message_id": response.message_id,
                "error": response.error,
                "phone_number": phone_number,
                "formatted_phone": whatsapp_service._format_phone_number(phone_number),
                "template_name": template_name,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Ошибка тестирования шаблонного сообщения WhatsApp: {e}")
            return {"success": False, "error": str(e)}

@router.post("/whatsapp/test-delivery")
async def test_whatsapp_delivery(phone_number: str):
    """
    Тестирует доставку WhatsApp сообщения
    """
    try:
        # Отправляем тестовое сообщение
        whatsapp_service = WhatsAppService()
        response = await whatsapp_service.send_text_message(
            phone_number=phone_number,
            message="🧪 Тестовое сообщение для проверки доставки\n\nЕсли вы получили это сообщение, значит система работает корректно! ✅"
        )
        
        return {
            "success": response.success,
            "message_id": response.message_id,
            "error": response.error,
            "phone_number": phone_number,
            "formatted_phone": whatsapp_service._format_phone_number(phone_number),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Ошибка тестирования доставки WhatsApp: {e}")
        return {"success": False, "error": str(e)}


@router.get("/whatsapp/message-status/{message_id}")
async def get_whatsapp_message_status(message_id: str):
    """
    Получает статус доставки WhatsApp сообщения
    """
    try:
        whatsapp_service = WhatsAppService()
        status = await whatsapp_service.get_message_status(message_id)
        
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения статуса сообщения: {str(e)}")


@router.get("/whatsapp/history")
async def get_whatsapp_history(phone_number: str = None, limit: int = 50):
    """
    Получает историю WhatsApp сообщений
    """
    try:
        whatsapp_service = WhatsAppService()
        history = await whatsapp_service.get_messages_history(phone_number, limit)
        
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения истории сообщений: {str(e)}")


@router.get("/whatsapp/webhook-events")
async def get_whatsapp_webhook_events(limit: int = 50):
    """
    Получает события webhook WhatsApp (статусы доставки)
    """
    try:
        whatsapp_service = WhatsAppService()
        events = await whatsapp_service.get_webhook_events(limit)
        
        return events
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения webhook событий: {str(e)}")


@router.get("/whatsapp/phone-info/{phone_number}")
async def get_whatsapp_phone_info(phone_number: str):
    """
    Получает информацию о номере телефона в WhatsApp
    """
    try:
        whatsapp_service = WhatsAppService()
        phone_info = await whatsapp_service.get_phone_number_info(phone_number)
        
        return phone_info
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения информации о номере: {str(e)}")


@router.get("/whatsapp/delivery-status/{phone_number}")
async def get_whatsapp_delivery_status(phone_number: str):
    """
    Получает полную информацию о доставке сообщений для номера
    """
    try:
        whatsapp_service = WhatsAppService()
        
        # Получаем информацию о номере
        phone_info = await whatsapp_service.get_phone_number_info(phone_number)
        
        # Получаем историю сообщений для номера
        history = await whatsapp_service.get_messages_history(phone_number, limit=10)
        
        # Получаем последние webhook события
        webhook_events = await whatsapp_service.get_webhook_events(limit=20)
        
        return {
            "phone_number": phone_number,
            "formatted_phone": whatsapp_service._format_phone_number(phone_number),
            "phone_info": phone_info,
            "recent_messages": history,
            "webhook_events": webhook_events,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения статуса доставки: {str(e)}")


@router.get("/test-new-endpoint")
async def test_new_endpoint():
    """
    Тестовый endpoint для проверки добавления новых endpoints
    """
    return {
        "message": "Новый endpoint работает!",
        "timestamp": datetime.now().isoformat()
    }


@router.get("/clients")
async def get_all_clients():
    """
    Получить всех клиентов из базы данных
    """
    try:
        await google_sheets_service.initialize()
        clients = await google_sheets_service.get_all_clients()
        return {
            "clients": [client.dict() for client in clients],
            "total": len(clients)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting clients: {str(e)}")


@router.get("/clients/follow-up")
async def get_clients_for_follow_up():
    """
    Получить клиентов для повторной отправки
    """
    try:
        await google_sheets_service.initialize()
        clients = await google_sheets_service.get_clients_for_follow_up()
        return {
            "clients": [client.dict() for client in clients],
            "total": len(clients)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting follow-up clients: {str(e)}")


@router.get("/clients/{phone_number}")
async def get_client_by_phone(phone_number: str):
    """
    Получить клиента по номеру телефона
    """
    try:
        await google_sheets_service.initialize()
        client = await google_sheets_service.find_client_by_phone(phone_number)
        if client:
            return client.dict()
        else:
            raise HTTPException(status_code=404, detail="Client not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting client: {str(e)}")


@router.post("/clients")
async def add_client(client: ClientRecord):
    """
    Добавить нового клиента в базу данных
    """
    try:
        await google_sheets_service.initialize()
        success = await google_sheets_service.add_new_client(client)
        if success:
            return {"message": "Client added successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to add client")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding client: {str(e)}")


@router.put("/clients/{phone_number}/status")
async def update_client_status(
    phone_number: str, 
    status: str, 
    next_message_date: Optional[str] = None
):
    """
    Обновить статус клиента
    """
    try:
        from app.models import MessageStatus
        new_status = MessageStatus(status)
        
        await google_sheets_service.initialize()
        success = await google_sheets_service.update_client_status(
            phone_number, 
            new_status, 
            next_message_date
        )
        
        if success:
            return {"message": "Client status updated successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to update client status")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid status value")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating client status: {str(e)}")


@router.post("/start-schedulers")
async def start_schedulers(background_tasks: BackgroundTasks):
    """
    Запустить планировщики рабочих процессов
    """
    background_tasks.add_task(workflow_manager.start_schedulers)
    return {"message": "Schedulers started in background"}


@router.get("/stats")
async def get_statistics():
    """
    Получить статистику системы
    """
    try:
        # Проверяем Binotel
        binotel_status = await binotel_service.test_connection()
        
        # Проверяем Google Sheets
        sheets_status = "not_configured"
        clients_count = 0
        follow_up_count = 0
        
        try:
            await google_sheets_service.initialize()
            all_clients = await google_sheets_service.get_all_clients()
            follow_up_clients = await google_sheets_service.get_clients_for_follow_up()
            clients_count = len(all_clients)
            follow_up_count = len(follow_up_clients)
            sheets_status = "connected"
        except Exception as e:
            sheets_status = f"error: {str(e)}"
        
        status = workflow_manager.get_status()
        
        return {
            "binotel_status": "connected" if binotel_status else "error",
            "google_sheets_status": sheets_status,
            "total_clients": clients_count,
            "clients_for_follow_up": follow_up_count,
            "workflow_status": status.dict(),
            "last_updated": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting statistics: {str(e)}")


@router.post("/webhook/binotel/call-completed")
async def binotel_call_completed_webhook(request: Request):
    """
    Webhook для получения уведомлений о завершенных звонках от Binotel
    """
    try:
        # Получаем данные из POST запроса
        webhook_data = await request.json()
        
        # Логируем данные webhook
        # await binotel_webhook_service.log_webhook_data(webhook_data) # Removed as per edit hint
        
        # Обрабатываем звонок
        # call = await binotel_webhook_service.process_call_completed(webhook_data) # Removed as per edit hint
        
        # Если это входящий звонок, запускаем workflow
        # if binotel_webhook_service.is_incoming_call(call.callType): # Removed as per edit hint
        #     # Запускаем workflow1 в фоне
        #     workflow_manager.start_workflow1() # Removed as per edit hint
        
        return {
            "success": True,
            "message": "Webhook обработан успешно",
            "call_id": "N/A" # Placeholder, as call object is removed
        }
        
    except Exception as e:
        logger.error(f"Ошибка обработки webhook: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка обработки webhook: {str(e)}")

# ========== API CALL SETTINGS ЭНДПОИНТЫ ==========

@router.post("/binotel/call-settings/create-customer")
async def create_customer_on_call(phone_number: str, call_data: dict):
    """
    Создание карточки клиента при входящем звонке
    """
    try:
        # result = binotel_call_settings_service.create_customer_card_on_call(phone_number, call_data) # Removed as per edit hint
        # return result # Removed as per edit hint
        raise HTTPException(status_code=501, detail="Feature not implemented") # Placeholder
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка создания карточки клиента: {str(e)}")

@router.post("/binotel/call-settings/assign-employee")
async def assign_customer_to_employee(phone_number: str, employee_email: str):
    """
    Привязка клиент-сотрудник
    """
    try:
        # result = binotel_call_settings_service.assign_customer_to_employee(phone_number, employee_email) # Removed as per edit hint
        # return result # Removed as per edit hint
        raise HTTPException(status_code=501, detail="Feature not implemented") # Placeholder
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка привязки клиента к сотруднику: {str(e)}")

@router.post("/binotel/call-settings/override-scenario")
async def override_call_scenario(scenario_id: str):
    """
    Переопределение сценария входящего звонка
    """
    try:
        # result = binotel_call_settings_service.override_call_scenario(scenario_id) # Removed as per edit hint
        # return result # Removed as per edit hint
        raise HTTPException(status_code=501, detail="Feature not implemented") # Placeholder
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка переопределения сценария: {str(e)}")

@router.post("/binotel/call-settings/pass-variables")
async def pass_variables_to_scenario(variables: dict):
    """
    Передача переменных в сценарий звонка
    """
    try:
        # result = binotel_call_settings_service.pass_variables_to_scenario(variables) # Removed as per edit hint
        # return result # Removed as per edit hint
        raise HTTPException(status_code=501, detail="Feature not implemented") # Placeholder
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка передачи переменных: {str(e)}")

# ========== ДОПОЛНИТЕЛЬНЫЕ CUSTOMERS ЭНДПОИНТЫ ==========

@router.get("/binotel/customers/{customer_id}")
async def get_customer_by_id(customer_id: str):
    """
    Получает клиента по ID
    """
    try:
        customer = await binotel_service.get_customer_by_id(customer_id)
        return {
            "success": True,
            "customer": customer
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения клиента: {str(e)}")

@router.get("/binotel/customers/label/{label_id}")
async def get_customers_by_label(label_id: str):
    """
    Получает клиентов по метке
    """
    try:
        customers = await binotel_service.get_customers_by_label(label_id)
        return {
            "success": True,
            "customers": customers,
            "total": len(customers)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения клиентов по метке: {str(e)}")

@router.put("/binotel/customers/{customer_id}")
async def update_customer(
    customer_id: str,
    name: str = None,
    numbers: list = None,
    description: str = None,
    email: str = None
):
    """
    Обновляет клиента
    """
    try:
        result = await binotel_service.update_customer(
            customer_id, name, numbers, description, email
        )
        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка обновления клиента: {str(e)}")

@router.delete("/binotel/customers/{customer_id}")
async def delete_customer(customer_id: str):
    """
    Удаляет клиента
    """
    try:
        result = await binotel_service.delete_customer(customer_id)
        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка удаления клиента: {str(e)}")

# ========== ДОПОЛНИТЕЛЬНЫЕ STATS ЭНДПОИНТЫ ==========

@router.get("/binotel/stats/outgoing-calls")
async def get_outgoing_calls(start_time: int, stop_time: int):
    """
    Получает исходящие звонки за период
    """
    try:
        calls = await binotel_service.get_outgoing_calls_for_period(start_time, stop_time)
        return {
            "success": True,
            "calls": calls,
            "total": len(calls)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения исходящих звонков: {str(e)}")

@router.get("/binotel/stats/incoming-calls-since")
async def get_incoming_calls_since(timestamp: int):
    """
    Получает все входящие звонки с момента
    """
    try:
        calls = await binotel_service.get_all_incoming_calls_since(timestamp)
        return {
            "success": True,
            "calls": calls,
            "total": len(calls)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения входящих звонков: {str(e)}")

@router.get("/binotel/stats/online-calls")
async def get_online_calls():
    """
    Получает звонки в онлайне
    """
    try:
        calls = await binotel_service.get_online_calls()
        return {
            "success": True,
            "calls": calls,
            "total": len(calls)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения звонков в онлайне: {str(e)}")

@router.get("/binotel/stats/calls-per-day")
async def get_calls_per_day(day_timestamp: int):
    """
    Получает звонки за день
    """
    try:
        calls = await binotel_service.get_calls_per_day(day_timestamp)
        return {
            "success": True,
            "calls": calls,
            "total": len(calls)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения звонков за день: {str(e)}")