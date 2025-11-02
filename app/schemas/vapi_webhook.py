from pydantic import BaseModel
from typing import Optional, Dict, Any, Union


class StructuredDataSchema(BaseModel):
    """Schema for structured data extracted from call analysis"""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    caller_role: Optional[str] = None  # owner, investor, broker, developer, tenant
    inquiry_type: Optional[str] = None  # buy, lease, sell, invest
    asset_details: Optional[str] = None  # office, retail, industrial, land, etc
    location: Optional[str] = None
    deal_size: Optional[str] = None
    urgency: Optional[str] = None  # immediate, 1-3_months, 3-6_months, research
    call_sentiment: Optional[str] = None  # positive, neutral, negative
    lead_score: Optional[str] = None  # hot, warm, cold


class CallSchema(BaseModel):
    id: str
    orgId: Optional[str] = None
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None
    phoneNumberId: Optional[str] = None


class VapiMessageSchema(BaseModel):
    type: str
    call: CallSchema
    transcript: Optional[str] = None
    summary: Optional[str] = None
    # Vapi can send structuredData as dict or object
    structuredData: Optional[Union[StructuredDataSchema, Dict[str, Any]]] = None


class VapiWebhookPayloadSchema(BaseModel):
    message: VapiMessageSchema


class WebhookResponseSchema(BaseModel):
    status: str
    message: str
    call_id: Optional[str] = None
    timestamp: Optional[str] = None

