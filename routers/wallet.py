from fastapi import APIRouter, HTTPException, Header
from models import DepositRequest, User
from database import get_user_by_api_key, get_user_by_id, update_user_balance

router = APIRouter(prefix="/wallet", tags=["Wallet"])

def get_current_user(x_api_key: str = Header(None)) -> dict:
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key requerida")
    
    user = get_user_by_api_key(x_api_key)
    if not user:
        raise HTTPException(status_code=401, detail="API key inválida")
    
    return user

@router.post("/deposit", response_model=User)
async def deposit_to_wallet(deposit: DepositRequest, x_api_key: str = Header(None)):
    user = get_current_user(x_api_key)
    
    if deposit.amount <= 0:
        raise HTTPException(status_code=422, detail="El monto debe ser mayor a 0")
    
    current_user = get_user_by_id(user["id"])
    new_balance = current_user["balance"] + deposit.amount
    update_user_balance(user["id"], new_balance)
    
    updated_user = get_user_by_id(user["id"])
    return updated_user
