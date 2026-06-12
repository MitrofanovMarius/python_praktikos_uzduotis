# routers/auth_router.py - Registracija ir prisijungimas

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.models import User
from schemas.schemas import UserCreate, UserOut, Token
from auth import hash_password, verify_password, create_token

router = APIRouter(prefix="/auth", tags=["Autentifikacija"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Naujo vartotojo registracija"""

    # Tikriname ar username jau užimtas
    existing = db.query(User).filter(User.username == user_data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Toks vartotojo vardas jau egzistuoja")

    # Tikriname ar email jau užimtas
    existing_email = db.query(User).filter(User.email == user_data.email).first()
    if existing_email:
        raise HTTPException(status_code=400, detail="Toks el. paštas jau registruotas")

    # Sukuriame naują vartotoją
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hash_password(user_data.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
def login(user_data: UserCreate, db: Session = Depends(get_db)):
    """Prisijungimas - grąžina JWT token'ą"""

    # Ieškome vartotojo
    user = db.query(User).filter(User.username == user_data.username).first()
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Neteisingi prisijungimo duomenys")

    # Sukuriame token'ą
    token = create_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=UserOut)
def get_me(db: Session = Depends(get_db), token: str = Depends(__import__("auth").oauth2_scheme)):
    """Gauti savo profilio informaciją"""
    from auth import get_current_user
    # Paprasčiau - tiesiog importuojame funkciją
    from fastapi import Request
    username = __import__("auth").decode_token(token)
    user = db.query(User).filter(User.username == username).first()
    return user
