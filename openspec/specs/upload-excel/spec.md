### Requirement: Validate column headers
The system MUST normalize the column headers of the uploaded Excel file before validation. Normalization SHALL: convert to lowercase, strip leading/trailing whitespace, and replace any internal whitespace or hyphens with underscores. After normalization, the system MUST verify that the columns `nombre`, `apellidos`, `citas_dia`, `citas_hora`, `correo` are present.

#### Scenario: Headers in uppercase
- **WHEN** the Excel file has column headers in uppercase (e.g., `NOMBRE`, `APELLIDOS`, `CITAS_DIA`, `CITAS_HORA`, `CORREO`)
- **THEN** the system normalizes them and proceeds with parsing

#### Scenario: Headers with extra spaces
- **WHEN** the Excel file has column headers with extra spaces (e.g., `  NOMBRE  `, `CITAS DIA`)
- **THEN** the system normalizes them and proceeds with parsing

#### Scenario: Missing columns
- **WHEN** the Excel file is missing one or more required columns after normalization
- **THEN** the system returns HTTP 422 with a descriptive error listing the missing columns

### Requirement: Validate cell values
The system SHALL validate each cell value against its expected format using data read via `pandas`. Rows with any invalid cell SHALL be separated into `errors`; fully valid rows SHALL go to `valid_rows`.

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

#### Scenario: NaN values from pandas
- **WHEN** `pandas` reads an empty cell as `NaN` or `NaT`
- **THEN** the system treats it as an empty string and validates accordingly

### Requirement: Return parsed rows as JSON
The system SHALL return the file content as a JSON object with `columns` (list of normalized header names), `valid_rows` (list of lists of valid cell values), and `errors` (list of objects describing invalid cells).

#### Scenario: Return data structure
- **WHEN** a valid file is uploaded and parsed
- **THEN** the response body contains `{"columns": [...], "valid_rows": [[...], ...], "errors": [{"fila": N, "columna": "...", "valor": "...", "razon": "..."}, ...]}`

#### Scenario: Empty file
- **WHEN** the uploaded Excel file has no data rows (only headers)
- **THEN** the system returns HTTP 200 with `columns` populated, an empty `valid_rows` list, and an empty `errors` list

### Requirement: Use pandas for Excel parsing
The system SHALL use `pandas.read_excel()` to read the uploaded Excel file into a DataFrame for cleaner column handling and data access.

#### Scenario: DataFrame read
- **WHEN** a valid `.xlsx` file is uploaded
- **THEN** the system reads it with `pandas.read_excel()` and accesses columns via the DataFrame API

### Requirement: Persist valid rows after upload
The system SHALL store all valid rows from an Excel upload persistently so that the reminder system can access them later. The system MUST set a `notified` flag to `false` for each new appointment. The system MUST avoid duplicate entries when the same file is uploaded again.

#### Scenario: Store valid rows
- **WHEN** valid rows are returned in the response
- **THEN** the system stores them in persistent storage with `notified: false`

#### Scenario: No duplicates for re-upload
- **WHEN** the same Excel file is uploaded again
- **THEN** the system appends rows (does not replace existing data)
