# auth.py - Autentifikacija ir autorizacija

from datetime import datetime, timedelta
from jose import JWTError, jwt
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
from models.models import User

# ─── KONFIGŪRACIJA ────────────────────────────────────────────────────────────

SECRET_KEY = "labai-slaptas-raktas-pakeisk-egzamino-metu"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ─── SLAPTAŽODŽIŲ FUNKCIJOS ───────────────────────────────────────────────────

def hash_password(password: str) -> str:
    """Užšifruoja slaptažodį"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Tikrina ar slaptažodis teisingas"""
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ─── JWT TOKEN FUNKCIJOS ──────────────────────────────────────────────────────

def create_token(data: dict) -> str:
    """Sukuria JWT token'ą"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> str:
    """Iššifruoja token'ą ir grąžina username"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Neteisingas token'as")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Neteisingas token'as")


# ─── PRIKLAUSOMYBĖS (DEPENDENCIES) ───────────────────────────────────────────

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Grąžina prisijungusį vartotoją pagal token'ą"""
    username = decode_token(token)
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Vartotojas nerastas")
    return user


def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """Tikrina ar vartotojas yra administratorius"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Tik administratoriams")
    return current_user
