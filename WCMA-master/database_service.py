from database_layer import db  # SQLAlchemy-Instanz
from database_layer.user_entity import User, UserRoles, Schedule, Slot  # Models
from database_layer.appointment_entity import Appointment  # falls separat definiert
from datetime import datetime, timedelta
from random import randint
import os

# FHIR-Client (liegt im Projektstamm: fhir_client.py)
from fhir_client import create_practitioner, create_schedule, create_slot


def init(app, populate=True):
    print("Initializing SQLAlchemy instance")
    db.init_app(app)
    print("Create SQLite DB if not exists")
    with app.app_context():
        if not os.path.exists(app.config["SQLITE_FILEPATH"]):
            db.create_all()
            if populate:
                sqlite_populate()
        else:
            print("Database already exists")


# ----------------- Convenience-Queries -----------------

def fetch_user_by_email(email):
    return User.query.filter_by(email=email).first()

def fetch_appointments_by_email(email):
    user = fetch_user_by_email(email)
    if user and user.role == UserRoles.patient:
        return fetch_patients_appointments_by_id(user.id)
    elif user:
        return fetch_gda_appointments_by_id(user.id)

def fetch_patients_appointments_by_id(pid):
    return Appointment.query.filter_by(patient_id=pid).order_by(Appointment.datetime).all()

def fetch_gda_appointments_by_id(gid):
    return Appointment.query.filter_by(provider_id=gid).order_by(Appointment.datetime).all()

def create_appointment(patient_id, gda_id, appt_time, user_notes):
    appt = Appointment(
        patient_id=patient_id,
        provider_id=gda_id,
        datetime=appt_time,
        notes=user_notes
    )
    db.session.add(appt)
    db.session.commit()
    return appt

def fetch_all_gdas():
    return User.query.filter_by(role=UserRoles.gda)

def fetch_all_patients():
    return User.query.filter_by(role=UserRoles.patient)

def generate_random_appointment_datetime():
    base = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)
    return base + timedelta(
        days=randint(-14, 14),
        hours=randint(0, 23),
        minutes=randint(0, 59)
    )


# ----------------- Initialbefüllung + FHIR-Anlage -----------------

def sqlite_populate():
    print("Populating database with staff and patients...")

    # ---- GDA (Ärzte) lokal anlegen ----
    gda_owens   = User("Alexander", "Owens",   "alexander.owens@biomedical.org", UserRoles.gda, "heartpass")
    gda_ingram  = User("Sophia",    "Ingram",  "sophia.ingram@biomedical.org",   UserRoles.gda, "eyepass")
    gda_mckenzie= User("Taylor",    "McKenzie","taylor.mckenzie@biomedical.org", UserRoles.gda, "physiopass")
    gda_bennett = User("Elisa",     "Bennett", "elisa.bennett@biomedical.org",   UserRoles.gda, "brainpass")

    db.session.add_all([gda_owens, gda_ingram, gda_mckenzie, gda_bennett])
    db.session.commit()

    # ---- Patienten lokal anlegen ----
    patients = [
        User("Maria",   "Schneider", "maria.schneider@example.com",  UserRoles.patient, "maria123"),
        User("Felix",   "Müller",    "felix.mueller@example.com",    UserRoles.patient, "felix123"),
        User("Thomas",  "Becker",    "thomas.becker@example.com",    UserRoles.patient, "thomas123"),
        User("Lisa",    "Wagner",    "lisa.wagner@example.com",      UserRoles.patient, "lisa123"),
        User("Max",     "Bauer",     "max.bauer@example.com",        UserRoles.patient, "max123"),
        User("Anna",    "Richter",   "anna.richter@example.com",     UserRoles.patient, "anna123"),
        User("Daniel",  "Weber",     "daniel.weber@example.com",     UserRoles.patient, "daniel123"),
        User("Johannes","Meier",     "johannes.meier@example.com",   UserRoles.patient, "johannes123"),
    ]
    db.session.add_all(patients)
    db.session.commit()

    # ---- Beispiel-Termine (lokal) – optional, bleibt wie gehabt ----
    print("Populating database with random appointments...")
    appointments = [
        Appointment(patient_id=patients[0].id, provider_id=gda_ingram.id,  datetime=generate_random_appointment_datetime(), notes="Cataract check-up"),
        Appointment(patient_id=patients[1].id, provider_id=gda_bennett.id, datetime=generate_random_appointment_datetime(), notes="Neurology consult for blindness"),
        Appointment(patient_id=patients[2].id, provider_id=gda_bennett.id, datetime=generate_random_appointment_datetime(), notes="Post-stroke motor assessment"),
        Appointment(patient_id=patients[3].id, provider_id=gda_bennett.id, datetime=generate_random_appointment_datetime(), notes="Migraine evaluation"),
        Appointment(patient_id=patients[4].id, provider_id=gda_mckenzie.id,datetime=generate_random_appointment_datetime(), notes="ADHD-friendly physiotherapy"),
        Appointment(patient_id=patients[5].id, provider_id=gda_bennett.id, datetime=generate_random_appointment_datetime(), notes="Parkinson’s consultation"),
        Appointment(patient_id=patients[6].id, provider_id=gda_mckenzie.id,datetime=generate_random_appointment_datetime(), notes="ACL rehab session"),
        Appointment(patient_id=patients[7].id, provider_id=gda_bennett.id, datetime=generate_random_appointment_datetime(), notes="TBI follow-up"),
    ]
    db.session.add_all(appointments)
    db.session.commit()

    # ----------------- NEU: FHIR-Ressourcen anlegen -----------------
    print("Creating FHIR Practitioners...")

    gdas = [gda_owens, gda_ingram, gda_mckenzie, gda_bennett]

    # Practitioner pro Arzt im FHIR-Server
    for g in gdas:
        try:
            pid = create_practitioner(
                given=g.first_name,
                family=g.last_name,
                email=g.email,
                city="Wien",
                country="AT"
            )
            g.fhir_practitioner_id = pid
            print("FHIR Practitioner created:", g.email, pid)
        except Exception as e:
            print("FHIR Practitioner error for", g.email, e)
    db.session.commit()

    # Schedule pro Arzt (lokal + FHIR)
    print("Creating Schedules...")
    schedules = []
    for g in gdas:
        s = Schedule(provider_id=g.id, title=f"Schedule for {g.last_name}")
        try:
            if g.fhir_practitioner_id:
                s.fhir_schedule_id = create_schedule(g.fhir_practitioner_id, service_text="Consultation")
                print("FHIR Schedule created:", g.email, s.fhir_schedule_id)
        except Exception as e:
            print("FHIR Schedule error for", g.email, e)
        schedules.append(s)

    db.session.add_all(schedules)
    db.session.commit()

    # Slots je Schedule (nächste 5 Tage, 09:00 & 14:00, 30 Min)
    print("Creating Slots...")
    def iso(dt): return dt.isoformat()

    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    created_slots = []

    for s in schedules:
        for d in range(0, 5):
            day = now + timedelta(days=d)
            for hour in (9, 14):
                start = day.replace(hour=hour)
                end = start + timedelta(minutes=30)

                slot = Slot(schedule_id=s.id, start=start, end=end, status="free")

                try:
                    if s.fhir_schedule_id:
                        slot.fhir_slot_id = create_slot(s.fhir_schedule_id, iso(start), iso(end), "free")
                        print("FHIR Slot created:", slot.fhir_slot_id)
                except Exception as e:
                    print("FHIR Slot error for schedule", s.id, e)

                created_slots.append(slot)

    db.session.add_all(created_slots)
    db.session.commit()

    print("Local storage created & populated with sample data + FHIR linkage.")
