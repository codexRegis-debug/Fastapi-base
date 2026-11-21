import hashlib
import json

from fastapi import FastAPI, Depends

app = FastAPI()

@app.post('/api/payments/webhook') # come back to edit
async def webhook(request: Request):
    body = await reques.body()
    signature = request.headers.get('x-paystack-signature')
    if (signature != expected) :
        return {'status': 'invalid'}

event = json.loads(body)
