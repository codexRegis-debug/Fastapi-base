from fastapi import APIRouter, Depends, Request, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
import os
import uuid
import json

from my_app.data import my_base
from my_app.services import auth
from my_app.models import models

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
    user=Depends(auth.get_current_user), # create a get_current_user function in auth.py
    database: AsyncSession = Depends(my_base.get_db),
):
    if body.amount < 5000:
        raise HTTPException(400, "Minimum amount is N5000")
    reference = f"pay_{uuid.uuid4().hex[:14]}"
    amount_naira = int(body.amount)

    payment = models.Payment(
        user_id = user.id,
        reference=reference,
        amount_kobo=amount_kobo,
        status="pending",
        metadata_= { "purpose": body.purpose, **body.metadata },
    )

    database.add(payment)
    await database.commit()

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            # paystack url once it is gotten
        )
        data = response.json()
        if not data.get("status"):
            payment.status = "failed"
            await database.commit()
            raise HTTPException(400, data.get("message", "Paystack init failed"))

    return {
        "authorization_url": data["data"]["authorization_url"],
        "reference": reference,
        "access_code": data["data"]["access_code"]
    }

@router.get("/{reference}")
async def get_payment(
    reference: str,
    user=Depends(auth.get_current_user),
    database: AsyncSession = Depends(my_base.get_db),
):
    pass # come later after registering paystack and installing httpx
