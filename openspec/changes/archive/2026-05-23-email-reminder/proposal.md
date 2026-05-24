## Why

After uploading appointment data via the Excel endpoint, there is no mechanism to remind patients of upcoming appointments. Adding an automated email reminder 3 days before the appointment date reduces no-shows and improves patient attendance.

## What Changes

- Add a background scheduler that runs daily and checks all uploaded appointments against today's date
- For appointments exactly 3 days ahead, send a reminder email to the patient's `correo`
- Integrate with Gmail API using OAuth 2.0 (credentials.json already exists)
- Store appointments in memory or a simple JSON file for persistence between restarts
- Add a new `appointments` module for managing appointment data

## Capabilities

### New Capabilities

- `email-reminder`: Background job that scans stored appointments and sends Gmail API reminders 3 days before `citas_dia`

### Modified Capabilities

- `upload-excel`: After validation, store valid rows persistently so the reminder system can access them later

## Impact

- `main.py` — add scheduler initialization on startup
- New file `appointments.py` — in-memory store with JSON persistence for appointments
- New file `email_service.py` — Gmail API client using OAuth 2.0
- New file `reminder.py` — scheduled job logic (check dates, trigger emails)
- `pyproject.toml` — add `google-auth`, `google-auth-oauthlib`, `google-api-python-client`, `schedule` or `APScheduler`
- `credentials.json` — existing OAuth client ID (reused)
- Token storage — `token.json` generated after first OAuth consent
