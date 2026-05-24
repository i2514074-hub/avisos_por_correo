## Context

The `/upload-excel/` endpoint currently uses `openpyxl` with manual row iteration. Column headers are compared as-is (case-sensitive), so `NOMBRE` fails against `nombre`. Real Excel files often have varied casing, extra spaces, or characters like `CITAS_DIA` vs `citas_dia`. The endpoint needs to be tolerant of these variations.

## Goals / Non-Goals

**Goals:**
- Normalize incoming column headers: lowercase, strip whitespace, replace spaces/hyphens with underscores
- Replace `openpyxl` with `pandas.read_excel()` for cleaner column handling
- Maintain cell-level validation (date, time, email, non-empty)
- Keep B approach response (`valid_rows` + `errors`)
- Remove `openpyxl` dependency

**Non-Goals:**
- Adding new columns or data transformations
- Database persistence
- Authentication on this endpoint

## Decisions

1. **`pandas` over `openpyxl`** — `pandas.read_excel()` returns a DataFrame with column names directly accessible via `.columns`. Normalization becomes a one-liner: `df.columns = df.columns.str.lower().str.strip().str.replace(r'\s+', '_', regex=True)`. `pandas` also handles empty rows, type inference, and sheet selection.
2. **Column normalization first, then validation** — Normalize headers on read, then check required columns exist. This way any casing/spacing variation is handled in one step.
3. **Cell validation kept explicit** — Even with `pandas`, iterate rows explicitly for validation. `pandas` types (NaN, NaT) are checked in addition to string format validation.
4. **Keep `python-multipart`** — Still needed for `UploadFile` multipart parsing. No change.

## Risks / Trade-offs

- [pandas is heavy] → Adds ~20-30 MB vs ~12 MB for openpyxl. Acceptable for a data-processing endpoint.
- [Type coercion by pandas] → `pandas` may interpret numbers as floats or dates as datetime. Explicit `.astype(str)` + `.fillna("")` ensures consistent string handling before validation.
