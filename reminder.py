import schedule
import threading
import time
from datetime import date, datetime

from appointments import get_pending_reminders, mark_notified
from email_service import get_gmail_service, send_reminder_email

_service = None
_lock = threading.Lock()


def check_and_send_reminders():
    global _service
    pending = get_pending_reminders(max_days=3)
    if not pending:
        return 0

    enviados = 0
    with _lock:
        if _service is None:
            try:
                _service = get_gmail_service()
            except Exception as e:
                print(f"[reminder] Error autenticando Gmail: {e}")
                return 0

        for appt in pending:
            try:
                send_reminder_email(_service, appt)
                mark_notified(appt["correo"], appt["citas_dia"], appt["citas_hora"])
                print(f"[reminder] Correo enviado a {appt['correo']} para cita {appt['citas_dia']} {appt['citas_hora']}")
                enviados += 1
            except Exception as e:
                print(f"[reminder] Error enviando a {appt['correo']}: {e}")

    return enviados


def start_scheduler():
    schedule.every(6).hours.do(check_and_send_reminders)

    def run():
        while True:
            schedule.run_pending()
            time.sleep(10)

    t = threading.Thread(target=run, daemon=True)
    t.start()
