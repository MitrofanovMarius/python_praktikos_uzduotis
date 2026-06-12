# routers/reservations_router.py - Rezervacijų CRUD + filtravimas, rūšiavimas, puslapiavimas

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from database import get_db
from models.models import Reservation, User
from schemas.schemas import ReservationCreate, ReservationUpdate, ReservationOut
from auth import get_current_user, get_admin_user

router = APIRouter(prefix="/reservations", tags=["Rezervacijos"])


# ─── SĄRAŠAS su filtravimu, rūšiavimu, puslapiavimu, paieška ────────────────

@router.get("/", response_model=List[ReservationOut])
def get_reservations(
    # Paieška
    search: Optional[str] = Query(None, description="Ieškoti pagal pavadinimą"),
    # Filtravimas
    status: Optional[str] = Query(None, description="Filtruoti pagal statusą: active / cancelled"),
    date: Optional[str] = Query(None, description="Filtruoti pagal datą: 2024-12-31"),
    # Rūšiavimas
    sort_by: str = Query("date", description="Rūšiuoti pagal: date, title, time"),
    order: str = Query("asc", description="Tvarka: asc arba desc"),
    # Puslapiavimas
    page: int = Query(1, ge=1, description="Puslapio numeris"),
    page_size: int = Query(10, ge=1, le=100, description="Įrašų skaičius puslapyje"),
    # Autentifikacija
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Gauti rezervacijų sąrašą su filtravimu, rūšiavimu ir puslapiavimu"""

    query = db.query(Reservation)

    # Administratorius mato visus, paprastas vartotojas - tik savo
    if not current_user.is_admin:
        query = query.filter(Reservation.owner_id == current_user.id)

    # Paieška pagal pavadinimą
    if search:
        query = query.filter(Reservation.title.contains(search))

    # Filtravimas pagal statusą
    if status:
        query = query.filter(Reservation.status == status)

    # Filtravimas pagal datą
    if date:
        query = query.filter(Reservation.date == date)

    # Rūšiavimas
    sort_column = getattr(Reservation, sort_by, Reservation.date)
    if order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    # Puslapiavimas
    skip = (page - 1) * page_size
    reservations = query.offset(skip).limit(page_size).all()

    return reservations


# ─── VIENA REZERVACIJA ────────────────────────────────────────────────────────

@router.get("/{reservation_id}", response_model=ReservationOut)
def get_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Gauti vieną rezervaciją pagal ID"""
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Rezervacija nerasta")

    # Tikrinimas: ar vartotojas turi teisę matyti šią rezervaciją
    if not current_user.is_admin and reservation.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Neturite prieigos prie šios rezervacijos")

    return reservation


# ─── SUKURTI ──────────────────────────────────────────────────────────────────

@router.post("/", response_model=ReservationOut, status_code=201)
def create_reservation(
    data: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Sukurti naują rezervaciją"""
    new_reservation = Reservation(
        title=data.title,
        description=data.description,
        date=data.date,
        time=data.time,
        owner_id=current_user.id
    )
    db.add(new_reservation)
    db.commit()
    db.refresh(new_reservation)
    return new_reservation


# ─── REDAGUOTI ────────────────────────────────────────────────────────────────

@router.put("/{reservation_id}", response_model=ReservationOut)
def update_reservation(
    reservation_id: int,
    data: ReservationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Redaguoti rezervaciją"""
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Rezervacija nerasta")

    # Tikrinimas: tik savininkas arba admin gali redaguoti
    if not current_user.is_admin and reservation.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Neturite teisių redaguoti šią rezervaciją")

    # Atnaujiname tik tuos laukus, kurie buvo perduoti
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(reservation, field, value)

    db.commit()
    db.refresh(reservation)
    return reservation


# ─── IŠTRINTI ─────────────────────────────────────────────────────────────────

@router.delete("/{reservation_id}", status_code=204)
def delete_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Ištrinti rezervaciją"""
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()

    if not reservation:
        raise HTTPException(status_code=404, detail="Rezervacija nerasta")

    # Tikrinimas: tik savininkas arba admin gali trinti
    if not current_user.is_admin and reservation.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Neturite teisių trinti šią rezervaciją")

    db.delete(reservation)
    db.commit()
    return None


# ─── ADMIN: VISI VARTOTOJAI ───────────────────────────────────────────────────

@router.get("/admin/all", response_model=List[ReservationOut])
def admin_get_all(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)  # Tik adminui!
):
    """[ADMIN] Gauti VISAS rezervacijas"""
    return db.query(Reservation).all()
