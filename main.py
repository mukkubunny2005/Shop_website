import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="RAMU AUTOMOBILE Emergency Assistance", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

EXCEL_FLOW_URL = os.getenv("EXCEL_FLOW_URL", "").strip()
PHONE = "+919391285351"
SHOP_MAP_URL = "https://maps.app.goo.gl/bntu5YtYeNsr69fp6?g_st=ac"


class AssistanceRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(min_length=10, max_length=16)
    vehicle: Literal["Load Auto", "Passenger Auto", "Tata Ace", "Van", "Bike", "Car", "Tractor", "Truck"]
    issue: str = Field(min_length=3, max_length=1000)
    latitude: float
    longitude: float

    @field_validator("phone")
    @classmethod
    def valid_phone(cls, value: str) -> str:
        digits = re.sub(r"\\D", "", value)
        if len(digits) < 10 or len(digits) > 13:
            raise ValueError("Enter a valid phone number")
        return value


@app.get("/")
async def home():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/api/config")
async def config():
    return {"phone": PHONE, "shop_map_url": SHOP_MAP_URL}


@app.post("/api/requests")
async def create_request(payload: AssistanceRequest):
    if not EXCEL_FLOW_URL:
        raise HTTPException(
            status_code=503,
            detail="Excel connection is not configured yet. Please contact the service team directly."
        )

    maps_url = f"https://www.google.com/maps?q={payload.latitude},{payload.longitude}"
    record = {
        "request_id": str(uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "customer_name": payload.name.strip(),
        "phone": payload.phone.strip(),
        "vehicle": payload.vehicle,
        "problem": payload.issue.strip(),
        "latitude": payload.latitude,
        "longitude": payload.longitude,
        "customer_map_link": maps_url,
        "status": "New",
    }
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(EXCEL_FLOW_URL, json=record)
            response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Could not save the request to Excel. Please call the service team.")

    return {"ok": True, "request_id": record["request_id"], "message": "Your assistance request was submitted."}
