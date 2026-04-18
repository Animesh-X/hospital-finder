"""initial schema

Revision ID: 0001_initial_schema
Revises: None
Create Date: 2026-04-18 12:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


user_role = postgresql.ENUM("PATIENT", "ADMIN", name="user_role", create_type=False)
booking_status = postgresql.ENUM("CONFIRMED", "CANCELLED", name="booking_status", create_type=False)


def upgrade() -> None:
    user_role.create(op.get_bind(), checkfirst=True)
    booking_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "vaccines",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
    )
    op.create_index("ix_vaccines_name", "vaccines", ["name"], unique=True)

    op.create_table(
        "hospitals",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("address", sa.String(length=255), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column("pincode", sa.String(length=20), nullable=False),
        sa.Column("phone", sa.String(length=30), nullable=False),
        sa.Column("admin_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(["admin_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_hospitals_city", "hospitals", ["city"], unique=False)
    op.create_index("ix_hospitals_pincode", "hospitals", ["pincode"], unique=False)

    op.create_table(
        "hospital_vaccines",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("hospital_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vaccine_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("price_per_dose", sa.Numeric(10, 2), nullable=False),
        sa.ForeignKeyConstraint(["hospital_id"], ["hospitals.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["vaccine_id"], ["vaccines.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("hospital_id", "vaccine_id", name="uq_hospital_vaccine"),
    )
    op.create_index("ix_hospital_vaccines_hospital_id", "hospital_vaccines", ["hospital_id"], unique=False)

    op.create_table(
        "slot_capacities",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("hospital_vaccine_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("total_slots", sa.Integer(), nullable=False),
        sa.Column("booked_slots", sa.Integer(), nullable=False, server_default="0"),
        sa.CheckConstraint("booked_slots <= total_slots", name="ck_booked_not_exceed_total"),
        sa.ForeignKeyConstraint(["hospital_vaccine_id"], ["hospital_vaccines.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("hospital_vaccine_id", "date", name="uq_hospital_vaccine_date"),
    )
    op.create_index("ix_slot_capacities_date", "slot_capacities", ["date"], unique=False)

    op.create_table(
        "bookings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("slot_capacity_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("locked_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("status", booking_status, nullable=False),
        sa.Column("booked_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("confirmation_code", sa.String(length=16), nullable=False),
        sa.ForeignKeyConstraint(["slot_capacity_id"], ["slot_capacities.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("confirmation_code"),
    )
    op.create_index(
        "ix_unique_confirmed_user_slot",
        "bookings",
        ["user_id", "slot_capacity_id"],
        unique=True,
        postgresql_where=sa.text("status = 'CONFIRMED'"),
    )


def downgrade() -> None:
    op.drop_index("ix_unique_confirmed_user_slot", table_name="bookings")
    op.drop_table("bookings")
    op.drop_index("ix_slot_capacities_date", table_name="slot_capacities")
    op.drop_table("slot_capacities")
    op.drop_index("ix_hospital_vaccines_hospital_id", table_name="hospital_vaccines")
    op.drop_table("hospital_vaccines")
    op.drop_index("ix_hospitals_pincode", table_name="hospitals")
    op.drop_index("ix_hospitals_city", table_name="hospitals")
    op.drop_table("hospitals")
    op.drop_index("ix_vaccines_name", table_name="vaccines")
    op.drop_table("vaccines")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
    booking_status.drop(op.get_bind(), checkfirst=True)
    user_role.drop(op.get_bind(), checkfirst=True)
