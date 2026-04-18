# Project Overview

## What This Project Does

Hospital Finder helps citizens discover hospitals offering a specific vaccine, compare prices, inspect day-by-day slot capacity, and book without overbooking. It also gives hospital admins a single workflow to manage hospitals, vaccine pricing, daily capacity, and bookings.

## Who Uses It

### Patient

- Registers and logs in
- Searches hospitals by city, pincode, or hospital name
- Filters by vaccine type and price range
- Views availability for upcoming dates
- Creates, modifies, and cancels bookings

### Admin

- Registers and logs in with admin role
- Creates hospitals linked to their account
- Defines vaccine masters and hospital-specific pricing
- Sets date-based slot capacities
- Reviews bookings for a selected day
- Monitors today’s booking summary

## Core Functionality

- JWT authentication and role-based access control
- Async FastAPI backend with domain routers
- Async SQLAlchemy transaction handling with row locking
- PostgreSQL storage with Alembic migrations
- Tailwind-powered responsive React UI
- Axios API layer with bearer token interceptor
- Auth context persisted in local storage
- Booking confirmation codes and locked pricing

## Key Business Rules

- `booked_slots` never exceeds `total_slots`
- Slot booking uses `SELECT ... FOR UPDATE` inside a transaction
- Duplicate confirmed bookings for the same user and slot are blocked
- Cancelled bookings free one slot back into capacity
- Locked price is copied into the booking at booking time
- Confirmation codes are unique and short enough for demo readability

## Backend Domains

- `auth`
  - register and login
- `hospitals`
  - search, filtering, detail, availability
- `bookings`
  - create, modify, cancel, list my bookings
- `admin`
  - hospitals, vaccines, slots, daily bookings, dashboard summary

## Frontend Flows

- Home page for search and filter
- Hospital detail page for availability and booking
- Booking confirmation page after success
- My bookings page for modify and cancel actions
- Admin dashboard for hospital and inventory operations
- Login and register pages with role selection

## Seeded Data

The seed script creates:

- 2 admin users
- 5 patient users
- 5 hospitals
- 4 vaccine types
- Hospital-vaccine price mappings
- 7 days of slot capacities per hospital-vaccine pair
- 5 sample bookings

## Demo Narrative

1. Log in as a patient and search for a vaccine in a city.
2. Open a hospital, show day-by-day availability, and book a slot.
3. Show the confirmation page with the code and locked price.
4. Open My Bookings and modify or cancel a booking.
5. Log in as an admin and show the dashboard summary.
6. Create or update a hospital vaccine price and set capacities.
7. Open the day bookings view to show operational visibility.
