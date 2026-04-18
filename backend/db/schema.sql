CREATE TYPE user_role AS ENUM ('PATIENT', 'ADMIN');
CREATE TYPE booking_status AS ENUM ('CONFIRMED', 'CANCELLED');

CREATE TABLE users (
  id UUID PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role user_role NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE hospitals (
  id UUID PRIMARY KEY,
  name VARCHAR(160) NOT NULL,
  address VARCHAR(255) NOT NULL,
  city VARCHAR(100) NOT NULL,
  pincode VARCHAR(20) NOT NULL,
  phone VARCHAR(30) NOT NULL,
  admin_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE vaccines (
  id UUID PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  description VARCHAR(500)
);

CREATE TABLE hospital_vaccines (
  id UUID PRIMARY KEY,
  hospital_id UUID NOT NULL REFERENCES hospitals(id) ON DELETE CASCADE,
  vaccine_id UUID NOT NULL REFERENCES vaccines(id) ON DELETE CASCADE,
  price_per_dose NUMERIC(10,2) NOT NULL,
  CONSTRAINT uq_hospital_vaccine UNIQUE (hospital_id, vaccine_id)
);

CREATE TABLE slot_capacities (
  id UUID PRIMARY KEY,
  hospital_vaccine_id UUID NOT NULL REFERENCES hospital_vaccines(id) ON DELETE CASCADE,
  date DATE NOT NULL,
  total_slots INTEGER NOT NULL,
  booked_slots INTEGER NOT NULL DEFAULT 0,
  CONSTRAINT ck_booked_not_exceed_total CHECK (booked_slots <= total_slots),
  CONSTRAINT uq_hospital_vaccine_date UNIQUE (hospital_vaccine_id, date)
);

CREATE TABLE bookings (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  slot_capacity_id UUID NOT NULL REFERENCES slot_capacities(id) ON DELETE CASCADE,
  locked_price NUMERIC(10,2) NOT NULL,
  status booking_status NOT NULL,
  booked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
  confirmation_code VARCHAR(16) NOT NULL UNIQUE
);

CREATE INDEX ix_hospitals_city ON hospitals(city);
CREATE INDEX ix_hospitals_pincode ON hospitals(pincode);
CREATE INDEX ix_hospital_vaccines_hospital_id ON hospital_vaccines(hospital_id);
CREATE INDEX ix_slot_capacities_date ON slot_capacities(date);
CREATE UNIQUE INDEX ix_unique_confirmed_user_slot ON bookings(user_id, slot_capacity_id) WHERE status = 'CONFIRMED';
