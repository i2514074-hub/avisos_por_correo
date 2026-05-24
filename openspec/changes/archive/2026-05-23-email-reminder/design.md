## Context

The current app handles Excel upload and validation, returning valid rows in the response. Those rows are not persisted anywhere, so reminders cannot be sent after the response is delivered. A new persistence layer and background scheduler are needed. The project already has `credentials.json` for Gmail API OAuth.

## Goals / Non-Goals

**Goals:**
- Persist validated appointments to a JSON file after upload
- Run a daily background check (every 6 hours) for appointments exactly 3 days ahead
- Send a reminder email via Gmail API with OAuth 2.0
- Generate `token.json` on first OAuth consent flow

**Non-Goals:**
- Real-time reminders (batch check is sufficient)
- SMS or other notification channels
- A full database (JSON file is adequate for this scale)
- Web UI for managing reminders

## Decisions

1. **JSON file storage over SQLite** — Simpler to implement, no schema migrations, good for <10k records. Each appointment stored with `{nombre, apellidos, citas_dia, citas_hora, correo, notified}` flag to avoid duplicate reminders. Each record is uniquely identified by `(correo, citas_dia, citas_hora)` to distinguish multiple appointments for the same person on the same day.
2. **`schedule` library over APScheduler** — Lighter weight, no external process needed. Runs in a background thread started on app startup with `uvicorn` lifespan events.
3. **Gmail API with OAuth 2.0** — `credentials.json` already exists. Use `google-auth-oauthlib` for the consent flow and `google-api-python-client` to send emails via the Gmail API `users.messages.send` endpoint. First run requires interactive consent to generate `token.json`; subsequent runs use the stored token.
4. **Separate modules** — Keep concerns isolated: `appointments.py` (CRUD), `email_service.py` (Gmail client), `reminder.py` (scheduler logic), clean `main.py`.

```
┌──────────────────────────────────────────────────┐
│                   main.py                         │
│  POST /upload-excel/                              │
│    → validate → store via appointments.py         │
│  Lifespan startup → start reminder scheduler      │
└────────┬──────────────────────────────┬───────────┘
         │                              │
         ▼                              ▼
┌─────────────────┐          ┌─────────────────────┐
│ appointments.py  │          │    reminder.py       │
│ JSON file store  │          │ check every 6h       │
│ CRUD operations  │          │ find 3-days-ahead    │
└─────────────────┘          │ call email_service   │
                              └──────────┬──────────┘
                                         ▼
                              ┌─────────────────────┐
                              │   email_service.py   │
                              │ Gmail API + OAuth 2.0│
                              │ send_message()       │
                              └─────────────────────┘
```

## Risks / Trade-offs

- [OAuth token expiry] → Token auto-refresh handled by `google-auth` library. First-time setup requires manual consent in browser.
- [JSON file corruption] → Mitigated by writing atomically (write to temp file, rename). Acceptable for single-user/small-scale.
- [Email rate limits] → Gmail API has 100 sends/day for free tier. Acceptable for reminder use case.
- [Scheduler drift] → Check interval of 6 hours means reminders may be up to 6h late. Acceptable for a 0-3 day window.
- [Reminder range] → Changed from exact `today + 3` to range `0 <= diff <= 3`. This ensures appointments uploaded late (within 0-3 days) still receive reminders. Same-day appointments (diff=0) receive the email on the same day, which may be after the appointment time depending on when the scheduler runs.
