from pydantic import BaseModel
from datetime import datetime

class User(BaseModel):
    id: int
    email: str
    api_key: str
    balance: float

class Zone(BaseModel):
    id: int
    name: str
    rate_per_min: float
    max_minutes: int

class VehicleIn(BaseModel):
    plate: str

class Vehicle(BaseModel):
    id: int
    user_id: int
    plate: str

class SessionStart(BaseModel):
    plate: str
    zone_id: int

class SessionStop(BaseModel):
    session_id: int

class ParkingSession(BaseModel):
    id: int
    user_id: int
    vehicle_id: int
    zone_id: int
    started_at: datetime
    ended_at: datetime | None
    minutes: int | None
    cost: float | None
    status: str
    cost_total: float | None = None

class DepositRequest(BaseModel):
    amount: float

