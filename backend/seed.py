import asyncio
import random
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import delete, select

from app.database import AsyncSessionLocal
from app.models import Booking, BookingStatus, Hospital, HospitalVaccine, SlotCapacity, User, UserRole, Vaccine
from app.utils.security import hash_password


ADMIN_USERS = [
    {"name": "Asha Admin", "email": "asha.admin@example.com"},
    {"name": "Rohan Admin", "email": "rohan.admin@example.com"},
]

PATIENT_USERS = [
    {"name": "Aarav Sharma", "email": "aarav@example.com"},
    {"name": "Isha Gupta", "email": "isha@example.com"},
    {"name": "Kabir Mehta", "email": "kabir@example.com"},
    {"name": "Neha Rao", "email": "neha@example.com"},
    {"name": "Vikram Patel", "email": "vikram@example.com"},
]

HOSPITALS = [
    {
        "name": "CityCare General Hospital",
        "address": "12 Residency Road",
        "city": "Bengaluru",
        "pincode": "560001",
        "phone": "9876500001",
    },
    {
        "name": "Green Valley Medical Centre",
        "address": "88 JP Nagar 6th Phase",
        "city": "Bengaluru",
        "pincode": "560078",
        "phone": "9876500002",
    },
    {
        "name": "Sunrise Community Hospital",
        "address": "4 Temple Road",
        "city": "Mysuru",
        "pincode": "570001",
        "phone": "9876500003",
    },
    {
        "name": "Harbor Health Clinic",
        "address": "22 Beach Avenue",
        "city": "Chennai",
        "pincode": "600001",
        "phone": "9876500004",
    },
    {
        "name": "Metro Lifeline Hospital",
        "address": "14 Ring Road",
        "city": "Hyderabad",
        "pincode": "500001",
        "phone": "9876500005",
    },
]

VACCINES = [
    {"name": "Covishield", "description": "Viral vector vaccine"},
    {"name": "Covaxin", "description": "Inactivated virus vaccine"},
    {"name": "Pfizer", "description": "mRNA vaccine"},
    {"name": "Moderna", "description": "mRNA vaccine"},
]


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        await session.execute(delete(Booking))
        await session.execute(delete(SlotCapacity))
        await session.execute(delete(HospitalVaccine))
        await session.execute(delete(Hospital))
        await session.execute(delete(Vaccine))
        await session.execute(delete(User))
        await session.commit()

        admins = []
        for entry in ADMIN_USERS:
            user = User(
                name=entry["name"],
                email=entry["email"],
                password_hash=hash_password("password123"),
                role=UserRole.ADMIN,
            )
            session.add(user)
            admins.append(user)

        patients = []
        for entry in PATIENT_USERS:
            user = User(
                name=entry["name"],
                email=entry["email"],
                password_hash=hash_password("password123"),
                role=UserRole.PATIENT,
            )
            session.add(user)
            patients.append(user)

        await session.flush()

        vaccines = []
        for entry in VACCINES:
            vaccine = Vaccine(**entry)
            session.add(vaccine)
            vaccines.append(vaccine)

        await session.flush()

        hospitals = []
        for index, entry in enumerate(HOSPITALS):
            hospital = Hospital(**entry, admin_id=admins[index % len(admins)].id)
            session.add(hospital)
            hospitals.append(hospital)

        await session.flush()

        hospital_vaccines = []
        price_map = [Decimal("399.00"), Decimal("499.00"), Decimal("699.00"), Decimal("899.00")]
        for hospital_index, hospital in enumerate(hospitals):
            for vaccine_index, vaccine in enumerate(vaccines):
                price = price_map[(hospital_index + vaccine_index) % len(price_map)] + Decimal(hospital_index * 20)
                hospital_vaccine = HospitalVaccine(
                    hospital_id=hospital.id,
                    vaccine_id=vaccine.id,
                    price_per_dose=price,
                )
                session.add(hospital_vaccine)
                hospital_vaccines.append(hospital_vaccine)

        await session.flush()

        slot_capacities = []
        start = date.today()
        for hospital_vaccine in hospital_vaccines:
            for offset in range(7):
                total_slots = random.randint(10, 20)
                booked_slots = random.randint(0, min(5, total_slots))
                slot = SlotCapacity(
                    hospital_vaccine_id=hospital_vaccine.id,
                    hospital_vaccine=hospital_vaccine,
                    date=start + timedelta(days=offset),
                    total_slots=total_slots,
                    booked_slots=booked_slots,
                )
                session.add(slot)
                slot_capacities.append(slot)

        await session.flush()

        sample_slots = slot_capacities[:5]
        for patient, slot in zip(patients, sample_slots, strict=False):
            booking = Booking(
                user_id=patient.id,
                slot_capacity_id=slot.id,
                locked_price=slot.hospital_vaccine.price_per_dose,
                status=BookingStatus.CONFIRMED,
                booked_at=datetime.now(timezone.utc),
                confirmation_code=uuid.uuid4().hex[:8].upper(),
            )
            slot.booked_slots = min(slot.booked_slots + 1, slot.total_slots)
            session.add(booking)

        await session.commit()
        print("Seed data inserted successfully.")


if __name__ == "__main__":
    asyncio.run(seed())
