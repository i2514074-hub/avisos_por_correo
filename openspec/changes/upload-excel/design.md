## Context

Current FastAPI app (`main.py`) has a single `GET /` endpoint. The project uses `uv` for dependency management. No file upload or Excel parsing is implemented yet. The app runs on Python 3.13+.

## Goals / Non-Goals

**Goals:**
- Accept `.xlsx` file uploads via `POST /upload-excel/`
- Validate that the uploaded file contains the required columns (`nombre`, `apellidos`, `citas_dia`, `citas_hora`, `correo`)
- Parse rows and return them as JSON for frontend visualization
- Use `uv` to add the parsing dependency

**Non-Goals:**
- Persisting data to a database (returned in response only)
- Supporting `.xls` or CSV formats
- Authentication/authorization on the endpoint
- Large file streaming or chunked uploads

## Decisions

1. **`openpyxl` over `pandas`** — `openpyxl` is lighter, purpose-built for Excel, and avoids pulling in the entire NumPy/Pandas stack. Reading is straightforward: load workbook → read active sheet → iterate rows by header.
2. **`UploadFile` from FastAPI** — Built-in `fastapi.UploadFile` handles multipart parsing efficiently with async I/O. No need for `python-multipart` addition since FastAPI already requires it for file uploads.
3. **JSON response with valid_rows + errors (enfoque B)** — Return `{"columns": [...], "valid_rows": [[...], ...], "errors": [{"fila", "columna", "valor", "razon"}, ...]}`. Las filas inválidas no cortan el proceso, se separan en `errors` para que el usuario vea cuáles corregir.
4. **Validation at parse time** — Check column headers match expected names on first row. Return `422` with descriptive error if headers are missing or out of order.
5. **Cell validation rules**:
   - `nombre`, `apellidos`: no vacíos
   - `citas_dia`: formato `YYYY-MM-DD`, fecha real
   - `citas_hora`: formato `HH:MM` (00-23 horas, 00-59 minutos)
   - `correo`: regex de email básica o librería `email-validator`

## Risks / Trade-offs

- [Large files] → Current approach reads entire file into memory. Acceptable for typical appointment imports (< 10k rows). Future work could add streaming.
- [openpyxl dependency size] → Adds ~12 MB to the environment. Acceptable for a data-processing endpoint.
- [Column order mismatch] → Columns are matched by name (case-sensitive). If order differs, the user gets a validation error. A future enhancement could support case-insensitive matching or column reordering.
