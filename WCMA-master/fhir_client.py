import os
import requests

FHIR_BASE = os.getenv("FHIR_BASE")
FHIR_TOKEN = os.getenv("FHIR_TOKEN", "")

def _headers():
    h = {"Content-Type": "application/fhir+json"}
    if FHIR_TOKEN:
        h["Authorization"] = f"Bearer {FHIR_TOKEN}"
    return h

def create_practitioner(given, family, email=None, city=None, country=None):
    body = {
        "resourceType": "Practitioner",
        "active": True,
        "name": [{"use": "official", "family": family, "given": [given]}]
    }
    if email:
        body["telecom"] = [{"system": "email", "value": email}]
    if city or country:
        body["address"] = [{"use": "work", "city": city or "", "country": country or ""}]

    r = requests.post(f"{FHIR_BASE}/Practitioner", json=body, headers=_headers(), timeout=20)
    r.raise_for_status()
    loc = r.headers.get("Location", "")
    if "/Practitioner/" in loc:
        return loc.split("/")[-3] if "/_history/" in loc else loc.rsplit("/", 1)[-1]
    return r.json().get("id")

def create_schedule(practitioner_id, service_text=None):
    body = {
        "resourceType": "Schedule",
        "active": True,
        "actor": [{"reference": f"Practitioner/{practitioner_id}"}]
    }
    if service_text:
        body["serviceType"] = [{"text": service_text}]

    r = requests.post(f"{FHIR_BASE}/Schedule", json=body, headers=_headers(), timeout=20)
    r.raise_for_status()
    loc = r.headers.get("Location", "")
    if "/Schedule/" in loc:
        return loc.split("/")[-3] if "/_history/" in loc else loc.rsplit("/", 1)[-1]
    return r.json().get("id")

def create_slot(schedule_id, start_iso, end_iso, status="free"):
    body = {
        "resourceType": "Slot",
        "schedule": {"reference": f"Schedule/{schedule_id}"},
        "status": status,
        "start": start_iso,
        "end": end_iso
    }
    r = requests.post(f"{FHIR_BASE}/Slot", json=body, headers=_headers(), timeout=20)
    r.raise_for_status()
    loc = r.headers.get("Location", "")
    if "/Slot/" in loc:
        return loc.split("/")[-3] if "/_history/" in loc else loc.rsplit("/", 1)[-1]
    return r.json().get("id")
