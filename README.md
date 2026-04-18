# Hospital Vaccine Search & Slot Booking

Full-stack vaccine discovery and slot booking platform built with the exact requested stack:

- Frontend: React (Vite) + Tailwind CSS + React Router v6
- Backend: FastAPI
- ORM: SQLAlchemy 2.0 async + `asyncpg`
- Database: PostgreSQL
- Migrations: Alembic
- Auth: JWT with `python-jose` + `passlib[bcrypt]`
- Validation: Pydantic v2
- HTTP Client: Axios

## Features

### Citizen / Patient

- Register and login
- Search hospitals by city, pincode, or hospital name
- Filter by vaccine type and price range
- View day-by-day slot availability
- See vaccine price per hospital
- Book a slot and receive a confirmation code
- View existing bookings
- Modify existing bookings
- Cancel confirmed bookings
- Prevent duplicate confirmed bookings for the same slot

### Hospital / Admin

- Register and login as admin
- Create and update hospital details
- Create vaccine masters
- Map vaccines to a hospital with a locked price per dose
- Set slot capacity across a date range
- View bookings for a selected day
- See today’s bookings summary on the dashboard

## Project Structure

```text
/backend
  /app
    __init__.py
    main.py
    config.py
    database.py
    /models
      user.py
      hospital.py
      vaccine.py
      booking.py
    /schemas
      user.py
      hospital.py
      vaccine.py
      booking.py
    /routers
      auth.py
      hospitals.py
      bookings.py
      admin.py
    /services
      booking_service.py
    /middleware
      auth.py
    /utils
      security.py
  /alembic
  alembic.ini
  seed.py
  requirements.txt

/frontend
  /src
    /components
      Navbar.jsx
      SearchBar.jsx
      HospitalCard.jsx
      AvailabilityGrid.jsx
      BookingRow.jsx
      ProtectedRoute.jsx
    /pages
      Home.jsx
      HospitalDetail.jsx
      BookingConfirmation.jsx
      MyBookings.jsx
      AdminDashboard.jsx
      Login.jsx
      Register.jsx
    /context
      AuthContext.jsx
    /api
      client.js
      auth.js
      hospitals.js
      bookings.js
      admin.js
    App.jsx
    main.jsx
  tailwind.config.js
  vite.config.js
  package.json
```

## Environment

Backend env example: [backend/.env.example](/Users/apple/Desktop/hospital-finder/backend/.env.example:1)

Frontend env example: [frontend/.env.example](/Users/apple/Desktop/hospital-finder/frontend/.env.example:1)

## PostgreSQL Setup

Create the database locally:

```bash
psql -U postgres
```

Then run:

```sql
CREATE USER "user" WITH PASSWORD 'pass';
ALTER USER "user" CREATEDB;
CREATE DATABASE vaccine_booking OWNER "user";
```

If you prefer a different username or password, update `DATABASE_URL` in `backend/.env`.

## Backend Setup

```bash
cd /Users/apple/Desktop/hospital-finder/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

Backend runs at [http://localhost:8000](http://localhost:8000)

Health check:

- [http://localhost:8000/api/health](http://localhost:8000/api/health)

## Frontend Setup

```bash
cd /Users/apple/Desktop/hospital-finder/frontend
npm install
cp .env.example .env
npm run dev
```

Frontend runs at [http://localhost:5173](http://localhost:5173)

## Docker Setup

Run the entire stack with PostgreSQL, backend, and frontend:

```bash
cd /Users/apple/Desktop/hospital-finder
docker compose up --build
```

## Sample Credentials

All seeded users use password:

```text
password123
```

Sample admin accounts:

- `asha.admin@example.com`
- `rohan.admin@example.com`
- `meera.admin@example.com`
- `dev.admin@example.com`

Sample patient accounts:

- `aarav@example.com`
- `isha@example.com`
- `kabir@example.com`
- `neha@example.com`
- `vikram@example.com`
- `riya@example.com`
- `aditya@example.com`
- `pooja@example.com`
- `sanjay@example.com`
- `kiran@example.com`
- `maya@example.com`
- `rahul@example.com`

## API Notes

All API responses follow this shape:

```json
{
  "success": true,
  "message": "Human readable message",
  "data": {}
}
```

Main routes:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/hospitals`
- `GET /api/hospitals/{id}`
- `GET /api/hospitals/{id}/availability`
- `POST /api/bookings`
- `GET /api/bookings/my`
- `PATCH /api/bookings/{id}/modify`
- `PATCH /api/bookings/{id}/cancel`
- `POST /api/admin/hospitals`
- `PUT /api/admin/hospitals/{id}`
- `POST /api/admin/vaccines`
- `GET /api/admin/vaccines`
- `POST /api/admin/hospitals/{id}/vaccines`
- `PUT /api/admin/hospital-vaccines/{id}`
- `POST /api/admin/hospital-vaccines/{id}/slots`
- `GET /api/admin/hospitals/{id}/bookings`
- `GET /api/admin/dashboard/summary`

## Important Files

- FastAPI app: [backend/app/main.py](/Users/apple/Desktop/hospital-finder/backend/app/main.py:1)
- App settings: [backend/app/config.py](/Users/apple/Desktop/hospital-finder/backend/app/config.py:1)
- Async DB setup: [backend/app/database.py](/Users/apple/Desktop/hospital-finder/backend/app/database.py:1)
- Booking transaction logic: [backend/app/services/booking_service.py](/Users/apple/Desktop/hospital-finder/backend/app/services/booking_service.py:1)
- Initial migration: [backend/alembic/versions/0001_initial_schema.py](/Users/apple/Desktop/hospital-finder/backend/alembic/versions/0001_initial_schema.py:1)
- Seed script: [backend/seed.py](/Users/apple/Desktop/hospital-finder/backend/seed.py:1)
- Frontend app shell: [frontend/src/App.jsx](/Users/apple/Desktop/hospital-finder/frontend/src/App.jsx:1)
- Auth context: [frontend/src/context/AuthContext.jsx](/Users/apple/Desktop/hospital-finder/frontend/src/context/AuthContext.jsx:1)
- Project overview: [docs/PROJECT_OVERVIEW.md](/Users/apple/Desktop/hospital-finder/docs/PROJECT_OVERVIEW.md:1)
