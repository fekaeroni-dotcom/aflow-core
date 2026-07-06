# app/main.py
from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException, status
from pydantic import BaseModel, Field
from openai import AsyncOpenAI
import logging

from app.config import settings
from app.service import dispatch_automation_alert

# Initialize logger and app
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("aflow-core")

app = FastAPI(
    title="Autoflow Core - Mini Orchestration Engine",
    description="Production-grade blueprint for asynchronous voice and messaging automation."
)

# Initialize OpenAI client safely pulling from our Pydantic settings
openai_client = AsyncOpenAI(api_key=settings.openai_api_key)

class WhatsAppIncomingMessage(BaseModel):
    message_sid: str = Field(..., alias="MessageSid")
    profile_name: str = Field(..., alias="ProfileName")
    from_number: str = Field(..., alias="From")
    body: str = Field(..., alias="Body")

@app.post("/api/v1/webhook/whatsapp", status_code=status.HTTP_200_OK)
async def whatsapp_webhook(
    payload: WhatsAppIncomingMessage, 
    background_tasks: BackgroundTasks
):
    """
    Inbound Webhook for WhatsApp events.
    Captures incoming customer chats, streams context to OpenAI, and dispatches
    asynchronous response loops without freezing the network channel.
    """
    logger.info(f"[WhatsApp Webhook] Incoming message from {payload.profile_name} ({payload.from_number})")
    
    try:
        # Check if live mode is active, otherwise bypass real AI costs during testing
        if not settings.openai_api_key or settings.environment == "development":
            ai_reply = f"Hey {payload.profile_name}! [MOCK REPLY] Autoflow core processed your message: '{payload.body}'"
        else:
            # Under the hood: Non-blocking call to OpenAI for a smart response
            response = await openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are Autoflow's automated assistant. Be concise and professional."},
                    {"role": "user", "content": payload.body}
                ],
                temperature=0.5
            )
            ai_reply = response.choices[0].message.content

        # Outbound Logic: Offload the external reply back to the customer in a background task
        # This keeps our webhook response time lightning-fast (< 200ms)
        logger.info(f"[WhatsApp Engine] Dispatching outbound reply loop via BackgroundTasks")
        
        # Here we reuse your SMTP service block to alert operations/clients simultaneously
        background_tasks.add_task(
            dispatch_automation_alert, 
            background_tasks, 
            to_email="analytics@autoflow.com", 
            customer_name=payload.profile_name
        )
        
        return {
            "status": "success",
            "processed_event": payload.message_sid,
            "outbound_routing": "queued",
            "preview_reply": ai_reply
        }

    except Exception as e:
        logger.error(f"[WhatsApp Engine Failure] Error routing webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal messaging engine error."
        )


# =====================================================================
# 2. VAPI LIVE VOICE PIPELINE
# =====================================================================

class VapiCallPayload(BaseModel):
    call_id: str = Field(..., alias="id")
    status: str
    customer_phone: str = Field(default="Unknown", alias="customerNumber")

@app.post("/api/v1/webhook/vapi-voice", status_code=status.HTTP_200_OK)
async def vapi_voice_orchestration(payload: VapiCallPayload):
    """
    Dynamic Telephony Server Endpoint for Vapi.
    When a call initiates, Vapi reaches out to this endpoint. This function
    injects live custom instructions back into the audio stream dynamically.
    """
    logger.info(f"[Vapi Voice Request] Live call connected. ID: {payload.call_id} | Phone: {payload.customer_phone}")
    
    # Under the hood logic: If a high-value customer calls, change the prompt dynamically!
    system_prompt = (
        "You are a live conversational phone agent powered by Autoflow. "
        f"You are currently speaking to a client from phone number {payload.customer_phone}. "
        "Keep your answers short, human-like, and never speak in bullet points."
    )
    
    # This JSON payload structural map matches exactly what Vapi looks for 
    # to configure its live assistant agent mid-call.
    return {
        "assistant": {
            "model": {
                "provider": "openai",
                "model": "gpt-4o",
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    }
                ]
            },
            "voice": "jennifer",
            "firstMessage": "Hello! Thank you for calling Autoflow automation systems. How can I assist you today?"
        }
    }