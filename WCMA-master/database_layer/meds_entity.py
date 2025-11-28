from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database_layer import db


class Medication(db.Model):
    __tablename__ = "medications"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    name: Mapped[str]
    dosage: Mapped[str]
    instructions: Mapped[str] = mapped_column(default="", nullable=True)

    user: Mapped["User"] = relationship(back_populates="medications")

    def __repr__(self):
        return (
            f'{{"id": {self.id}, "user_id": {self.user_id}, '
            f'"name": "{self.name}", "dosage": "{self.dosage}"}}'
        )
