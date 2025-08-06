from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class CallType(str, Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class MessageStatus(str, Enum):
    SENT_1 = "sent_1"
    SENT_2 = "sent_2"
    COMPLETED = "completed"


class BinotelCall(BaseModel):
    generalCallID: str
    externalNumber: str
    internalNumber: str
    callType: CallType
    callDuration: int
    callStartTime: str
    callEndTime: str
    callStatus: str
    callCost: Optional[float] = None


class BinotelResponse(BaseModel):
    status: str
    data: dict
    callDetails: List[BinotelCall]


class ClientRecord(BaseModel):
    phone_number: str
    status: MessageStatus
    first_message_date: str
    next_message_date: str
    binotel_call_id: str
    last_update: str


class WhatsAppMessage(BaseModel):
    phone_number: str
    message: Optional[str] = None
    template_name: Optional[str] = None
    template_params: Optional[dict] = None


class WhatsAppResponse(BaseModel):
    success: bool
    message_id: Optional[str] = None
    error: Optional[str] = None


class WorkflowStatus(BaseModel):
    workflow1_last_run: Optional[datetime] = None
    workflow2_last_run: Optional[datetime] = None
    workflow1_enabled: bool = True
    workflow2_enabled: bool = True
    total_calls_processed: int = 0
    total_messages_sent: int = 0 