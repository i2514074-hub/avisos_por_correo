import json
import os
import tempfile
from datetime import date, datetime

APPOINTMENTS_FILE = "appointments.json"


def _read():
    if not os.path.exists(APPOINTMENTS_FILE):
        return []
    with open(APPOINTMENTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _write(data):
    tmp = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=os.path.dirname(APPOINTMENTS_FILE) or ".",
        suffix=".tmp",
        delete=False,
    )
    try:
        json.dump(data, tmp, ensure_ascii=False, indent=2)
        tmp.close()
        os.replace(tmp.name, APPOINTMENTS_FILE)
    except:
        os.unlink(tmp.name)
        raise


def add_appointments(rows):
    data = _read()
    existing = {(a["correo"], a["citas_dia"], a["citas_hora"]) for a in data}
    for row in rows:
        key = (row["correo"], row["citas_dia"], row["citas_hora"])
        if key not in existing:
            data.append({**row, "notified": False})
            existing.add(key)
    _write(data)


def get_pending_reminders(max_days=3):
    data = _read()
    today = date.today()
    pending = []
    for a in data:
        if a.get("notified"):
            continue
        try:
            cita_date = datetime.strptime(a["citas_dia"], "%Y-%m-%d").date()
        except (ValueError, KeyError):
            continue
        diff = (cita_date - today).days
        if 0 <= diff <= max_days:
            pending.append(a)
    return pending


def mark_notified(correo, citas_dia, citas_hora):
    data = _read()
    for a in data:
        if a["correo"] == correo and a["citas_dia"] == citas_dia and a["citas_hora"] == citas_hora:
            a["notified"] = True
            break
    _write(data)
