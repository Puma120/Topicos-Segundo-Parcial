from fastapi import APIRouter, HTTPException, Header
from typing import List
from models import VehicleIn, Vehicle
from database import (
    get_user_by_api_key, create_vehicle, get_vehicles_by_user,
    get_vehicle_by_plate
)

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])

def get_current_user(x_api_key: str = Header(None)) -> dict:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key requerida")
    
    user = get_user_by_api_key(x_api_key)
    if not user:
        raise HTTPException(status_code=401, detail="API key inválida")
    
    return user

@router.post("/", response_model=Vehicle, status_code=201)
async def create_new_vehicle(vehicle: VehicleIn, x_api_key: str = Header(None)):
    user = get_current_user(x_api_key)
    
    existing = get_vehicle_by_plate(vehicle.plate)
    if existing:
        raise HTTPException(status_code=409, detail="Vehículo ya registrado")
    
    new_vehicle = create_vehicle(user["id"], vehicle.plate)
    return new_vehicle

@router.get("/", response_model=List[Vehicle])
async def list_vehicles(x_api_key: str = Header(None)):
    user = get_current_user(x_api_key)
    vehicles = get_vehicles_by_user(user["id"])
    return vehicles
