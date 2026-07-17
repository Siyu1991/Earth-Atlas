from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["AI"])


class IdentifyResponse(BaseModel):
    results: list


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


@router.post("/identify")
def identify_species():
    results = ai_service.identify_species()
    return {"results": results}


@router.get("/daily-facts")
def daily_facts(count: int = 3):
    facts = ai_service.get_daily_facts(count)
    return {"facts": facts}


@router.post("/chat")
def chat(request: ChatRequest):
    response = ai_service.chat_response(request.message)
    return {"response": response}
