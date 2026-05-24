## ADDED Requirements

### Requirement: Schedule daily reminder check
The system SHALL run a background job every 6 hours that checks all stored appointments for those whose `citas_dia` is within a configurable range of days from the current date and whose `notified` flag is `false`. The default range SHALL be 0 to 3 days ahead (inclusive).

#### Scenario: Find appointments within range
- **WHEN** the scheduled job runs
- **THEN** the system queries all appointments where `0 <= (citas_dia - today).days <= 3` and `notified == false`

#### Scenario: Already notified appointments are skipped
- **WHEN** the scheduled job runs
- **THEN** appointments with `notified == true` are ignored

#### Scenario: Appointments uploaded late still get reminders
- **WHEN** an Excel file is uploaded with appointments having `citas_dia` within 0-3 days from today
- **THEN** those appointments match the query and receive a reminder in the next cycle

### Requirement: Send reminder email via Gmail API
The system SHALL send a reminder email to the patient's `correo` using the Gmail API with OAuth 2.0 authentication. The email SHALL include the patient's name, appointment date, and appointment time. After sending, the system SHALL set `notified` to `true`. Each appointment SHALL be uniquely identified by the combination of `correo`, `citas_dia`, and `citas_hora` to avoid collisions when the same person has multiple appointments on the same day.

#### Scenario: Successful email send
- **WHEN** a reminder email is sent successfully
- **THEN** the system marks the appointment as `notified: true`

#### Scenario: Email send failure
- **WHEN** the Gmail API returns an error
- **THEN** the system logs the error and does NOT mark the appointment as notified (will retry next cycle)

#### Scenario: Same person, same day, different times
- **WHEN** the same email has two appointments on the same date at different hours
- **THEN** each appointment is tracked independently by `(correo, citas_dia, citas_hora)`

#### Scenario: Email content
- **WHEN** a reminder email is sent
- **THEN** the email body contains the patient's nombre, apellidos, citas_dia, and citas_hora with a reminder message

### Requirement: OAuth 2.0 authentication
The system SHALL use OAuth 2.0 with the existing `credentials.json` to authenticate with the Gmail API. On first run, it SHALL open a browser for user consent and save the resulting token to `token.json`. Subsequent runs SHALL reuse the stored token with automatic refresh.

#### Scenario: First-time authentication
- **WHEN** no `token.json` exists
- **THEN** the system initiates the OAuth consent flow via browser

#### Scenario: Token refresh
- **WHEN** the stored token has expired
- **THEN** the system refreshes it automatically using the Google Auth library
