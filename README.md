# Rezervacijų valdymo sistema — Egzamino šablonas

## Projekto struktūra

```
rezervacijos/
├── main.py                        # Pagrindinis failas, app paleidimas
├── database.py                    # DB konfigūracija ir sesija
├── auth.py                        # JWT, slaptažodžiai, priklausomybės
├── requirements.txt               # Reikalingi paketai
├── models/
│   └── models.py                  # DB lentelės (User, Reservation)
├── schemas/
│   └── schemas.py                 # Pydantic schemos (validavimas)
├── routers/
│   ├── auth_router.py             # /auth/register, /auth/login, /auth/me
│   └── reservations_router.py    # /reservations/ CRUD
└── tests/
    └── test_main.py               # Testavimo scenarijai
```

## Paleidimas

```bash
# 1. Sukurti virtualią aplinką
python -m venv .venv

# 2. Aktyvuoti
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3. Įdiegti paketus
pip install -r requirements.txt

# 4. Paleisti serverį
uvicorn main:app --reload

# 5. Atidaryti naršyklėje
# http://localhost:8000/docs  ← interaktyvi dokumentacija (Swagger)
```

## Testų paleidimas

```bash
pytest tests/ -v
```

## API Endpoints

| Metodas | URL | Aprašas | Autentifikacija |
|---------|-----|---------|----------------|
| POST | /auth/register | Registracija | Ne |
| POST | /auth/login | Prisijungimas → token'as | Ne |
| GET | /auth/me | Mano profilis | Taip |
| GET | /reservations/ | Rezervacijų sąrašas | Taip |
| POST | /reservations/ | Sukurti rezervaciją | Taip |
| GET | /reservations/{id} | Viena rezervacija | Taip |
| PUT | /reservations/{id} | Redaguoti | Taip |
| DELETE | /reservations/{id} | Ištrinti | Taip |
| GET | /reservations/admin/all | Visos rezervacijos | Tik admin |

## Filtravimo parametrai (GET /reservations/)

```
?search=odonto          ← paieška pagal pavadinimą
?status=active          ← filtruoti pagal statusą
?date=2024-12-31        ← filtruoti pagal datą
?sort_by=date&order=desc ← rūšiavimas
?page=1&page_size=10    ← puslapiavimas
```

## Kaip veikia autentifikacija (JWT)

1. Vartotojas siunčia `POST /auth/login` su username ir password
2. Sistema patikrina slaptažodį su bcrypt
3. Jei teisingas — grąžinamas JWT token'as
4. Kiekvienas sekantis request'as siunčia token'ą `Authorization: Bearer <token>` antraštėje
5. Sistema iššifruoja token'ą ir nustato kas prisijungęs

## Rolės

- **Paprastas vartotojas** — mato ir valdo tik savo rezervacijas
- **Administratorius** — mato ir valdo visų vartotojų rezervacijas

## Duomenų bazės lentelės

**users**: id, username, email, hashed_password, is_admin  
**reservations**: id, title, description, date, time, status, owner_id
