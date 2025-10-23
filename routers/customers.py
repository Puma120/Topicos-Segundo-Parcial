from fastapi import APIRouter, HTTPException, Query
from typing import List
from models import CustomerIn, CustomerOut
from database import create_customer, get_all_customers, get_customer_by_id, update_customer, delete_customer, init_db

router = APIRouter(prefix="/customers", tags=["customers"])
#inicializar la base de datos
init_db()

@router.post("/", status_code=201)
async def create_customers(customer: CustomerIn) -> CustomerOut:
    customer_dict = create_customer(
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        address=customer.address
    )
    return CustomerOut(**customer_dict)

@router.get("/")
async def list_customers() -> list[CustomerOut]:
    customers = get_all_customers()
    return [CustomerOut(**customer) for customer in customers]

@router.get("/{customer_id}")
async def get_customer(customer_id: int) -> CustomerOut:
    customer = get_customer_by_id(customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerOut(**customer)

@router.put("/{customer_id}")
async def update_customer_endpoint(customer_id: int, customer: CustomerIn) -> CustomerOut:
    updated_customer = update_customer(
        customer_id=customer_id,
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        address=customer.address
    )
    if updated_customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerOut(**updated_customer)

@router.delete("/{customer_id}", status_code=204)
async def delete_customer_endpoint(customer_id: int):
    deleted = delete_customer(customer_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Customer not found")
    return None