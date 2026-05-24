## MODIFIED Requirements

### Requirement: Persist valid rows after upload
After validation, the system SHALL store all valid rows persistently so that the reminder system can access them later. The system MUST set a `notified` flag to `false` for each new appointment. The system MUST avoid duplicate entries when the same file is uploaded again—new rows SHOULD be appended.

#### Scenario: Store valid rows
- **WHEN** valid rows are returned in the response
- **THEN** the system stores them in persistent storage with `notified: false`

#### Scenario: No duplicates for re-upload
- **WHEN** the same Excel file is uploaded again
- **THEN** the system appends rows (does not replace existing data)
