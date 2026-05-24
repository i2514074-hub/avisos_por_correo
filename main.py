import re
from datetime import datetime
from io import BytesIO
from contextlib import asynccontextmanager

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile

import appointments
from email_service import get_gmail_service, send_reminder_email
from reminder import start_scheduler

REQUIRED_COLUMNS = ["nombre", "apellidos", "citas_dia", "citas_hora", "correo"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield


app = FastAPI(lifespan=lifespan)


# ─────────────────────────────
# 🔹 FUNCIONES AUXILIARES
# ─────────────────────────────

def parse_fecha(fecha_val):
    # 🔥 Si viene como datetime (Excel)
    if hasattr(fecha_val, "year"):
        return fecha_val.date()

    fecha_str = str(fecha_val).strip()

    formatos = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]

    for f in formatos:
        try:
            return datetime.strptime(fecha_str, f).date()
        except:
            pass

    return None


def parse_hora(hora_val):
    # 🔥 Si Excel ya lo interpreta como hora
    if hasattr(hora_val, "hour"):
        return hora_val

    hora_str = str(hora_val).strip().lower()

    # 🔥 corregir errores comunes (O → 0)
    hora_str = hora_str.replace("o", "0")

    formatos = ["%H:%M:%S", "%H:%M", "%I:%M %p"]

    for f in formatos:
        try:
            return datetime.strptime(hora_str, f).time()
        except:
            pass

    return None


def validar_correo(correo):
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", correo)


# ─────────────────────────────
# 🔹 ENDPOINTS
# ─────────────────────────────

@app.get("/")
def saludar():
    return {"mensaje": "bienvenidos"}


@app.post("/upload-excel/")
def upload_excel(file: UploadFile = File(...)):

    if not file.filename.endswith(".xlsx"):
        raise HTTPException(status_code=422, detail="Solo se permiten archivos .xlsx")

    try:
        content = file.file.read()
        df = pd.read_excel(BytesIO(content))
    except:
        raise HTTPException(status_code=422, detail="Error al leer el archivo Excel")

    # Normalizar columnas
    df.columns = (
        df.columns
        .str.lower()
        .str.strip()
        .str.replace(r"\s+", "_", regex=True)
    )

    # 🔥 MAPEO INTELIGENTE
    alias = {
        "nombre": ["nombre", "nombres"],
        "apellidos": ["apellidos", "apellido"],
        "citas_dia": ["citas_dia", "fecha", "dia"],
        "citas_hora": ["citas_hora", "hora"],
        "correo": ["correo", "email", "mail"]
    }

    nuevas_columnas = {}

    for col in df.columns:
        for key, posibles in alias.items():
            if col in posibles:
                nuevas_columnas[col] = key

    df = df.rename(columns=nuevas_columnas)

    print("COLUMNAS DETECTADAS:", df.columns.tolist())

    # Validar columnas
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"Columnas faltantes: {', '.join(missing)}",
        )

    df = df[REQUIRED_COLUMNS]

    valid_rows = []
    errors = []

    for i, row in df.iterrows():
        fila = i + 2
        row_errors = []

        nombre = str(row["nombre"]).strip()
        apellidos = str(row["apellidos"]).strip()
        fecha_raw = row["citas_dia"]
        hora_raw = row["citas_hora"]
        correo = str(row["correo"]).strip()

        # Nombre
        if not nombre:
            row_errors.append({
                "fila": fila,
                "columna": "nombre",
                "valor": nombre,
                "razon": "El nombre no puede estar vacío"
            })

        # Apellidos
        if not apellidos:
            row_errors.append({
                "fila": fila,
                "columna": "apellidos",
                "valor": apellidos,
                "razon": "Los apellidos no pueden estar vacíos"
            })

        # Fecha
        fecha = parse_fecha(fecha_raw)
        if not fecha:
            row_errors.append({
                "fila": fila,
                "columna": "citas_dia",
                "valor": str(fecha_raw),
                "razon": "Formato inválido (YYYY-MM-DD o DD/MM/YYYY)"
            })

        # Hora
        hora = parse_hora(hora_raw)
        if not hora:
            row_errors.append({
                "fila": fila,
                "columna": "citas_hora",
                "valor": str(hora_raw),
                "razon": "Formato inválido (HH:MM, HH:MM:SS o 10:00 AM)"
            })

        # Correo
        if not correo:
            row_errors.append({
                "fila": fila,
                "columna": "correo",
                "valor": correo,
                "razon": "El correo no puede estar vacío"
            })
        elif not validar_correo(correo):
            row_errors.append({
                "fila": fila,
                "columna": "correo",
                "valor": correo,
                "razon": "Formato de correo inválido"
            })

        # Resultado
        if row_errors:
            errors.extend(row_errors)
        else:
            valid_rows.append({
                "nombre": nombre,
                "apellidos": apellidos,
                "citas_dia": fecha.strftime("%Y-%m-%d"),
                "citas_hora": hora.strftime("%H:%M"),
                "correo": correo
            })

    recordatorios_enviados = 0
    if valid_rows:
        appointments.add_appointments(valid_rows)
        try:
            service = get_gmail_service()
            for cita in valid_rows:
                send_reminder_email(service, cita)
                appointments.mark_notified(cita["correo"], cita["citas_dia"], cita["citas_hora"])
                recordatorios_enviados += 1
        except Exception as e:
            print(f"[upload] Error enviando recordatorios: {e}")

    return {
        "columns": REQUIRED_COLUMNS,
        "valid_rows": valid_rows,
        "errors": errors,
        "total_filas": len(df),
        "filas_validas": len(valid_rows),
        "filas_con_error": len(errors),
        "recordatorios_enviados": recordatorios_enviados,
    }