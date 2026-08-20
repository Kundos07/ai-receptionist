from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import check_db_connection
from app.api import business, services, customers, appointments, chat, dashboard, whatsapp

app = FastAPI(title="AI Receptionist")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(business.router)
app.include_router(services.router)
app.include_router(customers.router)
app.include_router(appointments.router)
app.include_router(chat.router)
app.include_router(dashboard.router)
app.include_router(whatsapp.router)


@app.get("/health")
def health():
    try:
        check_db_connection()
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    return {"status": "ok", "db": db_status}