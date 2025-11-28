from flask import Flask, render_template, request, redirect, url_for, abort, session
from werkzeug.exceptions import HTTPException
from datetime import datetime
import os

# Services & DB-Modelle
import database_service as ds
from database_layer.db_instance import db
from database_layer.user_entity import User, UserRoles
from database_layer.appointment_entity import Appointment

# -----------------------------------
# App & DB-Setup
# -----------------------------------
BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "local_storage.db")
DB_URI = f"sqlite:///{DB_PATH}"

app = Flask(__name__)
app.config["SQLITE_FILEPATH"] = DB_PATH
app.config["SQLALCHEMY_DATABASE_URI"] = DB_URI
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Session-Key (für Login-Status)
app.secret_key = "change-me-in-prod"

# DB initialisieren / Seed-Daten anlegen
ds.init(app)


# Optional: Zugriff auf User-Seite nur mit Login
@app.before_request
def protect_user_pages():
    # bookings-Route absichern
    if request.endpoint == "bookings":
        if "user_email" not in session:
            return redirect(url_for("landing_page"))


# -----------------------------------
# Routes
# -----------------------------------
@app.route("/")
def landing_page():
    return render_template("index.html")


@app.route("/help")
def help_page():
    return render_template("help.html")


@app.route("/confirmation")
def confirmation():
    return render_template("hello_world.html")


@app.route("/<username>", methods=["GET", "POST"])
def bookings(username):
    # nur eigener Bereich zugelassen
    if session.get("user_email") != username:
        return redirect(url_for("landing_page"))

    user = ds.fetch_user_by_email(username)
    if not user:
        abort(401, description="Unknown or Invalid User!")

    if request.method == "GET":
        appointments = ds.fetch_appointments_by_email(username)
        gdas = ds.fetch_all_gdas()
        patients = ds.fetch_all_patients()
        return render_template(
            "booking.html",
            user=user,
            appointments=appointments,
            UserRoles=UserRoles,
            patients=patients,
            gdas=gdas,
        )

    # POST (löschen oder neu anlegen)
    delete_appt_id = request.form.get("delete_appt_id")
    if delete_appt_id:
        appt = Appointment.query.get(int(delete_appt_id))
        if appt:
            db.session.delete(appt)
            db.session.commit()
        return redirect(url_for("bookings", username=username))

    try:
        # Datum/Zeit – Zeit kann leer sein, dann Backend-Fallback 09:00
        date_str = request.form["appointment_date"]           # "YYYY-MM-DD"
        time_str = request.form.get("appointment_time") or "" # kann leer sein
        if not time_str.strip():
            time_str = "09:00"  # Fallback, weil kein sichtbares Zeitfeld

        appt_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")

        # Provider/Patient Lookup
        if user.role == UserRoles.patient:
            provider_email = request.form["gda"]
            provider = ds.fetch_user_by_email(provider_email)
            if not provider:
                raise ValueError("Provider not found")
            ds.create_appointment(user.id, provider.id, appt_datetime, request.form.get("notes", ""))

        elif user.role == UserRoles.gda:
            patient_email = request.form["patient"]
            patient = ds.fetch_user_by_email(patient_email)
            if not patient:
                raise ValueError("Patient not found")
            ds.create_appointment(patient.id, user.id, appt_datetime, request.form.get("notes", ""))

        return redirect(url_for("bookings", username=username))

    except Exception as e:
        abort(500, f"Booking failed: {str(e)}")


@app.route("/new_user", methods=["POST"])
def add_user():
    try:
        first_name = request.form.get("first_name")
        last_name = request.form.get("last_name")
        email = request.form.get("email")
        password = request.form.get("password")

        if not all([first_name, last_name, email, password]):
            abort(400, description="Missing required fields")

        # nur Patienten anlegen
        role = UserRoles.patient

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            abort(400, description="User with this email already exists")

        new_user = User(first_name, last_name, email, role, password)
        db.session.add(new_user)
        db.session.commit()

        # direkt einloggen
        session["user_email"] = email
        session["user_role"] = role.name
        return redirect(url_for("bookings", username=email))

    except Exception as e:
        abort(500, description=f"Failed to create user: {str(e)}")


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")
    user = ds.fetch_user_by_email(email)

    if user and user.password == password:
        session["user_email"] = email
        session["user_role"] = user.role.name
        return redirect(url_for("bookings", username=email))
    else:
        abort(401, description="Invalid login data!")


@app.route("/logout")
def logout():
    session.pop("user_email", None)
    session.pop("user_role", None)
    return redirect(url_for("landing_page"))


# Fehlerseiten
@app.errorhandler(HTTPException)
def handle_http_exception(e):
    return (
        render_template(
            "error.html",
            status_code=e.code,
            message=e.description or e.name,
            status_text=e.name,
        ),
        e.code,
    )


if __name__ == "__main__":
    print("USING DB:", DB_PATH)
    app.run(host="0.0.0.0", debug=True)
