from fastapi import APIRouter, Header
from typing import List
from models import Zone
from database import get_all_zones, get_user_by_api_key
from fastapi import HTTPException

router = APIRouter(prefix="/zones", tags=["Zones"])

def get_current_user(x_api_key: str = Header(None)) -> dict:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key requerida")
    
    user = get_user_by_api_key(x_api_key)
    if not user:
        raise HTTPException(status_code=401, detail="API key inválida")
    
    return user

@router.get("/", response_model=List[Zone])
async def list_zones(x_api_key: str = Header(None)):
    get_current_user(x_api_key)
    zones = get_all_zones()
    return zones
