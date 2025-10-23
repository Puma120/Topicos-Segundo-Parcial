from fastapi import APIRouter, HTTPException, Header
from models import SessionStart, SessionStop, ParkingSession
from database import (
    get_active_sessions_by_user, get_user_by_api_key, get_vehicle_by_plate, get_zone_by_id,
    get_active_session_by_vehicle, create_parking_session,
    get_session_by_id, update_session_on_stop, update_user_balance,
    get_user_by_id
)
from datetime import datetime
import math

router = APIRouter(prefix="/sessions", tags=["Parking Sessions"])

def get_current_user(x_api_key: str = Header(None)) -> dict:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key requerida")
    
    user = get_user_by_api_key(x_api_key)
    if not user:
        raise HTTPException(status_code=401, detail="API key inválida")
    
    return user

@router.post("/start", response_model=ParkingSession, status_code=201)
async def start_session(session_data: SessionStart, x_api_key: str = Header(None)):
    user = get_current_user(x_api_key)
    
    vehicle = get_vehicle_by_plate(session_data.plate)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehículo no encontrado")
    
    if vehicle["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Vehículo no pertenece al usuario")
    
    zone = get_zone_by_id(session_data.zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zona no encontrada")
    
    active_session = get_active_session_by_vehicle(vehicle["id"])
    if active_session:
        raise HTTPException(status_code=409, detail="El vehículo ya tiene una sesión activa")
    
    new_session = create_parking_session(user["id"], vehicle["id"], session_data.zone_id)
    
    return {
        "id": new_session["id"],
        "user_id": new_session["user_id"],
        "vehicle_id": new_session["vehicle_id"],
        "zone_id": new_session["zone_id"],
        "started_at": datetime.fromisoformat(new_session["started_at"]),
        "ended_at": None,
        "minutes": None,
        "cost": None,
        "status": new_session["status"]
    }

@router.post("/stop", response_model=ParkingSession)
async def stop_session(session_data: SessionStop, x_api_key: str = Header(None)):
    user = get_current_user(x_api_key)
    
    session = get_session_by_id(session_data.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    
    if session["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Sesión no pertenece al usuario")
    
    if session["status"] != "active":
        raise HTTPException(status_code=422, detail="La sesión no está activa")
    
    zone = get_zone_by_id(session["zone_id"])
    
    ended_at = datetime.now()
    started_at = datetime.fromisoformat(session["started_at"])
    
    duration_seconds = (ended_at - started_at).total_seconds()
    minutes = math.ceil(duration_seconds / 60)
    
    if minutes <= 3:
        cost = 0.0
        status = "completed"
    else:
        cost = minutes * zone["rate_per_min"]
        
        if minutes > zone["max_minutes"]:
            status = "fined"
        else:
            current_user = get_user_by_id(user["id"])
            if current_user["balance"] < cost:
                status = "pending_payment"
            else:
                status = "completed"
                update_user_balance(user["id"], current_user["balance"] - cost)
    
    updated_session = update_session_on_stop(
        session["id"],
        ended_at.isoformat(),
        minutes,
        cost,
        status
    )
    
    cost_total = None
    if status == "fined":
        cost_total = cost + 100
    
    return {
        "id": updated_session["id"],
        "user_id": updated_session["user_id"],
        "vehicle_id": updated_session["vehicle_id"],
        "zone_id": updated_session["zone_id"],
        "started_at": datetime.fromisoformat(updated_session["started_at"]),
        "ended_at": datetime.fromisoformat(updated_session["ended_at"]),
        "minutes": updated_session["minutes"],
        "cost": updated_session["cost"],
        "status": updated_session["status"],
        "cost_total": cost_total
    }

@router.get("/{session_id}", response_model=ParkingSession)
async def get_session(session_id: int, x_api_key: str = Header(None)):
    user = get_current_user(x_api_key)
    
    session = get_session_by_id(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    
    if session["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Sesión no pertenece al usuario")
    
    cost_total = None
    if session["status"] == "fined" and session["cost"] is not None:
        cost_total = session["cost"] + 100
    
    return {
        "id": session["id"],
        "user_id": session["user_id"],
        "vehicle_id": session["vehicle_id"],
        "zone_id": session["zone_id"],
        "started_at": datetime.fromisoformat(session["started_at"]),
        "ended_at": datetime.fromisoformat(session["ended_at"]) if session["ended_at"] else None,
        "minutes": session["minutes"],
        "cost": session["cost"],
        "status": session["status"],
        "cost_total": cost_total
    }

@router.get("/", response_model=list[ParkingSession])
async def get_active_sessions(x_api_key: str = Header(None)):
    user = get_current_user(x_api_key)
    sessions = get_active_sessions_by_user(user["id"])
    return [{
        "id": session["id"],
        "user_id": session["user_id"],
        "vehicle_id": session["vehicle_id"],
        "zone_id": session["zone_id"],
        "started_at": datetime.fromisoformat(session["started_at"]),
        "ended_at": datetime.fromisoformat(session["ended_at"]) if session["ended_at"] else None,
        "minutes": session["minutes"],
        "cost": session["cost"],
        "status": session["status"],
        "cost_total": session["cost"] + 100 if session["status"] == "fined" else None
    } for session in sessions]
async def get_active_sessions(x_api_key: str = Header(None)):
    user = get_current_user(x_api_key)
    sessions = get_active_sessions_by_user(user["id"])
    return [{
        "id": session["id"],
        "user_id": session["user_id"],
        "vehicle_id": session["vehicle_id"],
        "zone_id": session["zone_id"],
        "started_at": datetime.fromisoformat(session["started_at"]),
        "ended_at": datetime.fromisoformat(session["ended_at"]) if session["ended_at"] else None,
        "minutes": session["minutes"],
        "cost": session["cost"],
        "status": session["status"],
        "cost_total": session["cost"] + 100 if session["status"] == "fined" else None
    } for session in sessions]