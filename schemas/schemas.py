# schemas/schemas.py - Duomenų validavimo schemos (Pydantic)

from pydantic import BaseModel, ConfigDict
from typing import Optional


# ─── VARTOTOJŲ SCHEMOS ────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    """Registracijai"""
    username: str
    email: str
    password: str


class UserLogin(BaseModel):
    """Prisijungimui"""
    username: str
    password: str


class UserOut(BaseModel):
    """Grąžinamam vartotojui (be slaptažodžio)"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    is_admin: bool


# ─── REZERVACIJŲ SCHEMOS ──────────────────────────────────────────────────────

class ReservationCreate(BaseModel):
    """Naujam įrašui sukurti"""
    title: str
    description: Optional[str] = ""
    date: str   # "2024-12-31"
    time: str   # "14:00"


class ReservationUpdate(BaseModel):
    """Redagavimui (visi laukai neprivalomi)"""
    title: Optional[str] = None
    description: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    status: Optional[str] = None


class ReservationOut(BaseModel):
    """Grąžinamai rezervacijai"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    date: str
    time: str
    status: str
    owner_id: int


# ─── TOKEN SCHEMA ─────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str
