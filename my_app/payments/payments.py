from fastapi import APIRouter, Depends, Request, HTTPException
from pydantic import BaseModel
import os
import uuid
import json

from my_app.data import my_base
from my_app.services import auth

router = APIRouter(prefix="/api/payments", tags=["payments"])

PAYSTACK_SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

class InitBody(BaseModel):
    amount: int
    purpose: str = "premium access"
    metadata: dict = {}

@router.post("/initialize")
async def initialize_payment(
    body: InitBody,
    user=Depends(auth.get_current_user) # create a get_current_user function in auth.py
):
    if body.amount < 5000:
        raise HTTPException(400, "Minimum amount is N5000")
    reference = f"pay_{uuid.uuid4().hex[:14]}"
    amount_naira = int(body.amount)

    await my_base.get_db.execute()
