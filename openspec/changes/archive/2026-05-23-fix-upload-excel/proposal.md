## Why

The current `/upload-excel/` endpoint rejects valid Excel files because column headers in uppercase (e.g., `NOMBRE`, `APELLIDOS`) don't match the expected lowercase names. Adding column name normalization and switching to `pandas` will make the endpoint robust against real-world Excel formatting variations.

## What Changes

- Normalize column names: lowercase + strip spaces + replace spaces with underscores
- Replace `openpyxl` with `pandas` for Excel reading (better column handling)
- Keep column validation (5 required columns) and cell validation (date, time, email, non-empty)
- Keep B approach response: `{columns, valid_rows, errors}`
- **BREAKING**: Response structure changes from `{columns, valid_rows, errors}` (keeping columns in response, using lowercase normalized names)

## Capabilities

### New Capabilities

*None*

### Modified Capabilities

- `upload-excel`: Column header normalization (case-insensitive, space-tolerant); switch to `pandas` for parsing; improved cell validation

## Impact

- `main.py` — rewrite endpoint logic: use `pandas` instead of `openpyxl`, add column normalization
- `pyproject.toml` — replace `openpyxl` with `pandas` (via `uv add pandas` / `uv remove openpyxl`)
- Tests — update to reflect normalized column behavior
