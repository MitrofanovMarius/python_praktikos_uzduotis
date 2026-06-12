# tests/test_main.py - Testavimo scenarijai

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Nustatome kelią, kad importai veiktų
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from database import Base, engine, SessionLocal
from models.models import User
from auth import hash_password

# Testų klientas
client = TestClient(app)


# ─── PARUOŠIMAS ───────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def setup_database():
    """Prieš kiekvieną testą - sukuriame švarią DB"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def create_test_user(username="testas", password="slaptazodis123", is_admin=False):
    """Pagalbinė funkcija - sukurti vartotoją testams"""
    db = SessionLocal()
    user = User(
        username=username,
        email=f"{username}@test.lt",
        hashed_password=hash_password(password),
        is_admin=is_admin
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    return user


def get_token(username="testas", password="slaptazodis123"):
    """Pagalbinė funkcija - gauti JWT token'ą"""
    response = client.post("/auth/login", json={
        "username": username,
        "password": password,
        "email": f"{username}@test.lt"
    })
    return response.json()["access_token"]


# ─── AUTENTIFIKACIJOS TESTAI ──────────────────────────────────────────────────

def test_register_success():
    """Testas: sėkminga registracija"""
    response = client.post("/auth/register", json={
        "username": "naujas",
        "email": "naujas@test.lt",
        "password": "slaptazodis123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "naujas"
    assert "hashed_password" not in data  # Slaptažodis neturi būti grąžinamas


def test_register_duplicate_username():
    """Testas: registracija su jau egzistuojančiu vardu"""
    create_test_user()
    response = client.post("/auth/register", json={
        "username": "testas",
        "email": "kitas@test.lt",
        "password": "slaptazodis123"
    })
    assert response.status_code == 400


def test_login_success():
    """Testas: sėkmingas prisijungimas"""
    create_test_user()
    response = client.post("/auth/login", json={
        "username": "testas",
        "password": "slaptazodis123",
        "email": "testas@test.lt"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password():
    """Testas: prisijungimas su neteisingų slaptažodžiu"""
    create_test_user()
    response = client.post("/auth/login", json={
        "username": "testas",
        "password": "neteisingas",
        "email": "testas@test.lt"
    })
    assert response.status_code == 401


# ─── REZERVACIJŲ TESTAI ───────────────────────────────────────────────────────

def test_create_reservation():
    """Testas: sukurti rezervaciją"""
    create_test_user()
    token = get_token()

    response = client.post("/reservations/", json={
        "title": "Susitikimas",
        "description": "Svarbus susitikimas",
        "date": "2024-12-31",
        "time": "14:00"
    }, headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Susitikimas"
    assert data["status"] == "active"


def test_get_reservations_list():
    """Testas: gauti rezervacijų sąrašą"""
    create_test_user()
    token = get_token()

    # Sukuriame rezervaciją
    client.post("/reservations/", json={
        "title": "Testas",
        "date": "2024-12-31",
        "time": "10:00"
    }, headers={"Authorization": f"Bearer {token}"})

    # Gauname sąrašą
    response = client.get("/reservations/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_reservations():
    """Testas: paieška pagal pavadinimą"""
    create_test_user()
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Sukuriame dvi rezervacijas
    client.post("/reservations/", json={"title": "Odontologas", "date": "2024-12-01", "time": "09:00"}, headers=headers)
    client.post("/reservations/", json={"title": "Susitikimas", "date": "2024-12-02", "time": "10:00"}, headers=headers)

    # Ieškome pagal raktažodį
    response = client.get("/reservations/?search=Odonto", headers=headers)
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["title"] == "Odontologas"


def test_update_reservation():
    """Testas: redaguoti rezervaciją"""
    create_test_user()
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Sukuriame
    create_resp = client.post("/reservations/", json={
        "title": "Senas pavadinimas", "date": "2024-12-31", "time": "10:00"
    }, headers=headers)
    reservation_id = create_resp.json()["id"]

    # Redaguojame
    response = client.put(f"/reservations/{reservation_id}", json={
        "title": "Naujas pavadinimas"
    }, headers=headers)

    assert response.status_code == 200
    assert response.json()["title"] == "Naujas pavadinimas"


def test_delete_reservation():
    """Testas: ištrinti rezervaciją"""
    create_test_user()
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Sukuriame
    create_resp = client.post("/reservations/", json={
        "title": "Trinti", "date": "2024-12-31", "time": "10:00"
    }, headers=headers)
    reservation_id = create_resp.json()["id"]

    # Triname
    response = client.delete(f"/reservations/{reservation_id}", headers=headers)
    assert response.status_code == 204

    # Tikriname ar dingęs
    get_resp = client.get(f"/reservations/{reservation_id}", headers=headers)
    assert get_resp.status_code == 404


def test_authorization_other_user_reservation():
    """Testas: vartotojas negali pasiekti kito vartotojo rezervacijos"""
    create_test_user(username="user1")
    create_test_user(username="user2")

    token1 = get_token(username="user1")
    token2 = get_token(username="user2")

    # User1 sukuria rezervaciją
    create_resp = client.post("/reservations/", json={
        "title": "User1 rezervacija", "date": "2024-12-31", "time": "10:00"
    }, headers={"Authorization": f"Bearer {token1}"})
    reservation_id = create_resp.json()["id"]

    # User2 bando pasiekti - turi gauti 403
    response = client.get(f"/reservations/{reservation_id}",
                          headers={"Authorization": f"Bearer {token2}"})
    assert response.status_code == 403


def test_pagination():
    """Testas: puslapiavimas"""
    create_test_user()
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Sukuriame 5 rezervacijas
    for i in range(5):
        client.post("/reservations/", json={
            "title": f"Rezervacija {i}", "date": "2024-12-31", "time": "10:00"
        }, headers=headers)

    # Gauname tik 2 pirmojo puslapio
    response = client.get("/reservations/?page=1&page_size=2", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) == 2
