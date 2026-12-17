import base64
import httpx2
from fastapi import HTTPException
import os

PAYPAL_CLIENT_ID = os.getenv("PAYPAL_CLIENT_ID")
PAYPAL_CLIENT_SECRET = os.getenv("PAYPAL_CLIENT_SECRET")
PAYPAL_BASE_URL = os.getenv("PAYPAL_BASE_URL", "https://api-m.sandbox.paypal.com")


async def obtener_codigo_de_acceso() -> str:
    auth_str = f"{PAYPAL_CLIENT_ID}:{PAYPAL_CLIENT_SECRET}"
    b64_auth = base64.b64encode(auth_str.encode()).decode()

    headers = {
        "Authorization": f"Basic {b64_auth}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {"grant_type": "client_credentials"}

    async with httpx2.AsyncClient() as client:
        response = await client.post(f"{PAYPAL_BASE_URL}/v1/oauth2/token", headers=headers, data=data)
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Error al autenticar con PayPal")
        return response.json()["access_token"]


async def crear_orden_paypal(monto: float, divisa: str = "USD") -> dict:
    token = await obtener_codigo_de_acceso()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "intent": "CAPTURE",
        "purchase_units": [
            {
                "amount": {
                    "currency_code": divisa,
                    "value": f"{monto:.2f}"
                }
            }
        ],
        "application_context": {
            "return_url": "https://frontend.com/pago-exitoso",
            "cancel_url": "https://frontend.com/pago-cancelado",
            "user_action": "PAY_NOW"
        }
    }

    async with httpx2.AsyncClient() as client:
        response = await client.post(f"{PAYPAL_BASE_URL}/v2/checkout/orders", headers=headers, json=payload)
        if response.status_code not in (200, 201):
            raise HTTPException(status_code=500, detail="Error al crear la orden en PayPal")
        return response.json()


async def capturar_orden_paypal(order_id: str) -> dict:
    token = await obtener_codigo_de_acceso()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    async with httpx2.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{PAYPAL_BASE_URL}/v2/checkout/orders/{order_id}/capture",
                headers=headers,
                json={},
            )
        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Error de conexión al capturar el pago en PayPal: {exc!r}",
            ) from exc

        if response.status_code not in (200, 201):
            raise HTTPException(
                status_code=500,
                detail=f"Error al capturar el pago en PayPal ({response.status_code}): {response.text}",
            )
        return response.json()

