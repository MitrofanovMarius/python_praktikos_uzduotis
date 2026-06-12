# models/models.py - Duomenų bazės lentelių struktūra

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class User(Base):
    """Vartotojų lentelė"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False)

    # Ryšys: vartotojas gali turėti daug rezervacijų
    reservations = relationship("Reservation", back_populates="owner")


class Reservation(Base):
    """Rezervacijų lentelė"""
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, default="")
    date = Column(String, nullable=False)       # Formatas: "2024-12-31"
    time = Column(String, nullable=False)       # Formatas: "14:00"
    status = Column(String, default="active")  # active / cancelled
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Ryšys: rezervacija priklauso vartotojui
    owner = relationship("User", back_populates="reservations")
