from sqlalchemy import Column, String, DateTime, JSON, Text, Boolean
from app.services.database import Base
from datetime import datetime
import uuid


class CallLog(Base):
    __tablename__ = "call_logs"
    
    # Primary Key
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    call_id = Column(String, unique=True, nullable=False, index=True)
    
    # Contact Information
    caller_name = Column(String, nullable=True, index=True)
    caller_email = Column(String, nullable=True, index=True)
    caller_phone = Column(String, nullable=True, index=True)
    
    # Qualification Data (Assignment Requirements)
    caller_role = Column(String, nullable=True)  # role
    inquiry_type = Column(String, nullable=True)  # buy/lease/sell
    asset_details = Column(String, nullable=True)  # asset details (property type)
    location = Column(String, nullable=True)  # location
    deal_size = Column(String, nullable=True)  # deal size (budget)
    urgency = Column(String, nullable=True)  # urgency (timeline)
    
    # Call Details
    call_summary = Column(Text, nullable=True)
    transcript = Column(Text, nullable=True)
    key_requirements = Column(JSON, nullable=True)
    call_sentiment = Column(String, nullable=True)
    lead_score = Column(String, nullable=True)
    has_current_broker = Column(Boolean, nullable=True)
    
    # Metadata
    call_duration = Column(String, nullable=True)
    call_status = Column(String, nullable=True)
    call_type = Column(String, nullable=True)
    phone_number_id = Column(String, nullable=True)
    
    # Timestamps
    vapi_created_at = Column(String, nullable=True)
    vapi_updated_at = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Raw Data Storage
    raw_payload = Column(JSON, nullable=True)
    
    def __repr__(self):
        return f"<CallLog(id={self.id}, call_id={self.call_id}, caller_name={self.caller_name})>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "call_id": self.call_id,
            "caller_name": self.caller_name,
            "caller_email": self.caller_email,
            "caller_phone": self.caller_phone,
            "caller_role": self.caller_role,
            "inquiry_type": self.inquiry_type,
            "asset_details": self.asset_details,
            "location": self.location,
            "deal_size": self.deal_size,
            "urgency": self.urgency,
            "call_summary": self.call_summary,
            "transcript": self.transcript,
            "key_requirements": self.key_requirements,
            "call_sentiment": self.call_sentiment,
            "lead_score": self.lead_score,
            "has_current_broker": self.has_current_broker,
            "call_status": self.call_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

