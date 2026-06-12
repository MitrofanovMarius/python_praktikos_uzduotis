# main.py - Pagrindinis aplikacijos failas

from fastapi import FastAPI
from database import engine, Base
from routers import auth_router, reservations_router

# Sukuriame visas DB lenteles automatiškai paleidžiant
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Rezervacijų valdymo sistema",
    description="Backend API rezervacijų kūrimui, peržiūrai, redagavimui ir šalinimui",
    version="1.0.0"
)

# Prijungiame router'ius
app.include_router(auth_router.router)
app.include_router(reservations_router.router)


@app.get("/")
def root():
    """Pagrindinis endpoint - patikrinimui ar serveris veikia"""
    return {"message": "Rezervacijų sistema veikia!", "docs": "/docs"}
