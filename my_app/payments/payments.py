from fastapi import APIRouter, Depends, Request, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import os
import uuid
import json
import redis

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
    user=Depends(auth.get_current_user),
    database: AsyncSession = Depends(my_base.get_db),
):
    if body.amount < 500:
        raise HTTPException(400, "Minimum amount is N500")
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
            "https://api.paystack.co/transaction/initializer",
            headers = { "Authorization": f"Bearer{PAYSTACK_SECRET_KEY}", "Content-Type": "application/json" },
            json = {
                "email": user.useremail,
                "amount": amount_kobo,
                "reference": reference,
                "callback-url": f"{FRONTEND_URL}/payment/callback?reference={reference}",
                "metadata": { "user-id": str(user.id), "purpose": body.purpose },
            }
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
    result = await database.execute(
        select(Payment).where(
            Payment.reference == reference,
            Payment.user_id == user.id
        )
    )

    payment = result.scalars().first()
    if not payment:
        raise HTTPException(404, "Payment not found")

    return {
        "reference": payment.reference,
        "amount": payment.amount_kobo,
        "status": payment.status,
        "channel": payment.channel,
        "paid_at": payment.paid_at,
    }

@router.get("/webhook")
async def paystack_webhook(
    request: Request,
    database: AsyncSession = Depends(my_base.get_db),
):
    body = await request.body()
    signature = request.headers.get("x-paystack-signature", "")

    event = json.loads(body)
    if event.get("event") != "charge.success":
        return { "status": "ignored" }

    data = event["data"]
    reference = data["reference"]
    # Redis lock -avoids double processing
    lock_key = f"payments:lock:{reference}"
    locked = await redis.set(lock_key, "1", nx=True, ex=30)
    if not locked:
        return {
            "status": "already processed"
        }

    try:
        # Idempotency - check database first
        result = await database.execute(
            select(Payment).where(
                Payment.reference == reference
            )
        )
        
        if not payment:
            return { "status": "unknown reference" }
        if payment.status == "success":
            return { "status": "already processed" }

        # Still verify with Paystack API
        async with httpx.AsyncClient(timeout=30) as client:
            verification = await client.get(
                f"https://api.paystack.co/transaction/verify/{reference}",
                headers={ "Authorization": f"Beare {PAYSTACK_SECRET}" }
            )
            v = verification.json()["data"]
            if v["status"] != "success":
                return { "status": "not successful" }

            amount_kobo = v["amount"]
            channel = v.get("channel")

        # When successful
        payment.status = "success"
        payment.channel = channel
        from datetime import datetime, timezone
        payment.paid_at = datetime.now(timezone.utc)

        # Unlock premium
        # payment.user.is_premium

        await database.commit()

        # Alert Reactjs frontend
        await redis.publish(
            f"payments: {payment.user_id}",
            json.dumps({
                "type": "payment_successful",
                "reference": reference,
                "amount_kobo": amount_kobo,
            })
        )
        return { "status": "ok" }

    finally:
        await redis.delete(lock_key)
