from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.services.database import get_db
from app.models.call_log import CallLog
from app.schemas.vapi_webhook import VapiWebhookPayloadSchema, WebhookResponseSchema
from app.services.logger import logger, log_call_details
from datetime import datetime
import json

router = APIRouter(
    prefix="/webhook",
    tags=["webhook"]
)


@router.post("/vapi", response_model=WebhookResponseSchema)
async def receive_vapi_webhook(
    payload: VapiWebhookPayloadSchema,
    db: Session = Depends(get_db)
):
    """
    Receive webhook from Vapi AI Agent
    This endpoint is called after every inbound call ends
    """
    try:
        message = payload.message
        
        # DEBUG: Log ALL webhook types for troubleshooting
        logger.info(f"=== WEBHOOK RECEIVED ===")
        logger.info(f"Type: {message.type}")
        logger.info(f"Call ID: {message.call.id}")
        logger.info(f"Call Status: {message.call.status}")
        
        # DEBUG: For end-of-call related messages, log everything
        if message.type in ["end-of-call-report", "status-update", "hang"]:
            logger.info(f"*** POTENTIAL END-OF-CALL MESSAGE: {message.type} ***")
            logger.info(f"Has transcript: {bool(message.transcript)}")
            logger.info(f"Has summary: {bool(message.summary)}")
            logger.info(f"Has structuredData: {bool(message.structuredData)}")
            # Log the raw payload to see structure
            import json
            logger.info(f"Raw payload: {json.dumps(payload.dict(), indent=2, default=str)[:500]}...")
        
        # Check if it's an end-of-call report
        if message.type != "end-of-call-report":
            logger.warning(f"Ignoring non-end-of-call message: {message.type}")
            return WebhookResponseSchema(
                status="ignored",
                message=f"Not an end-of-call report: {message.type}"
            )
        
        # Extract call data
        call_data = message.call
        transcript = message.transcript or ""
        summary = message.summary or ""
        
        logger.info(f"Processing call: {call_data.id}")
        
        # Parse summary to extract structured information
        # Vapi provides data in summary text - can be paragraph or markdown list format
        import re
        
        def extract_field(text, field_name):
            """Extract field value from summary text"""
            patterns = [
                rf"[-*]\s*{field_name}:\s*(.+?)(?:\n|$)",  # - Name: value
                rf"{field_name}:\s*(.+?)(?:\n|$)",          # Name: value
            ]
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
            return None
        
        def extract_from_paragraph(text):
            """Extract data from paragraph-style summary"""
            data = {}
            
            # Extract name (first word/phrase before phone number in parentheses)
            name_match = re.search(r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*\(', text)
            if name_match:
                data['name'] = name_match.group(1).strip()
            
            # Extract phone (in parentheses or standalone)
            phone_match = re.search(r'\(?(\d{10}|\d{3}[-.\s]?\d{3}[-.\s]?\d{4})\)?', text)
            if phone_match:
                data['phone'] = phone_match.group(1).strip()
            
            # Extract email
            email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', text)
            if email_match:
                data['email'] = email_match.group(1).strip()
            
            # Extract inquiry type
            if re.search(r'\b(buy|buying|purchase)\b', text, re.IGNORECASE):
                data['inquiry_type'] = 'buy'
            elif re.search(r'\b(lease|leasing|rent)\b', text, re.IGNORECASE):
                data['inquiry_type'] = 'lease'
            elif re.search(r'\b(sell|selling)\b', text, re.IGNORECASE):
                data['inquiry_type'] = 'sell'
            elif re.search(r'\b(invest|investment)\b', text, re.IGNORECASE):
                data['inquiry_type'] = 'invest'
            
            # Extract property type
            property_patterns = [
                r'(\d+[-\s]bedroom|studio|penthouse)',
                r'(residential|commercial|office|retail|industrial|warehouse)',
                r'(apartment|condo|house|villa|townhouse)',
                r'(\d+\s*BHK)'
            ]
            for pattern in property_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    data['asset_details'] = match.group(1).strip()
                    break
            
            # Extract location (common pattern: "in [Location]")
            location_match = re.search(r'\bin\s+([A-Z][a-zA-Z\s,]+?)(?:\s+for|\s+with|\.|$)', text)
            if location_match:
                location = location_match.group(1).strip()
                # Clean up common trailing words
                location = re.sub(r'\s+(for|with|to)$', '', location)
                data['location'] = location
            
            # Extract budget
            budget_patterns = [
                r'[Bb]udget\s+is\s+([\$€£]?[\d,\.]+\s*(?:million|crore|lakh|k)?)',
                r'([\$€£]\d+(?:,\d{3})*(?:\.\d+)?(?:\s*(?:million|crore|lakh))?)',
            ]
            for pattern in budget_patterns:
                match = re.search(pattern, text)
                if match:
                    data['deal_size'] = match.group(1).strip()
                    break
            
            # Extract timeline/urgency
            timeline_patterns = [
                r'within\s+(?:the\s+)?(next\s+)?(\d+\s+(?:days?|weeks?|months?|years?))',
                r'in\s+(\d+\s+(?:days?|weeks?|months?|years?))',
                r'(immediately|urgent|as soon as possible|ASAP)',
            ]
            for pattern in timeline_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    data['urgency'] = match.group(1).strip()
                    break
            
            return data
        
        # Try markdown-style extraction first
        caller_name = extract_field(summary, "Name")
        caller_email = extract_field(summary, "Email")
        caller_phone = extract_field(summary, "Phone")
        inquiry_type = extract_field(summary, "Purpose")
        asset_details = extract_field(summary, "Property Type")
        location = extract_field(summary, "Location")
        deal_size = extract_field(summary, "Budget")
        urgency = extract_field(summary, "Timeline")
        call_sentiment = extract_field(summary, "Sentiment")
        lead_score = extract_field(summary, "Lead Level") or extract_field(summary, "Lead Score") or extract_field(summary, "Qualification Level")
        
        # If markdown extraction failed, try paragraph extraction
        if not caller_name and not caller_email:
            paragraph_data = extract_from_paragraph(summary)
            caller_name = paragraph_data.get('name') or caller_name
            caller_email = paragraph_data.get('email') or caller_email
            caller_phone = paragraph_data.get('phone') or caller_phone
            inquiry_type = paragraph_data.get('inquiry_type') or inquiry_type
            asset_details = paragraph_data.get('asset_details') or asset_details
            location = paragraph_data.get('location') or location
            deal_size = paragraph_data.get('deal_size') or deal_size
            urgency = paragraph_data.get('urgency') or urgency
        
        # Normalize lead score to hot/warm/cold
        if lead_score:
            lead_score_lower = lead_score.lower()
            if "hot" in lead_score_lower:
                lead_score = "hot"
            elif "warm" in lead_score_lower:
                lead_score = "warm"
            elif "cold" in lead_score_lower:
                lead_score = "cold"
            elif "information seeker" in lead_score_lower or "research" in lead_score_lower:
                lead_score = "cold"
        
        logger.info(f"Extracted data - Name: {caller_name}, Email: {caller_email}, Phone: {caller_phone}")
        logger.info(f"Inquiry: {inquiry_type}, Location: {location}, Lead Score: {lead_score}")
        
        # Create call log entry
        call_log = CallLog(
            call_id=call_data.id,
            
            # Contact Information (parsed from summary)
            caller_name=caller_name,
            caller_email=caller_email,
            caller_phone=caller_phone,
            
            # Qualification Data (parsed from summary)
            caller_role=None,  # Extract if available in summary
            inquiry_type=inquiry_type,
            asset_details=asset_details,
            location=location,
            deal_size=deal_size,
            urgency=urgency,
            
            # Call Details
            call_summary=summary,
            transcript=transcript,
            key_requirements=[],
            call_sentiment=call_sentiment,
            lead_score=lead_score,
            has_current_broker=None,
            
            # Metadata
            call_status=call_data.status,
            call_type=call_data.type,
            phone_number_id=call_data.phoneNumberId,
            vapi_created_at=call_data.createdAt,
            vapi_updated_at=call_data.updatedAt,
            
            # Raw payload
            raw_payload=payload.dict()
        )
        
        # Save to database
        db.add(call_log)
        db.commit()
        db.refresh(call_log)
        
        # Log to console with pretty formatting
        _log_call_to_console(call_log)
        
        # Log to JSON file
        log_call_details(call_log.to_dict())
        
        logger.info(f"Call {call_data.id} saved successfully")
        
        return WebhookResponseSchema(
            status="success",
            message="Call logged successfully",
            call_id=call_log.call_id,
            timestamp=call_log.created_at.isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing webhook: {str(e)}"
        )


def _log_call_to_console(call_log: CallLog):
    """Pretty print call details to console"""
    separator = "=" * 70
    logger.info(separator)
    logger.info("*** NEW CALL RECEIVED AND LOGGED ***")
    logger.info(separator)
    logger.info(f"Call ID: {call_log.call_id}")
    logger.info(f"Call Status: {call_log.call_status}")
    logger.info(separator)
    logger.info("CALLER INFORMATION:")
    logger.info(f"  - Name: {call_log.caller_name}")
    logger.info(f"  - Email: {call_log.caller_email}")
    logger.info(f"  - Phone: {call_log.caller_phone}")
    logger.info(separator)
    logger.info("QUALIFICATION DATA:")
    logger.info(f"  - Role: {call_log.caller_role}")
    logger.info(f"  - Inquiry Type: {call_log.inquiry_type}")
    logger.info(f"  - Property Type: {call_log.asset_details}")
    logger.info(f"  - Location: {call_log.location}")
    logger.info(f"  - Budget: {call_log.deal_size}")
    logger.info(f"  - Timeline: {call_log.urgency}")
    logger.info(separator)
    logger.info("CALL ANALYSIS:")
    logger.info(f"  - Sentiment: {call_log.call_sentiment}")
    logger.info(f"  - Lead Score: {call_log.lead_score}")
    logger.info(f"  - Has Current Broker: {call_log.has_current_broker}")
    logger.info(separator)
    summary_preview = call_log.call_summary[:200] if call_log.call_summary else "N/A"
    logger.info(f"Summary: {summary_preview}...")
    logger.info(separator)


@router.get("/calls")
async def get_all_calls(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get all logged calls with pagination"""
    try:
        total = db.query(CallLog).count()
        calls = db.query(CallLog)\
            .order_by(desc(CallLog.created_at))\
            .limit(limit)\
            .offset(offset)\
            .all()
        
        return {
            "total": total,
            "limit": limit,
            "offset": offset,
            "calls": [call.to_dict() for call in calls]
        }
    except Exception as e:
        logger.error(f"Error fetching calls: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/calls/{call_id}")
async def get_call_by_id(
    call_id: str,
    db: Session = Depends(get_db)
):
    """Get specific call by ID"""
    try:
        call = db.query(CallLog)\
            .filter(CallLog.call_id == call_id)\
            .first()
        
        if not call:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Call {call_id} not found"
            )
        
        return call.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching call {call_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/leads/hot")
async def get_hot_leads(db: Session = Depends(get_db)):
    """Get all hot leads"""
    try:
        leads = db.query(CallLog)\
            .filter(CallLog.lead_score == "hot")\
            .order_by(desc(CallLog.created_at))\
            .all()
        
        return {
            "total": len(leads),
            "leads": [lead.to_dict() for lead in leads]
        }
    except Exception as e:
        logger.error(f"Error fetching hot leads: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get call statistics"""
    try:
        total_calls = db.query(CallLog).count()
        hot_leads = db.query(CallLog).filter(CallLog.lead_score == "hot").count()
        warm_leads = db.query(CallLog).filter(CallLog.lead_score == "warm").count()
        cold_leads = db.query(CallLog).filter(CallLog.lead_score == "cold").count()
        
        positive_sentiment = db.query(CallLog).filter(CallLog.call_sentiment == "positive").count()
        
        return {
            "total_calls": total_calls,
            "leads": {
                "hot": hot_leads,
                "warm": warm_leads,
                "cold": cold_leads
            },
            "positive_sentiment": positive_sentiment
        }
    except Exception as e:
        logger.error(f"Error fetching stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

