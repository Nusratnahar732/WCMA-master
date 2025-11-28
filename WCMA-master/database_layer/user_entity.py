import enum
import scrypt
from datetime import datetime
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database_layer import db


class UserRoles(enum.Enum):
    admin = 0
    gda = 1
    patient = 2


class User(db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str]
    last_name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str]
    role: Mapped[UserRoles] = mapped_column(db.Enum(UserRoles, native_enum=False))

    # FHIR-Verknüpfung (Practitioner-ID für Ärzt:innen)
    fhir_practitioner_id: Mapped[str | None] = mapped_column(nullable=True)

    # Beziehungen
    appointments_as_patient: Mapped[list["Appointment"]] = relationship(
        back_populates="patient",
        foreign_keys="Appointment.patient_id",
        cascade="all, delete-orphan"
    )
    appointments_as_provider: Mapped[list["Appointment"]] = relationship(
        back_populates="provider",
        foreign_keys="Appointment.provider_id",
        cascade="all, delete-orphan"
    )
    medications: Mapped[list["Medication"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    # NEU: Arbeitszeiten eines Arztes
    schedules: Mapped[list["Schedule"]] = relationship(
        back_populates="provider",
        cascade="all, delete-orphan",
        lazy=True
    )

    def __init__(self, first_name, last_name, email, role, user_password):
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.role = role
        self.set_password(user_password)

    def set_password(self, user_password, maxtime=0.5, datalength=64):
        self.password = user_password

    def verify_password(self, guess):
        return self.password == guess

    def __repr__(self):
        return (f'{{"id": {self.id}, "first_name": "{self.first_name}", '
                f'"last_name": "{self.last_name}", "role": "{self.role.name}"}}')


# --------- NEU: Schedule + Slot ---------------------------------------------

class Schedule(db.Model):
    __tablename__ = "schedules"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    # FHIR-Verknüpfung (Schedule-ID)
    fhir_schedule_id: Mapped[str | None] = mapped_column(nullable=True)

    title: Mapped[str | None] = mapped_column(nullable=True)

    # Beziehungen
    provider: Mapped["User"] = relationship(back_populates="schedules")
    slots: Mapped[list["Slot"]] = relationship(
        back_populates="schedule",
        cascade="all, delete-orphan",
        lazy=True
    )


class Slot(db.Model):
    __tablename__ = "slots"

    id: Mapped[int] = mapped_column(primary_key=True)
    schedule_id: Mapped[int] = mapped_column(ForeignKey("schedules.id"), nullable=False)

    # FHIR-Verknüpfung (Slot-ID)
    fhir_slot_id: Mapped[str | None] = mapped_column(nullable=True)

    start: Mapped[datetime] = mapped_column(nullable=False)
    end: Mapped[datetime] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(default="free")  # free | busy

    schedule: Mapped["Schedule"] = relationship(back_populates="slots")
