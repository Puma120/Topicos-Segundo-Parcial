from fastapi import FastAPI
from routers import zones, vehicles, sessions, wallet
from database import init_db

app = FastAPI(title="ParkiLite API", version="0.1.0")

init_db()

@app.get("/")
async def root():
    return {"message": "ParkiLite API"}

# Ruta de las zonas de estacionamiento
app.include_router(zones.router)
# Ruta de los vehiculos
app.include_router(vehicles.router)
# Ruta de las sesiones de estacionamiento
app.include_router(sessions.router)
# Ruta de la cartera
app.include_router(wallet.router)
