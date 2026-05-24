## Why

The application needs to accept Excel file uploads containing appointment data (name, surname, appointment date/time, email) and display the parsed contents to the user. This enables batch import of appointment records without manual data entry.

## What Changes

- Add a new POST endpoint `/upload-excel/` that accepts `.xlsx` files
- Parse the uploaded Excel file expecting columns: `nombre`, `apellidos`, `citas_dia`, `citas_hora`, `correo`
- Return the parsed content as a JSON response for visualization
- Add `openpyxl` or `pandas` dependency for Excel file parsing

## Capabilities

### New Capabilities
- `upload-excel`: Upload an `.xlsx` file via POST, validate its schema columns, parse rows, and return the data as JSON

### Modified Capabilities

*None*

## Impact

- `main.py` — new route added
- `pyproject.toml` — new dependency (`openpyxl` or `pandas`) added via `uv add`
- No breaking changes to existing routes
