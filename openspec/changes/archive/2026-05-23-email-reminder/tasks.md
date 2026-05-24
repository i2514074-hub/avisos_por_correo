## 1. Setup

- [x] 1.1 Add Google dependencies via `uv add google-auth google-auth-oauthlib google-api-python-client`
- [x] 1.2 Add `schedule` library via `uv add schedule`

## 2. Appointments persistence

- [x] 2.1 Create `appointments.py` with JSON file read/write and atomic save
- [x] 2.2 Implement `add_appointments(rows)` to append valid rows with `notified: false`
- [x] 2.3 Implement `get_pending_reminders(max_days=3)` to find unnotified appointments with `0 <= diff <= max_days`
- [x] 2.4 Implement `mark_notified(correo, citas_dia, citas_hora)` to update flag after email sent using composite key

## 3. Gmail API integration

- [x] 3.1 Create `email_service.py` with OAuth 2.0 flow (credentials.json → token.json)
- [x] 3.2 Implement `get_gmail_service()` to authenticate and build Gmail API client
- [x] 3.3 Implement `send_reminder_email(service, appointment)` that composes and sends the email
- [x] 3.4 Create email HTML template with appointment details

## 4. Scheduler integration

- [x] 4.1 Create `reminder.py` with function `check_and_send_reminders()`
- [x] 4.2 Integrate scheduler into `main.py` using FastAPI lifespan + threading + `schedule`
- [x] 5.1 In `upload_excel`, call `appointments.add_appointments(valid_rows)` before returning response

## 6. Verify

- [x] 6.1 Run OAuth consent flow and verify `token.json` is created
- [x] 6.2 Upload a test Excel with an appointment date 3 days ahead
- [x] 6.3 Run the reminder check manually and verify email is sent
