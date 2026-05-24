## ADDED Requirements

### Requirement: Upload Excel file
The system SHALL accept `.xlsx` file uploads via a `POST /upload-excel/` endpoint. The endpoint MUST use `multipart/form-data` encoding.

#### Scenario: Successful file upload
- **WHEN** a valid `.xlsx` file is uploaded to `POST /upload-excel/`
- **THEN** the system returns HTTP 200 with the parsed content as JSON

#### Scenario: Invalid file type
- **WHEN** a non-`.xlsx` file is uploaded
- **THEN** the system returns HTTP 422 with an error message indicating the file type is not supported

### Requirement: Validate column headers
The system MUST validate that the first row of the uploaded Excel file contains exactly these columns: `nombre`, `apellidos`, `citas_dia`, `citas_hora`, `correo`.

#### Scenario: Valid columns
- **WHEN** the Excel file first row contains all required columns in any order
- **THEN** the system proceeds with parsing

#### Scenario: Missing columns
- **WHEN** the Excel file is missing one or more required columns
- **THEN** the system returns HTTP 422 with a descriptive error listing the missing columns

### Requirement: Validate cell values
The system SHALL validate each cell value against its expected format. Invalid rows SHALL be separated from valid rows in the response.

#### Scenario: Valid date format
- **WHEN** `citas_dia` contains a valid date in `YYYY-MM-DD` format
- **THEN** the row passes date validation

#### Scenario: Invalid date format
- **WHEN** `citas_dia` contains an invalid date or wrong format
- **THEN** the row is moved to `errors` with a descriptive message

#### Scenario: Valid time format
- **WHEN** `citas_hora` contains a valid time in `HH:MM` format (00-23:00-59)
- **THEN** the row passes time validation

#### Scenario: Invalid time format
- **WHEN** `citas_hora` contains an invalid time or wrong format
- **THEN** the row is moved to `errors` with a descriptive message

#### Scenario: Valid email
- **WHEN** `correo` contains a syntactically valid email address
- **THEN** the row passes email validation

#### Scenario: Invalid email
- **WHEN** `correo` contains an invalid email address
- **THEN** the row is moved to `errors` with a descriptive message

#### Scenario: Empty required fields
- **WHEN** `nombre` or `apellidos` is empty
- **THEN** the row is moved to `errors` indicating the empty field

### Requirement: Return parsed rows as JSON
The system SHALL return the file content as a JSON object with `columns` (list of header names), `valid_rows` (list of lists of valid cell values), and `errors` (list of objects describing invalid cells).

#### Scenario: Return data structure with B approach
- **WHEN** a valid file is uploaded and parsed
- **THEN** the response body contains `{"columns": [...], "valid_rows": [[...], ...], "errors": [{"fila": N, "columna": "...", "valor": "...", "razon": "..."}, ...]}`

#### Scenario: Empty file
- **WHEN** the uploaded Excel file has no data rows (only headers)
- **THEN** the system returns HTTP 200 with `columns` populated, an empty `valid_rows` list, and an empty `errors` list

#### Scenario: All rows have errors
- **WHEN** every row in the file has at least one validation error
- **THEN** the system returns HTTP 200 with `valid_rows` as an empty list and `errors` fully populated
