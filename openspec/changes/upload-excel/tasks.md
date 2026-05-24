## 1. Setup

- [x] 1.1 Add `openpyxl` dependency via `uv add openpyxl`
- [x] 1.2 Verify project runs with `uv run uvicorn main:app --reload`

## 2. Implementation

- [x] 2.1 Add Excel upload endpoint `POST /upload-excel/` in `main.py` using `UploadFile`
- [x] 2.2 Implement file type validation (reject non-`.xlsx` files)
- [x] 2.3 Implement column header validation against required columns (`nombre`, `apellidos`, `citas_dia`, `citas_hora`, `correo`)
- [x] 2.4 Implement Excel parsing with `openpyxl` (read active sheet, extract columns and rows)
- [x] 2.5 Implement cell-level validation (date YYYY-MM-DD, time HH:MM, email, non-empty fields)
- [x] 2.6 Return JSON with `{"columns": [...], "valid_rows": [[...], ...], "errors": [...]}` structure

## 3. Verify

- [x] 3.1 Start the server and test uploading a valid `.xlsx` file via `curl` or the interactive docs
- [x] 3.2 Test error handling: invalid file type, missing columns, empty file
