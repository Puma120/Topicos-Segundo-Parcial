from fastapi import FastAPI
from routers import customers



app = FastAPI(title="My API", version="0.1.0", port=8000)

@app.get("/")
async def root():
    return {"message": "Hello World"}

app.include_router(customers.router)
