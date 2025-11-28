from datetime import datetime
from sqlalchemy import ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database_layer import db


class Appointment(db.Model):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True)

    patient_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    provider_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    datetime: Mapped[datetime] = mapped_column(DateTime)
    notes: Mapped[str] = mapped_column(default="", nullable=True)

    # Optional relationships
    patient: Mapped["User"] = relationship(back_populates="appointments_as_patient", foreign_keys=[patient_id])
    provider: Mapped["User"] = relationship(back_populates="appointments_as_provider", foreign_keys=[provider_id])

    def __repr__(self):
        return (
            f'{{"id": {self.id}, "patient_id": {self.patient_id}, '
            f'"provider_id": {self.provider_id}, "datetime": "{self.datetime}"}}'
        )
