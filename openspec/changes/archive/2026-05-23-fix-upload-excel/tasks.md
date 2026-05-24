## 1. Setup

- [x] 1.1 Remove `openpyxl` dependency via `uv remove openpyxl`
- [x] 1.2 Add `pandas` dependency via `uv add pandas`

## 2. Implementation

- [x] 2.1 Rewrite `/upload-excel/` endpoint to use `pandas.read_excel()` with `BytesIO`
- [x] 2.2 Implement column name normalization (lowercase, strip, spaces→underscores)
- [x] 2.3 Implement column validation against required columns after normalization
- [x] 2.4 Implement cell validation (date YYYY-MM-DD, time HH:MM, email, non-empty, NaN handling)
- [x] 2.5 Return JSON with `{"columns": [...], "valid_rows": [[...], ...], "errors": [...]}`

## 3. Verify

- [x] 3.1 Test with uppercase headers (`NOMBRE`, `APELLIDOS`, etc.)
- [x] 3.2 Test with spaced headers (`CITAS DIA`, `CITAS HORA`)
- [x] 3.3 Test with mixed-case headers
- [x] 3.4 Test error cases: missing columns, invalid cells, empty file
