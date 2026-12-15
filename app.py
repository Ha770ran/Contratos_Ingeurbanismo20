#app.py
# Este es el archivo principal de la aplicación Flask para generar contratos comerciales.

from flask import Flask, render_template, request, redirect, jsonify, send_from_directory, url_for, send_file, session, abort
import pandas as pd
import os
import io
import re
import glob
from datetime import datetime, date, timedelta
import json
from werkzeug.security import generate_password_hash, check_password_hash

# funcion de cada archivo pdf:

from pdf_generators.obra_pdf import generar_pdf_obra
from pdf_generators.construccion_pdf import generar_pdf_construccion
from pdf_generators.suministro_pdf import generar_pdf_suministro
from pdf_generators.prestacion_de_servicios_pdf import generar_pdf_prestacion
from pdf_generators.orden_servicio_pdf import generar_pdf_orden_servicio
from pdf_generators.transporte_pdf import generar_pdf_transporte
from pdf_generators.otrosi_pdf import generar_pdf_otrosi
from pdf_generators.acta_inicio_pdf import generar_pdf_acta_inicio
from pdf_generators.suspension_pdf import generar_pdf_suspension
from pdf_generators.acta_liquidacion_pdf import generar_pdf_acta_liquidacion
from pdf_generators.numero_letras import formatear_moneda
from pdf_generators.plantilla_obra import (
    generar_plantilla_obra,
    extraer_datos_obra,
    NOMBRE_PLANTILLA as PLANTILLA_OBRA_NOMBRE,
)
from pdf_generators.plantilla_suministro import (
    generar_plantilla_suministro,
    extraer_datos_suministro,
    NOMBRE_PLANTILLA as PLANTILLA_SUMINISTRO_NOMBRE,
)
from pdf_generators.plantilla_orden_servicio import (
    generar_plantilla_orden_servicio,
    extraer_datos_orden_servicio,
    NOMBRE_PLANTILLA as PLANTILLA_ORDEN_NOMBRE,
)
from pdf_generators.plantilla_construccion import (
    generar_plantilla_construccion,
    extraer_datos_construccion,
    NOMBRE_PLANTILLA as PLANTILLA_CONSTRUCCION_NOMBRE,
)
from pdf_generators.plantilla_prestacion import (
    generar_plantilla_prestacion,
    extraer_datos_prestacion,
    NOMBRE_PLANTILLA as PLANTILLA_PRESTACION_NOMBRE,
)
from pdf_generators.plantilla_transporte import (
    generar_plantilla_transporte,
    extraer_datos_transporte,
    NOMBRE_PLANTILLA as PLANTILLA_TRANSPORTE_NOMBRE,
)
from docx_generators.acta_reinicio_docx import (
    generar_docx_acta_reinicio,
    ACTAS_DIR as ACTA_REINICIO_DIR,
)
from docx_generators.terminacion_docx import generar_docx_terminacion
from docx_generators.documento_word import (
    generar_docx_desde_pdf,
    DOCUMENTOS_WORD_DIR,
)

app = Flask(__name__)

# =====================================================================
#  AUTENTICACIÓN Y ROLES (inicio de sesión + control de acceso)
# =====================================================================
# Dos roles:
#   - 'editor': acceso total (crear, editar, actas, otrosíes, PDF/Word, estados).
#   - 'lector': SOLO puede consultar la tabla (/tabla_contratos). No descarga ni
#     abre PDFs/Word, no crea, no edita, no cambia estados.
#
# El guardián '_control_de_acceso' es FAIL-CLOSED: por defecto todo exige 'editor';
# solo se permiten explícitamente los endpoints públicos y los de lector.

# Clave de sesión: de variable de entorno (recomendado) con respaldo local.
app.secret_key = os.environ.get("SECRET_KEY") or "cambia-esta-clave-secreta-en-produccion-0b3d63"
app.permanent_session_lifetime = timedelta(hours=12)

# Archivo local de usuarios (excluido de git). Recomendado para producción.
AUTH_USERS_FILE = os.environ.get("AUTH_USERS_FILE", os.path.join(os.getcwd(), "auth_users.json"))


def _cargar_usuarios():
    """Devuelve {usuario_en_minuscula: {'password_hash': str, 'rol': 'editor'|'lector'}}.

    Prioridad de configuración:
      1) Archivo 'auth_users.json' (recomendado; excluido de git).
      2) Variables de entorno (EDITOR_*, ASSISTANT_*, VIEWER_*).
      3) Credenciales de desarrollo por defecto (SOLO pruebas locales; cámbialas).
    Nunca almacena ni compara contraseñas en texto plano: siempre usa hashes.
    """
    # 1) Archivo local.
    if os.path.exists(AUTH_USERS_FILE):
        try:
            with open(AUTH_USERS_FILE, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            usuarios = {}
            for usuario, cfg in data.items():
                ph = cfg.get("password_hash")
                if not ph and cfg.get("password"):  # permite texto plano -> se hashea al cargar
                    ph = generate_password_hash(cfg["password"])
                rol = cfg.get("rol", "lector")
                if ph and rol in ("editor", "lector"):
                    usuarios[str(usuario).strip().lower()] = {"password_hash": ph, "rol": rol}
            if usuarios:
                return usuarios
        except Exception as e:
            print(f"[Auth] No se pudo leer {AUTH_USERS_FILE} ({type(e).__name__}): {e}")

    # 2) Variables de entorno.
    usuarios = {}
    for prefijo, rol in (("EDITOR", "editor"), ("ASSISTANT", "editor"), ("VIEWER", "lector")):
        usuario = os.environ.get(f"{prefijo}_USER", "").strip()
        ph = os.environ.get(f"{prefijo}_PASSWORD_HASH", "").strip()
        clave = os.environ.get(f"{prefijo}_PASSWORD", "")
        if usuario and (ph or clave):
            usuarios[usuario.lower()] = {
                "password_hash": ph or generate_password_hash(clave),
                "rol": rol,
            }
    if usuarios:
        return usuarios

    # 3) Credenciales de desarrollo (CAMBIAR antes de usar en serio).
    print("[Auth] ADVERTENCIA: usando credenciales de desarrollo por defecto "
          "(admin/admin123, lector/lector123). Crea 'auth_users.json' o define "
          "variables de entorno antes de usar en producción.")
    return {
        "admin":  {"password_hash": generate_password_hash("admin123"),  "rol": "editor"},
        "lector": {"password_hash": generate_password_hash("lector123"), "rol": "lector"},
    }


USERS = _cargar_usuarios()

# Endpoints (nombre de la función de vista) con acceso especial.
PUBLIC_ENDPOINTS = {"login", "logout", "static"}   # sin sesión
VIEWER_ENDPOINTS = {"tabla_contratos"}             # permitidos también al lector


def _destino_seguro(destino, fallback):
    """Evita open-redirect: solo acepta rutas internas ('/algo')."""
    if destino and destino.startswith("/") and not destino.startswith("//"):
        return destino
    return fallback


@app.before_request
def _control_de_acceso():
    """Guardián global fail-closed. Todo exige 'editor' salvo las excepciones."""
    endpoint = request.endpoint
    # Rutas inexistentes (endpoint None) o públicas: no se tocan.
    if endpoint is None or endpoint in PUBLIC_ENDPOINTS:
        return None

    rol = session.get("rol")

    # 1) No autenticado.
    if not rol:
        if request.method == "GET":
            return redirect(url_for("login", next=request.path))
        abort(401)  # POST/JSON sin sesión

    # 2) Editor: acceso total.
    if rol == "editor":
        return None

    # 3) Lector: solo lo explícitamente permitido.
    if endpoint in VIEWER_ENDPOINTS:
        return None
    if request.method == "GET":
        return redirect(url_for(
            "tabla_contratos",
            msg="Tu cuenta es de solo lectura: únicamente puedes consultar la tabla de contratos.",
            cat="warning",
        ))
    abort(403)  # intento de acción (POST) por un lector


@app.route("/login", methods=["GET", "POST"])
def login():
    # Si ya hay sesión, enviar a su destino natural.
    if session.get("rol") == "editor":
        return redirect(url_for("index"))
    if session.get("rol") == "lector":
        return redirect(url_for("tabla_contratos"))

    error = None
    if request.method == "POST":
        usuario = (request.form.get("usuario") or "").strip()
        clave = request.form.get("clave") or ""
        registro = USERS.get(usuario.lower())
        if registro and check_password_hash(registro["password_hash"], clave):
            session.clear()
            session["usuario"] = usuario
            session["rol"] = registro["rol"]
            session.permanent = True
            if registro["rol"] == "editor":
                return redirect(_destino_seguro(request.args.get("next"), url_for("index")))
            return redirect(url_for("tabla_contratos"))
        error = "Usuario o contraseña incorrectos."

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# --- Estado del Contrato ---
# Estados válidos (orden exacto usado en el menú desplegable de la tabla).
CONTRACT_STATUSES = ["Activo", "Sin iniciar", "Finalizado", "Liquidado", "Suspendido"]
# Estado por defecto asignado al registrar cualquier contrato nuevo.
DEFAULT_CONTRACT_STATUS = "Sin iniciar"

# =====================================================================
#  SINCRONIZACIÓN CON GOOGLE SHEETS (gspread)
# =====================================================================
# Cada vez que se crea/actualiza un contrato o cambia su estado, además de
# guardar en 'contracts.xlsx' se refleja el cambio en una Hoja de Cálculo en la
# nube (compartida con juridica@ingeurbanismo.com).
#
# La integración es OPCIONAL y con degradación elegante: si 'gspread' no está
# instalado o faltan las credenciales, la app sigue funcionando en local y solo
# se omite la sincronización (se registra un aviso en consola, nunca un error 500).
#
# Configuración por variables de entorno (con valores por defecto):
#   GOOGLE_SYNC_ENABLED    -> '0' para desactivar la sincronización (por defecto activa)
#   GOOGLE_CREDENTIALS_FILE-> ruta al JSON de la cuenta de servicio (por defecto ./credentials.json)
#   GOOGLE_SHEET_ID        -> ID de la hoja (recomendado); si se define, tiene prioridad
#   GOOGLE_SHEET_NAME      -> nombre del documento si no se usa ID (por defecto 'Contratos Ingeurbanismo')
#   GOOGLE_WORKSHEET       -> nombre de la pestaña/hoja (por defecto 'Contratos')
GOOGLE_SYNC_ENABLED = os.environ.get("GOOGLE_SYNC_ENABLED", "1") != "0"
GOOGLE_CREDENTIALS_FILE = os.environ.get(
    "GOOGLE_CREDENTIALS_FILE", os.path.join(os.getcwd(), "credentials.json")
)
GOOGLE_SHEET_ID = os.environ.get("GOOGLE_SHEET_ID", "").strip()
GOOGLE_SHEET_NAME = os.environ.get("GOOGLE_SHEET_NAME", "Contratos Ingeurbanismo").strip()
GOOGLE_WORKSHEET = os.environ.get("GOOGLE_WORKSHEET", "Contratos").strip()

try:  # La dependencia es opcional: si no está, la app funciona igual en local.
    import gspread
    from google.oauth2.service_account import Credentials as _GoogleCredentials
    _GSPREAD_AVAILABLE = True
except Exception:  # ImportError u otros
    gspread = None
    _GoogleCredentials = None
    _GSPREAD_AVAILABLE = False

# Orden EXACTO de columnas que espera Google Apps Script.
#   A: Número de Contrato   B: Contratante           C: Contratista
#   D: Objeto del Contrato  E: Estado del Contrato   F: Proyecto / Obra
#   G: (reservada, vacía)   H: Fecha de Finalización
# 'None' representa una columna reservada que se envía vacía para preservar
# las POSICIONES (que la Fecha de Finalización caiga en la columna H).
SHEETS_COLUMN_KEYS = [
    "contract_number",   # A
    "employer_name",     # B
    "contractor_name",   # C
    "contract_object",   # D
    "contract_status",   # E
    "project_name",      # F
    None,                # G (reservada)
    "end_date",          # H
    "acta_liquidacion",  # I (fecha de emisión del Acta de Liquidación)
]
SHEETS_HEADER = [
    "Número de Contrato",   # A
    "Contratante",          # B
    "Contratista",          # C
    "Objeto del Contrato",  # D
    "Estado del Contrato",  # E
    "Proyecto / Obra",      # F
    "",                     # G (reservada)
    "Fecha de Finalización",# H
    "Acta de Liquidación",  # I
]

# Ámbitos (scopes) mínimos para leer/escribir la hoja.
_GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def _fila_para_sheets(rec):
    """Convierte un registro (dict de una fila del Excel) en la fila de 8 celdas
    (A..H) que espera Google Apps Script, respetando posiciones y columna G vacía."""
    fila = []
    for key in SHEETS_COLUMN_KEYS:
        if key is None:            # columna reservada -> celda vacía
            fila.append("")
            continue
        val = rec.get(key, "")
        try:
            if pd.isna(val):
                val = ""
        except (TypeError, ValueError):
            pass
        if key in ("end_date", "acta_liquidacion") and val not in ("", None):
            # Normaliza a 'YYYY-MM-DD' aunque venga como Timestamp o texto.
            val = _fecha_iso(val) or str(val)
        fila.append("" if val is None else str(val))
    return fila


def _abrir_worksheet():
    """Devuelve la pestaña (worksheet) de Google Sheets lista para escribir, o
    None si la sincronización está desactivada, falta 'gspread' o faltan las
    credenciales. Nunca lanza excepción hacia el llamador."""
    if not (GOOGLE_SYNC_ENABLED and _GSPREAD_AVAILABLE):
        return None
    if not os.path.exists(GOOGLE_CREDENTIALS_FILE):
        return None
    creds = _GoogleCredentials.from_service_account_file(
        GOOGLE_CREDENTIALS_FILE, scopes=_GOOGLE_SCOPES
    )
    client = gspread.authorize(creds)
    # Preferir el ID (estable) sobre el nombre del documento.
    sh = client.open_by_key(GOOGLE_SHEET_ID) if GOOGLE_SHEET_ID else client.open(GOOGLE_SHEET_NAME)
    try:
        ws = sh.worksheet(GOOGLE_WORKSHEET)
    except gspread.exceptions.WorksheetNotFound:
        ws = sh.add_worksheet(title=GOOGLE_WORKSHEET, rows=200, cols=len(SHEETS_HEADER))
    return ws


def sincronizar_google_sheets():
    """Vuelca TODO el contenido de 'contracts.xlsx' a la Hoja de Cálculo en la
    nube, en el orden de columnas exigido por Google Apps Script (A..H).

    Estrategia de reescritura completa: es idempotente y mantiene la hoja
    perfectamente alineada tras crear, editar o cambiar el estado de un contrato.
    Silenciosa ante cualquier fallo (red, credenciales, cuota) para no interrumpir
    el guardado local; solo imprime un aviso.

    Devuelve True si sincronizó, False si se omitió/falló.
    """
    try:
        ws = _abrir_worksheet()
        if ws is None:
            return False
        df = pd.read_excel("contracts.xlsx").fillna("")
        filas = [SHEETS_HEADER]
        for rec in df.to_dict(orient="records"):
            filas.append(_fila_para_sheets(rec))
        ws.clear()
        # 'update' escribe desde A1; value_input_option RAW evita reinterpretaciones.
        ws.update(filas, value_input_option="RAW")
        return True
    except Exception as e:
        print(f"[Google Sheets] Sincronización omitida ({type(e).__name__}): {e}")
        return False

# --- Carpeta y nomenclatura de los PDF generados ---
PDF_DIR = os.path.join(os.getcwd(), "pdfs")
# Prefijo del archivo PDF según el 'tipo_contrato' guardado (debe coincidir con
# la convención usada por cada generador en pdf_generators/*.py).
PDF_PREFIX_BY_TIPO = {
    "Obra Civil": "Contrato_Obra_",
    "Construcción": "Contrato_Construccion_",
    "Suministro e Instalación": "Contrato_Suministro_",
    "Prestación de Servicios": "Contrato_Prestacion_Servicios_",
    "Orden de Servicio": "Orden_Servicio_",
    "Transporte de Material": "Contrato_Transporte_",
}


def _pdf_filename_para(tipo_contrato, contract_number):
    """Devuelve el nombre de archivo PDF esperado para una fila, o None si no aplica.

    Reconstruye el nombre según la convención de cada generador
    ('<Prefijo><contract_number>.pdf'), normalizando números tipo 8.0 -> '8'.
    """
    prefijo = PDF_PREFIX_BY_TIPO.get(str(tipo_contrato).strip())
    if not prefijo:
        return None
    num = _normalizar_numero(contract_number)
    if not num:
        return None
    return f"{prefijo}{num}.pdf"


# --- Expediente digital por carpeta: pdfs/<numero>_<anio>/ ---
def _anio_contrato_seguro(contract_number=None, contract_date=None, start_date=None, acta_inicio_date=None):
    """Año (4 díg.) del expediente. Prioridad: contract_date -> start_date -> acta_inicio_date
    -> fecha del contrato en el Excel (por número) -> año actual. Nunca lanza excepción."""
    anio = _anio_de_contrato({"contract_date": contract_date or "", "start_date": start_date or ""})
    if not anio and acta_inicio_date:
        anio = _anio_de_contrato({"contract_date": acta_inicio_date, "start_date": ""})
    if not anio and contract_number not in (None, ""):
        try:
            dfx = pd.read_excel("contracts.xlsx")
            serie = dfx["contract_number"].apply(_normalizar_numero)
            fila = dfx[serie == _normalizar_numero(contract_number)]
            if not fila.empty:
                r = fila.iloc[0]
                anio = _anio_de_contrato({"contract_date": r.get("contract_date", ""),
                                          "start_date": r.get("start_date", "")})
        except Exception:
            pass
    return anio or str(date.today().year)


def _nombre_carpeta_contrato(contract_number, contract_date=None, start_date=None, acta_inicio_date=None):
    """Nombre de la subcarpeta del expediente: '<numero>_<anio>' (p. ej. '30_2025').
    Devuelve '' si el número no es válido (se usa la raíz pdfs/ como respaldo)."""
    num = _normalizar_numero(contract_number)
    if not num:
        return ""
    return f"{num}_{_anio_contrato_seguro(contract_number, contract_date, start_date, acta_inicio_date)}"


def obtener_carpeta_contrato(contract_number, contract_date=None, start_date=None, acta_inicio_date=None):
    """Devuelve la ruta ABSOLUTA de 'pdfs/<numero>_<anio>/' y la crea si no existe
    (os.makedirs exist_ok=True). Si no hay número válido, devuelve la raíz PDF_DIR."""
    carpeta = _nombre_carpeta_contrato(contract_number, contract_date, start_date, acta_inicio_date)
    destino = os.path.join(PDF_DIR, carpeta) if carpeta else PDF_DIR
    os.makedirs(destino, exist_ok=True)
    return destino


def _archivar_pdf(filename, contract_number, contract_date=None, start_date=None, acta_inicio_date=None):
    """Mueve 'pdfs/<filename>' (recién generado en la raíz) a 'pdfs/<numero>_<anio>/<filename>'.
    Idempotente y seguro: si el archivo no está en la raíz, no hace nada; si el destino existe,
    lo reemplaza de forma atómica (os.replace). Nunca interrumpe el flujo (solo avisa)."""
    if not filename:
        return
    base = os.path.basename(str(filename))
    origen = os.path.join(PDF_DIR, base)
    if not os.path.exists(origen):
        return
    destino_dir = obtener_carpeta_contrato(contract_number, contract_date, start_date, acta_inicio_date)
    if os.path.abspath(destino_dir) == os.path.abspath(PDF_DIR):
        return  # sin número válido: el PDF se queda en la raíz
    try:
        os.replace(origen, os.path.join(destino_dir, base))
    except Exception as e:
        print(f"[Expediente] No se pudo archivar '{base}' en '{destino_dir}': {e}")


def _resolver_pdf(filename, contract_number=None, contract_date=None, start_date=None, acta_inicio_date=None):
    """Localiza un PDF existente y devuelve (directorio, filename_basename), o None.

    Orden de búsqueda (retrocompatible): 1) subcarpeta esperada '<n>_<anio>' (si se conoce el
    número); 2) cualquier subcarpeta de pdfs/; 3) raíz pdfs/ (contratos antiguos sin migrar)."""
    base = os.path.basename(str(filename or ""))
    if not base:
        return None
    if contract_number not in (None, ""):
        carpeta = _nombre_carpeta_contrato(contract_number, contract_date, start_date, acta_inicio_date)
        if carpeta and os.path.exists(os.path.join(PDF_DIR, carpeta, base)):
            return (os.path.join(PDF_DIR, carpeta), base)
    hits = glob.glob(os.path.join(PDF_DIR, "*", base))
    if hits:
        return (os.path.dirname(hits[0]), base)
    if os.path.exists(os.path.join(PDF_DIR, base)):
        return (PDF_DIR, base)
    return None


def _pdf_a_docx(nombre_pdf):
    """Convierte el nombre de un PDF en su equivalente .docx ('X.pdf' -> 'X.docx').

    Devuelve None si no hay nombre. Se usa para que cada documento con versión PDF
    tenga un nombre de archivo Word paralelo y predecible en 'documentos_word/'.
    """
    if not nombre_pdf:
        return None
    if nombre_pdf.lower().endswith(".pdf"):
        return nombre_pdf[:-4] + ".docx"
    return nombre_pdf + ".docx"


# --- Edición de contratos: mapeos y utilidades ---
# tipo_contrato -> plantilla del formulario a renderizar en modo edición.
EDIT_FORM_BY_TIPO = {
    "Obra Civil": "form_obra.html",
    "Construcción": "form_construccion.html",
    "Suministro e Instalación": "form_suministro.html",
    "Prestación de Servicios": "form_prestacion.html",
    "Orden de Servicio": "form_orden_servicio.html",
    "Transporte de Material": "form_transporte.html",
}

# tipo_contrato -> función generadora del PDF (para regenerar al actualizar).
GEN_BY_TIPO = {
    "Obra Civil": generar_pdf_obra,
    "Construcción": generar_pdf_construccion,
    "Suministro e Instalación": generar_pdf_suministro,
    "Prestación de Servicios": generar_pdf_prestacion,
    "Orden de Servicio": generar_pdf_orden_servicio,
    "Transporte de Material": generar_pdf_transporte,
}

# Campos monetarios que cada tipo guarda formateados en el Excel (mismos que en los /create_*).
MONEY_FIELDS_BY_TIPO = {
    "Obra Civil": ["value", "advance_value"],
    "Construcción": ["value", "value_per_m2", "advance_value", "monthly_payment"],
    "Suministro e Instalación": ["value", "advance_value"],
    "Prestación de Servicios": ["value", "advance_value"],
    "Orden de Servicio": ["value"],
    "Transporte de Material": ["value", "advance_value"],
}

# Campos de fecha (para normalizar a 'YYYY-MM-DD' en los <input type="date">).
DATE_FIELDS = {"contract_date", "start_date", "end_date", "license_date", "signature_date"}
# Campos numéricos/monetarios (para des-formatear a número plano en los <input type="number">).
NUMERIC_FIELDS = {"value", "advance_value", "value_per_m2", "monthly_payment"}


def _normalizar_numero(valor):
    """Normaliza un contract_number para nombres/URLs: 8.0 -> '8', descarta vacío/nan."""
    num = valor
    if isinstance(num, float) and num.is_integer():
        num = int(num)
    num = str(num).strip()
    if not num or num.lower() == "nan":
        return ""
    return num


# Máximo de renglones del campo multilínea "Características y precios de los acabados" (Construcción).
MAX_LINEAS_ACABADOS = 20


def _cap_lineas(texto, max_lineas=MAX_LINEAS_ACABADOS):
    """Recorta un texto a 'max_lineas' renglones (normaliza CRLF). Seguro ante None/no-str."""
    s = "" if texto is None else str(texto)
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    lineas = s.split("\n")
    return s if len(lineas) <= max_lineas else "\n".join(lineas[:max_lineas])


def _recalcular_anticipo(datos):
    """Construcción: fija 'advance_value' = round(value * advance_percentage / 100).

    Cálculo determinista en el servidor (no depende del JS). Solo actúa si viene un
    'advance_percentage' válido y 'value' numérico; en otro caso deja 'advance_value'
    tal como llegó (compatibilidad con el flujo anterior y contratos sin porcentaje).
    """
    pct_raw = str(datos.get("advance_percentage", "") or "").strip().replace("%", "").replace(",", ".")
    if not pct_raw:
        return
    val = _monto_a_numero(datos.get("value", ""))
    if not val:
        return
    try:
        pct = float(pct_raw)
    except ValueError:
        return
    datos["advance_value"] = str(int(round(int(val) * pct / 100.0)))


def _aplicar_opcion_anticipo(datos):
    """Construcción: si la 'Opción de Anticipo' es 'sin_anticipo', elimina todo dato de
    anticipo (valor, porcentaje y póliza de anticipo) para que NO aparezca en el documento
    ni en el Excel. En las demás opciones no altera nada. Seguro ante ausencia de la clave."""
    opt = str(datos.get("advance_option", "") or "").strip().lower().replace(" ", "_")
    if opt == "sin_anticipo":
        datos["advance_value"] = ""
        datos["advance_percentage"] = ""
        datos["warranties_ant"] = ""


def _fecha_iso(valor):
    """Devuelve una fecha en formato 'YYYY-MM-DD' apta para <input type="date">."""
    if isinstance(valor, (pd.Timestamp, datetime, date)):
        return valor.strftime("%Y-%m-%d")
    s = str(valor).strip()
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s)  # "2024-06-01 00:00:00" -> "2024-06-01"
    return m.group(1) if m else s


def _anio_de_contrato(rec):
    """Año (4 díg.) del contrato a partir de 'contract_date' o, en su defecto,
    'start_date'. Seguro ante vacío/NaT/Timestamp/'YYYY-MM-DD'. Devuelve '' si no hay."""
    for campo in ("contract_date", "start_date"):
        iso = _fecha_iso(rec.get(campo, ""))
        m = re.match(r"(\d{4})", str(iso))
        if m:
            return m.group(1)
    return ""


def _clave_natural_contrato(valor):
    """Clave de orden NATURAL para 'contract_number' (normaliza 8.0 -> '8').

    Divide el número en tramos de dígitos/texto para que "2" vaya antes que "10" y
    los códigos mixtos (p. ej. 'CS-2024-005') se ordenen de forma estable. Los números
    puros van antes que los que contienen letras; los vacíos quedan al final.
    """
    s = _normalizar_numero(valor)
    if not s:
        return (1, ())
    partes = re.findall(r"\d+|\D+", s)
    clave = tuple((0, int(p)) if p.isdigit() else (1, p.lower()) for p in partes)
    return (0, clave)


def _clave_fecha_orden(valor):
    """Clave de orden para fechas: válidas (AAAA-MM-DD) en orden cronológico; las vacías
    o no interpretables quedan al final. No muta el valor original."""
    iso = _fecha_iso(valor)
    if re.match(r"\d{4}-\d{2}-\d{2}", str(iso)):
        return (0, str(iso))
    return (1, str(iso))


def _clase_fila_semaforo(contract_status, end_date_value, hoy=None):
    """Devuelve la clase CSS de semaforización de una fila según el estado y la fecha de fin.

    Jerarquía de reglas (de mayor a menor prioridad):
      1. Estado 'Suspendido' (sin importar mayúsculas/espacios) -> 'fila-suspendida' (azul).
      2. No suspendido y YA vencido (hoy >= fecha de finalización)  -> 'fila-vencida' (rojo).
      3. No suspendido y faltan entre 1 y 10 días para el fin      -> 'fila-por-vencer' (ámbar).
      4. En cualquier otro caso (o sin fecha válida)               -> '' (normal, sin relleno).

    Los contratos ya cerrados ('Finalizado'/'Liquidado') no generan alerta de vencimiento.
    """
    hoy = hoy or date.today()
    estado = str(contract_status or "").strip().lower()
    if estado == "suspendido":
        return "fila-suspendida"
    if estado in ("finalizado", "liquidado"):
        return ""  # contratos cerrados: sin alerta de vencimiento
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(_fecha_iso(end_date_value)))
    if not m:
        return ""  # sin fecha de finalización interpretable
    try:
        fin = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return ""
    dias_restantes = (fin - hoy).days
    if dias_restantes <= 0:
        return "fila-vencida"
    if 1 <= dias_restantes <= 10:
        return "fila-por-vencer"
    return ""


def _monto_a_numero(valor):
    """Extrae el número plano de un monto guardado, para pre-llenar <input type="number">.

    Soporta los distintos formatos históricos del Excel:
      - "$ 250.000.000 (DOSCIENTOS ... M/CTE)"  -> "250000000"
      - "OCHENTA Y CUATRO MILLONES ... ($840.000.000)" -> "840000000"
      - "50000000" -> "50000000"
    Toma la secuencia de dígitos más larga (ignorando los separadores de miles).
    Si el monto está escrito solo en letras (sin cifra), devuelve "".
    """
    mejor = ""
    for cand in re.findall(r"\d[\d.,]*", str(valor)):
        d = re.sub(r"[^0-9]", "", cand)
        if len(d) > len(mejor):
            mejor = d
    return mejor


# --- Consolidación de Plazo / Fechas / Valor / Estado con sus Otrosíes ---
# Estados que NO se recalculan automáticamente (manuales/jurídicos).
_ESTADOS_PROTEGIDOS = ("suspendido", "liquidado", "finalizado")
# Columnas internas (valores base originales) ocultas en /tabla_contratos.
_INTERNAL_COLS = ("value_base", "contract_time_base", "end_date_base")
_MESES_UNIDAD_RE = re.compile(r"(\d+)\D*?(años?|meses?|d[ií]as?)", re.IGNORECASE)


def _parse_meses(texto):
    """Primera cantidad de meses de un texto de duración: '1 año'->12, 'seis (6) meses'->6,
    '9 meses'->9. Devuelve None si no hay número+unidad reconocible."""
    m = _MESES_UNIDAD_RE.search(str(texto or ""))
    if not m:
        return None
    n, u = int(m.group(1)), m.group(2).lower()
    if u.startswith("a"):
        return n * 12
    if u.startswith("m"):
        return n
    return 0  # días: se aproxima a 0 meses


def _estado_por_fechas(start_iso, end_iso, hoy):
    """'Sin iniciar'/'Activo'/'Finalizado' según fechas (None si no hay 'end' válido).
    Coherente con _clase_fila_semaforo: hoy >= end -> Finalizado."""
    me = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(end_iso or ""))
    if not me:
        return None
    fin = date(int(me.group(1)), int(me.group(2)), int(me.group(3)))
    ms = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(start_iso or ""))
    if ms:
        ini = date(int(ms.group(1)), int(ms.group(2)), int(ms.group(3)))
        if ini > hoy:
            return "Sin iniciar"
    return "Finalizado" if hoy >= fin else "Activo"


def _otrosi_ks_fila(df, idx):
    """Números de Otrosí con valor presentes en la fila 'idx' (orden ascendente)."""
    ks = []
    for c in df.columns:
        m = re.match(r"^objeto_otrosi_(\d+)$", str(c))
        if m:
            v = df.at[idx, c]
            if not (pd.isna(v) or str(v).strip().lower() in ("", "nan", "none")):
                ks.append(int(m.group(1)))
    return sorted(ks)


def _set_cell(df, idx, col, val):
    """Escribe una celda creando la columna (object) si no existe, sin romper dtype."""
    if col not in df.columns:
        df[col] = ""
    df[col] = df[col].astype(object)
    df.at[idx, col] = val


def _consolidar_fila(df, idx, hoy=None):
    """Recalcula (idempotente) value/end_date/contract_time/contract_status de la fila 'idx'
    desde columnas BASE (capturadas una sola vez) + sus Otrosíes. NO re-suma al editar.

    - start_date: se conserva (el otrosí extiende el fin, no el inicio).
    - value = value_base + Σ adiciones (solo si hay adición real), con formatear_moneda().
    - end_date = max(end_date_base, fines de otrosíes).
    - contract_time = meses_base + Σ meses de otrosíes.
    - contract_status: recalculado por fechas, salvo estados protegidos.
    Los valores individuales valor_otrosi_<k> NO se tocan.
    """
    hoy = hoy or date.today()
    ks = _otrosi_ks_fila(df, idx)

    if ks:
        # Captura de bases (una sola vez por fila).
        for base_col, real_col in (("value_base", "value"),
                                   ("contract_time_base", "contract_time"),
                                   ("end_date_base", "end_date")):
            cur_base = df.at[idx, base_col] if base_col in df.columns else None
            if base_col not in df.columns or pd.isna(cur_base) or str(cur_base).strip().lower() in ("", "nan", "none"):
                cur_real = df.at[idx, real_col] if real_col in df.columns else ""
                _set_cell(df, idx, base_col, "" if pd.isna(cur_real) else str(cur_real))

        # VALUE consolidado (solo si algún otrosí adiciona valor).
        add_val = 0
        for k in ks:
            adic = str(df.at[idx, f"adiciona_valor_otrosi_{k}"] if f"adiciona_valor_otrosi_{k}" in df.columns else "").strip().lower()
            if adic in ("sí", "si"):
                add_val += int(_monto_a_numero(df.at[idx, f"valor_otrosi_{k}"]) or 0)
        base_val = _monto_a_numero(df.at[idx, "value_base"])
        if add_val > 0 and str(base_val).strip() != "":
            _set_cell(df, idx, "value", formatear_moneda(int(base_val) + add_val))

        # END_DATE consolidado = max(base, fines de otrosíes).
        fines = []
        b = _fecha_iso(df.at[idx, "end_date_base"])
        if re.match(r"\d{4}-\d{2}-\d{2}", str(b)):
            fines.append(b)
        for k in ks:
            f = _fecha_iso(df.at[idx, f"fecha_fin_otrosi_{k}"]) if f"fecha_fin_otrosi_{k}" in df.columns else ""
            if re.match(r"\d{4}-\d{2}-\d{2}", str(f)):
                fines.append(f)
        if fines:
            _set_cell(df, idx, "end_date", max(fines))

        # CONTRACT_TIME consolidado = meses_base + Σ meses de otrosíes.
        base_m = _parse_meses(df.at[idx, "contract_time_base"])
        if base_m is not None:
            add_m = sum((_parse_meses(df.at[idx, f"duracion_otrosi_{k}"]) or 0) for k in ks)
            _set_cell(df, idx, "contract_time", f"{base_m + add_m} meses ({base_m} originales + {add_m} de otrosíes)")

    # STATUS (foto del momento), salvo estados protegidos.
    estado = str(df.at[idx, "contract_status"] if "contract_status" in df.columns else "").strip()
    if estado.lower() not in _ESTADOS_PROTEGIDOS:
        nuevo = _estado_por_fechas(
            _fecha_iso(df.at[idx, "start_date"]) if "start_date" in df.columns else "",
            _fecha_iso(df.at[idx, "end_date"]) if "end_date" in df.columns else "",
            hoy,
        )
        if nuevo:
            _set_cell(df, idx, "contract_status", nuevo)
    return df


def _row_para_edicion(row):
    """Convierte una fila del Excel en un dict apto para pre-llenar el formulario."""
    datos = {}
    for k, v in row.items():
        if pd.isna(v):
            datos[k] = ""
        elif k in DATE_FIELDS:
            datos[k] = _fecha_iso(v)
        elif k in NUMERIC_FIELDS:
            datos[k] = _monto_a_numero(v)
        else:
            datos[k] = str(v)
    return datos


def _fila_datos_para_documento(row):
    """Convierte una fila del Excel en el dict 'datos' que espera un generador PDF/Word.

    A diferencia de '_row_para_edicion' (que des-formatea montos para los <input>),
    aquí se CONSERVAN los valores tal como se guardaron (montos ya en cifra+letras),
    para que el Word regenerado reproduzca exactamente el mismo contenido que el PDF.
    Solo se normalizan las fechas a 'AAAA-MM-DD' y los NaN a cadena vacía.
    """
    datos = {}
    for k, v in row.items():
        if pd.isna(v):
            datos[k] = ""
        elif k in DATE_FIELDS:
            datos[k] = _fecha_iso(v)
        else:
            datos[k] = str(v)
    return datos


def _generar_word_best_effort(generar_pdf_func, datos, nombre_docx):
    """Genera el .docx paralelo a un documento (acta/otrosí) sin romper el flujo.

    Se invoca justo después de generar el PDF, con los MISMOS 'datos', para que cada
    documento tenga también su versión Word descargable desde la tabla. Reutiliza el
    contenido del generador PDF (replay), de modo que Word y PDF nunca divergen.
    Cualquier fallo (p. ej. falta 'python-docx') se registra en consola y se ignora:
    NUNCA interrumpe el guardado ni genera un error 500.
    """
    if not nombre_docx:
        return
    try:
        generar_docx_desde_pdf(generar_pdf_func, datos, nombre_docx)
    except Exception as e:
        print(f"[Word] No se pudo generar '{nombre_docx}' ({type(e).__name__}): {e}")

# --- Traducción VISUAL de columnas (solo para la interfaz web) ---
# IMPORTANTE: este mapeo NO altera las claves internas ni las columnas del
# Excel; únicamente traduce las etiquetas mostradas en la tabla/ficha web.
# Las claves aquí son los nombres internos reales (los del Excel/formularios).
COLUMN_LABELS = {
    "contract_number": "Número de Contrato",
    "contract_date": "Fecha de Contrato",
    "employer_name": "Nombre del Contratante",
    "employer_nit": "NIT del Contratante",
    "legal_representative": "Representante Legal Contratante",
    "legal_representative_id": "C.C. Rep. Legal Contratante",
    "employer_address": "Dirección del Contratante",
    "employer_email": "Correo del Contratante",
    "contractor_name": "Nombre del Contratista",
    "contractor_id": "NIT / C.C. del Contratista",
    "legal_representative_contractor": "Representante Legal Contratista",
    "legal_representative_contractor_id": "C.C. Rep. Legal Contratista",
    "contractor_address": "Dirección del Contratista",
    "contractor_phone": "Teléfono del Contratista",
    "contractor_email": "Correo del Contratista",
    "contract_object": "Objeto del Contrato",
    "project_name": "Nombre del Proyecto / Obra",
    "project_city": "Ciudad del Proyecto",
    "value": "Valor del Contrato",
    "payment_frequency": "Forma de Pago",
    "contract_time": "Duración del Contrato",
    "start_date": "Fecha de Inicio",
    "end_date": "Fecha de Finalización",
    "warranties_cum": "Póliza de Cumplimiento",
    "warranties_ant": "Póliza Buen Manejo del Anticipo",
    "warranties_amp_sal": "Póliza Salarios y Prestaciones",
    "warranties_rce": "Póliza Resp. Civil Extracontractual",
    "warranties_cal": "Póliza de Calidad",
    "warranties_other": "Otras Garantías",
    "advance_value": "Valor del Anticipo",
    "offer": "Oferta / Propuesta",
    "special_observations": "Observaciones Especiales",
    "tipo_contrato": "Tipo de Contrato",
    "signature_date": "Fecha de Firma",
    "objeto_otrosi": "Objeto del Otrosí",
    "valor_otrosi": "Valor del Otrosí",
    "adiciona_valor_otrosi": "¿Adiciona Valor? (Otrosí)",
    "duracion_otrosi": "Duración del Otrosí",
    "observaciones_otrosi": "Observaciones del Otrosí",
    "parcelacion": "Parcelación",
    "lote": "Lote",
    "area_m2": "Área (m²)",
    "license_resolution": "Resolución de Licencia",
    "license_date": "Fecha de Licencia",
    "license_authority": "Autoridad de Licencia",
    "value_per_m2": "Valor por m²",
    "monthly_payment": "Canon Mensual",
    "num_installments": "Número de Cuotas",
    "signing_city": "Ciudad de Firma",
    "contract_status": "Estado del contrato",
    "acta_inicio_date": "Fecha de Acta de Inicio",
    "suspension_inicio": "Fecha Inicio Suspensión",
    "suspension_fin": "Fecha Fin Suspensión",
    "valor_ejecutado": "Valor Ejecutado a la Fecha",
    "porcentaje_avance": "% de Avance de Obra",
    "motivo_suspension": "Motivo de la Suspensión",
    "acta_liquidacion": "Acta de Liquidación",
    "fecha_suspension": "Fecha Suspensión",
    "fecha_reinicio": "Fecha Reinicio",
    "fecha_terminacion": "Fecha Terminación",
    "motivo_terminacion": "Motivo de Terminación",
    # --- Campos específicos del Contrato de Transporte de Material ---
    "contract_year": "Año del Contrato",
    "num_copies": "Número de Ejemplares",
    "employer_domicile": "Domicilio Principal del Contratante",
    "employer_city": "Ciudad de Notificación del Contratante",
    "employer_phone": "Teléfono del Contratante",
    "contractor_domicile": "Domicilio Principal del Transportador",
    "contractor_contact": "Persona de Contacto (Transportador)",
    "contractor_city": "Ciudad de Notificación del Transportador",
    "framework_contract": "Contrato Marco de Origen",
    "pickup_delivery_sites": "Sitios de Recogida y Entrega",
    "bilateral_liquidation_term": "Plazo de Liquidación Bilateral",
    "unilateral_liquidation_term": "Plazo de Liquidación Unilateral",
    "billing_unit_iva": "Modalidad y Régimen de IVA",
    "payment_term_days": "Plazo de Pago (tras radicación)",
    "retention_guarantee": "Retegarantía",
    "max_vehicle_age": "Antigüedad Máxima de Vehículos",
    "delay_fine_rate": "Multa Diaria por Retraso",
    "siso_maap_fine_rate": "Multas SISO / MAAP",
    "penal_clause_rate": "Cláusula Penal (%)",
    "contract_annexes": "Anexos del Contrato",
}

# Prefijo del PDF del Acta de Inicio (debe coincidir con el generador acta_inicio_pdf.py).
ACTA_PDF_PREFIX = "Acta_Inicio_"


def _acta_filename_para(contract_number):
    """Devuelve el nombre de archivo PDF esperado del Acta de Inicio de una fila, o None."""
    num = _normalizar_numero(contract_number)
    if not num:
        return None
    return f"{ACTA_PDF_PREFIX}{num}.pdf"


# Prefijo del PDF del Acta de Suspensión (debe coincidir con suspension_pdf.py).
SUSPENSION_PDF_PREFIX = "Suspensión_contrato_"


def _suspension_filename_para(contract_number):
    """Devuelve el nombre de archivo PDF esperado del Acta de Suspensión de una fila, o None."""
    num = _normalizar_numero(contract_number)
    if not num:
        return None
    return f"{SUSPENSION_PDF_PREFIX}{num}.pdf"


# Prefijo del PDF del Acta de Liquidación (debe coincidir con acta_liquidacion_pdf.py).
ACTA_LIQ_PDF_PREFIX = "Acta_Liquidacion_"


def _acta_liq_filename_para(contract_number):
    """Devuelve el nombre de archivo PDF esperado del Acta de Liquidación de una fila, o None."""
    num = _normalizar_numero(contract_number)
    if not num:
        return None
    return f"{ACTA_LIQ_PDF_PREFIX}{num}.pdf"


# Columnas crudas del historial de Otrosíes (legadas y numeradas) que se consolidan en
# una sola columna 'Otrosíes' en la tabla web, por lo que se OCULTAN del listado dinámico.
_OTROSI_COL_RE = re.compile(r"^(objeto|modifica_objeto|valor|duracion|observaciones|adiciona_valor|fecha|fecha_inicio|fecha_fin)_otrosi(_\d+)?$")


def _otrosi_filename_para(contract_number, n):
    """Nombre del PDF de un Otrosí numerado: 'Otrosi_<numero>_<n>.pdf' (o None si no aplica)."""
    num = _normalizar_numero(contract_number)
    if not num:
        return None
    return f"Otrosi_{num}_{n}.pdf"


def _siguiente_num_otrosi_rec(rec):
    """Siguiente consecutivo de Otrosí a partir de un registro (dict) de fila.

    Espejo de '_siguiente_num_otrosi' (que opera sobre df+idx): cuenta las columnas
    'objeto_otrosi_<N>' con valor no vacío y devuelve max(N)+1 (1 si no hay ninguno)."""
    max_n = 0
    for k, v in rec.items():
        m = re.match(r"^objeto_otrosi_(\d+)$", str(k))
        if m and str(v).strip().lower() not in ("", "nan", "none"):
            max_n = max(max_n, int(m.group(1)))
    return max_n + 1


def _otrosi_nums_en_fila(rec):
    """Devuelve la lista ordenada de números de Otrosí presentes (con valor) en una fila."""
    nums = []
    for k, v in rec.items():
        m = re.match(r"^objeto_otrosi_(\d+)$", str(k))
        if m and str(v).strip().lower() not in ("", "nan", "none"):
            nums.append(int(m.group(1)))
    return sorted(nums)


def _reordenar_columnas_fechas(df, ref="contract_time", nuevas=("start_date", "end_date", "acta_inicio_date")):
    """Ubica las columnas indicadas en 'nuevas' inmediatamente después de la columna 'ref'.

    Garantiza que las columnas existan (creándolas vacías si es necesario) y devuelve
    el DataFrame con el nuevo orden de columnas, preservando el resto del esquema.
    """
    for col in nuevas:
        if col not in df.columns:
            df[col] = ""
    cols = [c for c in df.columns if c not in nuevas]
    if ref in cols:
        idx = cols.index(ref) + 1
        for i, col in enumerate(nuevas):
            cols.insert(idx + i, col)
    else:
        cols.extend(nuevas)
    return df[cols]


@app.context_processor
def inject_alertas_vencimiento():
    """Pone a disposición de TODAS las plantillas la lista de contratos próximos a vencer.

    Reutiliza la misma regla de negocio del semáforo ('fila-por-vencer': activo, no
    suspendido/finalizado/liquidado y con 1..10 días para la fecha de finalización).
    Lee 'contracts.xlsx' de forma segura; ante cualquier fallo o fecha irregular devuelve
    una lista vacía para no romper el renderizado de ninguna página.
    """
    alertas = []
    excel_file = "contracts.xlsx"
    try:
        if os.path.exists(excel_file):
            df = pd.read_excel(excel_file).fillna("")
            hoy = date.today()
            for rec in df.to_dict(orient="records"):
                if _clase_fila_semaforo(rec.get("contract_status", ""), rec.get("end_date", "")) != "fila-por-vencer":
                    continue
                # Días restantes (la regla ya garantiza una fecha válida 1..10).
                dias = ""
                m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(_fecha_iso(rec.get("end_date", ""))))
                if m:
                    try:
                        dias = (date(int(m.group(1)), int(m.group(2)), int(m.group(3))) - hoy).days
                    except ValueError:
                        dias = ""
                # Fecha del contrato: 'contract_date' o, si no existe, 'signature_date' (prestación).
                fecha_contrato = _fecha_iso(rec.get("contract_date", "")) or _fecha_iso(rec.get("signature_date", ""))
                alertas.append({
                    "numero": _normalizar_numero(rec.get("contract_number", "")),
                    "fecha_contrato": fecha_contrato,
                    "contratista": str(rec.get("contractor_name", "") or ""),
                    "fecha_vencimiento": _fecha_iso(rec.get("end_date", "")),
                    "dias": dias,
                })
            # Ordena por urgencia (menos días primero).
            alertas.sort(key=lambda a: a["dias"] if isinstance(a["dias"], int) else 999)
    except Exception as e:
        print(f"[Alerta vencimiento] No se pudo calcular el listado: {e}")
        alertas = []
    return {"alertas_vencimiento": alertas, "alertas_vencimiento_count": len(alertas)}


@app.context_processor
def inject_reciente_contrato():
    """Pone a disposición de TODAS las plantillas el contrato MÁS RECIENTEMENTE GENERADO,
    con su año, para que el usuario sepa cuál fue el último creado y cuál consecutivo sigue.

    Criterio: la ÚLTIMA fila registrada en 'contracts.xlsx' (orden de creación: las filas
    nuevas se agregan al final). Si la última no tiene número, se toma la última fila con
    número (de abajo hacia arriba), evitando que un número alto antiguo confunda. El año se
    extrae de ese mismo contrato: 'contract_date' -> 'signature_date' -> 'start_date' ->
    'end_date'. Lectura segura; sin contratos o ante error devuelve None (nunca rompe).
    """
    excel_file = "contracts.xlsx"
    try:
        if not os.path.exists(excel_file):
            return {"reciente_contrato": None}
        df = pd.read_excel(excel_file).fillna("")
        if df.empty or "contract_number" not in df.columns:
            return {"reciente_contrato": None}
        # Recorre de la última fila hacia la primera y toma la primera con número no vacío.
        mejor_rec, mejor_numero = None, None
        for rec in reversed(df.to_dict(orient="records")):
            numero = _normalizar_numero(rec.get("contract_number", ""))
            if numero:
                mejor_rec, mejor_numero = rec, numero
                break
        if mejor_rec is None:
            return {"reciente_contrato": None}
        anio = ""
        for campo in ("contract_date", "signature_date", "start_date", "end_date"):
            m = re.search(r"(\d{4})", str(_fecha_iso(mejor_rec.get(campo, ""))))
            if m:
                anio = m.group(1)
                break
        return {"reciente_contrato": {"numero": mejor_numero, "anio": anio}}
    except Exception as e:
        print(f"[Reciente contrato] No se pudo calcular: {e}")
        return {"reciente_contrato": None}


@app.route("/")
def index():
    return render_template("index.html")

# --- Rutas para mostrar formularios ---
@app.route("/contrato/obra")
def contrato_obra_form(): # Renombrado para claridad (form)
    return render_template("form_obra.html")

# --- PRE-LLENADO AUTOMÁTICO DESDE PLANTILLA WORD (solo Obra Civil) ---

@app.route("/descargar_plantilla_obra")
def descargar_plantilla_obra():
    """Genera y descarga la plantilla Word 'Solicitud_Contrato_Obra_Civil.docx'.

    El documento se construye en memoria a partir de la lista de campos oficial
    (pdf_generators/plantilla_obra.py), de modo que SIEMPRE refleja los campos
    exactos que exige el formulario de Obra Civil.
    """
    try:
        buffer = io.BytesIO()
        generar_plantilla_obra(buffer)
        buffer.seek(0)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=PLANTILLA_OBRA_NOMBRE,
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    except ImportError:
        return (
            "No se pudo generar la plantilla: falta la librería 'python-docx' "
            "(pip install -r requirements.txt).",
            500,
        )
    except Exception as e:
        return f"No se pudo generar la plantilla de Word: {e}", 500


@app.route("/cargar_word_obra", methods=["POST"])
def cargar_word_obra():
    """Lee un .docx diligenciado y RE-RENDERIZA el formulario de Obra Civil pre-llenado.

    IMPORTANTE: este endpoint NO guarda nada en 'contracts.xlsx' ni genera el PDF.
    Solo extrae los datos del Word y los devuelve al formulario para que el usuario
    los revise, corrija si hace falta y luego pulse "Generar Contrato PDF".
    """
    archivo = request.files.get("archivo_word")
    if archivo is None or not archivo.filename:
        return render_template(
            "form_obra.html",
            prefill_msg="No se seleccionó ningún archivo. Elija un documento .docx y vuelva a intentarlo.",
            prefill_cat="warning",
        )
    if not archivo.filename.lower().endswith(".docx"):
        return render_template(
            "form_obra.html",
            prefill_msg="El archivo debe tener formato Word (.docx). Descargue la plantilla y vuelva a intentarlo.",
            prefill_cat="warning",
        )

    try:
        datos = extraer_datos_obra(archivo.stream)
    except ImportError:
        return render_template(
            "form_obra.html",
            prefill_msg="No se pudo leer el Word: falta la librería 'python-docx' (pip install -r requirements.txt).",
            prefill_cat="danger",
        )
    except Exception as e:
        return render_template(
            "form_obra.html",
            prefill_msg=f"No se pudo leer el archivo de Word. Verifique que use la plantilla oficial. Detalle: {e}",
            prefill_cat="danger",
        )

    if not datos:
        return render_template(
            "form_obra.html",
            prefill_msg="No se encontraron datos diligenciados en el documento. "
                        "Asegúrese de llenar la columna derecha de la tabla sin alterar la izquierda.",
            prefill_cat="warning",
        )

    return render_template(
        "form_obra.html",
        datos=datos,
        prefill_msg=f"Se cargaron {len(datos)} campos desde el Word. "
                    "Revise y corrija lo necesario; nada se ha guardado todavía. "
                    "Pulse \"Generar Contrato PDF\" para registrar el contrato.",
        prefill_cat="success",
    )

@app.route("/contrato/construccion")
def contrato_construccion_form():
    return render_template("form_construccion.html")

# --- PRE-LLENADO AUTOMÁTICO DESDE PLANTILLA WORD (solo Construcción) ---

@app.route("/descargar_plantilla_construccion")
def descargar_plantilla_construccion():
    """Genera y descarga la plantilla Word 'Solicitud_Contrato_Construccion.docx'.

    El documento se construye en memoria a partir de la lista de campos oficial
    (pdf_generators/plantilla_construccion.py), de modo que SIEMPRE refleja los
    campos exactos que exige el formulario de Construcción.
    """
    try:
        buffer = io.BytesIO()
        generar_plantilla_construccion(buffer)
        buffer.seek(0)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=PLANTILLA_CONSTRUCCION_NOMBRE,
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    except ImportError:
        return (
            "No se pudo generar la plantilla: falta la librería 'python-docx' "
            "(pip install -r requirements.txt).",
            500,
        )
    except Exception as e:
        return f"No se pudo generar la plantilla de Word: {e}", 500


@app.route("/cargar_word_construccion", methods=["POST"])
def cargar_word_construccion():
    """Lee un .docx diligenciado y RE-RENDERIZA el formulario de Construcción pre-llenado.

    IMPORTANTE: este endpoint NO guarda nada en 'contracts.xlsx' ni genera el PDF.
    Solo extrae los datos del Word y los devuelve al formulario para que el usuario
    los revise, corrija si hace falta y luego pulse "Generar Contrato PDF".
    """
    archivo = request.files.get("archivo_word")
    if archivo is None or not archivo.filename:
        return render_template(
            "form_construccion.html",
            prefill_msg="No se seleccionó ningún archivo. Elija un documento .docx y vuelva a intentarlo.",
            prefill_cat="warning",
        )
    if not archivo.filename.lower().endswith(".docx"):
        return render_template(
            "form_construccion.html",
            prefill_msg="El archivo debe tener formato Word (.docx). Descargue la plantilla y vuelva a intentarlo.",
            prefill_cat="warning",
        )

    try:
        datos = extraer_datos_construccion(archivo.stream)
    except ImportError:
        return render_template(
            "form_construccion.html",
            prefill_msg="No se pudo leer el Word: falta la librería 'python-docx' (pip install -r requirements.txt).",
            prefill_cat="danger",
        )
    except Exception as e:
        return render_template(
            "form_construccion.html",
            prefill_msg=f"No se pudo leer el archivo de Word. Verifique que use la plantilla oficial. Detalle: {e}",
            prefill_cat="danger",
        )

    if not datos:
        return render_template(
            "form_construccion.html",
            prefill_msg="No se encontraron datos diligenciados en el documento. "
                        "Asegúrese de llenar la columna derecha de la tabla sin alterar la izquierda.",
            prefill_cat="warning",
        )

    return render_template(
        "form_construccion.html",
        datos=datos,
        prefill_msg=f"Se cargaron {len(datos)} campos desde el Word. "
                    "Revise y corrija lo necesario; nada se ha guardado todavía. "
                    "Pulse \"Generar Contrato PDF\" para registrar el contrato.",
        prefill_cat="success",
    )

@app.route("/contrato/suministro_instalacion")
def contrato_suministro_form(): # Renombrado para claridad (form)
    return render_template("form_suministro.html")

# --- PRE-LLENADO AUTOMÁTICO DESDE PLANTILLA WORD (solo Suministro e Instalación) ---

@app.route("/descargar_plantilla_suministro")
def descargar_plantilla_suministro():
    """Genera y descarga la plantilla Word 'Solicitud_Contrato_Suministro_Instalacion.docx'.

    El documento se construye en memoria a partir de la lista de campos oficial
    (pdf_generators/plantilla_suministro.py), de modo que SIEMPRE refleja los campos
    exactos que exige el formulario de Suministro e Instalación.
    """
    try:
        buffer = io.BytesIO()
        generar_plantilla_suministro(buffer)
        buffer.seek(0)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=PLANTILLA_SUMINISTRO_NOMBRE,
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    except ImportError:
        return (
            "No se pudo generar la plantilla: falta la librería 'python-docx' "
            "(pip install -r requirements.txt).",
            500,
        )
    except Exception as e:
        return f"No se pudo generar la plantilla de Word: {e}", 500


@app.route("/cargar_word_suministro", methods=["POST"])
def cargar_word_suministro():
    """Lee un .docx diligenciado y RE-RENDERIZA el formulario de Suministro pre-llenado.

    IMPORTANTE: este endpoint NO guarda nada en 'contracts.xlsx' ni genera el PDF.
    Solo extrae los datos del Word y los devuelve al formulario para que el usuario
    los revise, corrija si hace falta y luego pulse "Generar Contrato PDF".
    """
    archivo = request.files.get("archivo_word")
    if archivo is None or not archivo.filename:
        return render_template(
            "form_suministro.html",
            prefill_msg="No se seleccionó ningún archivo. Elija un documento .docx y vuelva a intentarlo.",
            prefill_cat="warning",
        )
    if not archivo.filename.lower().endswith(".docx"):
        return render_template(
            "form_suministro.html",
            prefill_msg="El archivo debe tener formato Word (.docx). Descargue la plantilla y vuelva a intentarlo.",
            prefill_cat="warning",
        )

    try:
        datos = extraer_datos_suministro(archivo.stream)
    except ImportError:
        return render_template(
            "form_suministro.html",
            prefill_msg="No se pudo leer el Word: falta la librería 'python-docx' (pip install -r requirements.txt).",
            prefill_cat="danger",
        )
    except Exception as e:
        return render_template(
            "form_suministro.html",
            prefill_msg=f"No se pudo leer el archivo de Word. Verifique que use la plantilla oficial. Detalle: {e}",
            prefill_cat="danger",
        )

    if not datos:
        return render_template(
            "form_suministro.html",
            prefill_msg="No se encontraron datos diligenciados en el documento. "
                        "Asegúrese de llenar la columna derecha de la tabla sin alterar la izquierda.",
            prefill_cat="warning",
        )

    return render_template(
        "form_suministro.html",
        datos=datos,
        prefill_msg=f"Se cargaron {len(datos)} campos desde el Word. "
                    "Revise y corrija lo necesario; nada se ha guardado todavía. "
                    "Pulse \"Generar Contrato PDF\" para registrar el contrato.",
        prefill_cat="success",
    )

@app.route("/contrato/prestacion") # NUEVA RUTA PARA MOSTRAR FORMULARIO DE PRESTACIÓN
def contrato_prestacion_form():
    return render_template("form_prestacion.html")

# --- PRE-LLENADO AUTOMÁTICO DESDE PLANTILLA WORD (solo Prestación de Servicios) ---

@app.route("/descargar_plantilla_prestacion")
def descargar_plantilla_prestacion():
    """Genera y descarga la plantilla Word 'Solicitud_Contrato_Prestacion_Servicios.docx'.

    El documento se construye en memoria a partir de la lista de campos oficial
    (pdf_generators/plantilla_prestacion.py), de modo que SIEMPRE refleja los campos
    exactos que exige el formulario de Prestación de Servicios.
    """
    try:
        buffer = io.BytesIO()
        generar_plantilla_prestacion(buffer)
        buffer.seek(0)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=PLANTILLA_PRESTACION_NOMBRE,
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    except ImportError:
        return (
            "No se pudo generar la plantilla: falta la librería 'python-docx' "
            "(pip install -r requirements.txt).",
            500,
        )
    except Exception as e:
        return f"No se pudo generar la plantilla de Word: {e}", 500


@app.route("/cargar_word_prestacion", methods=["POST"])
def cargar_word_prestacion():
    """Lee un .docx diligenciado y RE-RENDERIZA el formulario de Prestación pre-llenado.

    IMPORTANTE: este endpoint NO guarda nada en 'contracts.xlsx' ni genera el PDF.
    Solo extrae los datos del Word y los devuelve al formulario para que el usuario
    los revise, corrija si hace falta y luego pulse "Generar Contrato PDF".
    """
    archivo = request.files.get("archivo_word")
    if archivo is None or not archivo.filename:
        return render_template(
            "form_prestacion.html",
            prefill_msg="No se seleccionó ningún archivo. Elija un documento .docx y vuelva a intentarlo.",
            prefill_cat="warning",
        )
    if not archivo.filename.lower().endswith(".docx"):
        return render_template(
            "form_prestacion.html",
            prefill_msg="El archivo debe tener formato Word (.docx). Descargue la plantilla y vuelva a intentarlo.",
            prefill_cat="warning",
        )

    try:
        datos = extraer_datos_prestacion(archivo.stream)
    except ImportError:
        return render_template(
            "form_prestacion.html",
            prefill_msg="No se pudo leer el Word: falta la librería 'python-docx' (pip install -r requirements.txt).",
            prefill_cat="danger",
        )
    except Exception as e:
        return render_template(
            "form_prestacion.html",
            prefill_msg=f"No se pudo leer el archivo de Word. Verifique que use la plantilla oficial. Detalle: {e}",
            prefill_cat="danger",
        )

    if not datos:
        return render_template(
            "form_prestacion.html",
            prefill_msg="No se encontraron datos diligenciados en el documento. "
                        "Asegúrese de llenar la columna derecha de la tabla sin alterar la izquierda.",
            prefill_cat="warning",
        )

    return render_template(
        "form_prestacion.html",
        datos=datos,
        prefill_msg=f"Se cargaron {len(datos)} campos desde el Word. "
                    "Revise y corrija lo necesario; nada se ha guardado todavía. "
                    "Pulse \"Generar Contrato PDF\" para registrar el contrato.",
        prefill_cat="success",
    )

@app.route("/contrato/orden_servicio")
def contrato_orden_servicio_form():
    return render_template("form_orden_servicio.html")

# --- PRE-LLENADO AUTOMÁTICO DESDE PLANTILLA WORD (solo Orden de Servicio) ---

@app.route("/descargar_plantilla_orden_servicio")
def descargar_plantilla_orden_servicio():
    """Genera y descarga la plantilla Word 'Solicitud_Orden_Servicio.docx'.

    El documento se construye en memoria a partir de la lista de campos oficial
    (pdf_generators/plantilla_orden_servicio.py), de modo que SIEMPRE refleja los
    campos exactos que exige el formulario de Orden de Servicio.
    """
    try:
        buffer = io.BytesIO()
        generar_plantilla_orden_servicio(buffer)
        buffer.seek(0)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=PLANTILLA_ORDEN_NOMBRE,
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    except ImportError:
        return (
            "No se pudo generar la plantilla: falta la librería 'python-docx' "
            "(pip install -r requirements.txt).",
            500,
        )
    except Exception as e:
        return f"No se pudo generar la plantilla de Word: {e}", 500


@app.route("/cargar_word_orden_servicio", methods=["POST"])
def cargar_word_orden_servicio():
    """Lee un .docx diligenciado y RE-RENDERIZA el formulario de Orden de Servicio pre-llenado.

    IMPORTANTE: este endpoint NO guarda nada en 'contracts.xlsx' ni genera el PDF.
    Solo extrae los datos del Word y los devuelve al formulario para que el usuario
    los revise, corrija si hace falta y luego pulse "Generar Orden de Servicio PDF".
    """
    archivo = request.files.get("archivo_word")
    if archivo is None or not archivo.filename:
        return render_template(
            "form_orden_servicio.html",
            prefill_msg="No se seleccionó ningún archivo. Elija un documento .docx y vuelva a intentarlo.",
            prefill_cat="warning",
        )
    if not archivo.filename.lower().endswith(".docx"):
        return render_template(
            "form_orden_servicio.html",
            prefill_msg="El archivo debe tener formato Word (.docx). Descargue la plantilla y vuelva a intentarlo.",
            prefill_cat="warning",
        )

    try:
        datos = extraer_datos_orden_servicio(archivo.stream)
    except ImportError:
        return render_template(
            "form_orden_servicio.html",
            prefill_msg="No se pudo leer el Word: falta la librería 'python-docx' (pip install -r requirements.txt).",
            prefill_cat="danger",
        )
    except Exception as e:
        return render_template(
            "form_orden_servicio.html",
            prefill_msg=f"No se pudo leer el archivo de Word. Verifique que use la plantilla oficial. Detalle: {e}",
            prefill_cat="danger",
        )

    if not datos:
        return render_template(
            "form_orden_servicio.html",
            prefill_msg="No se encontraron datos diligenciados en el documento. "
                        "Asegúrese de llenar la columna derecha de la tabla sin alterar la izquierda.",
            prefill_cat="warning",
        )

    return render_template(
        "form_orden_servicio.html",
        datos=datos,
        prefill_msg=f"Se cargaron {len(datos)} campos desde el Word. "
                    "Revise y corrija lo necesario; nada se ha guardado todavía. "
                    "Pulse \"Generar Orden de Servicio PDF\" para registrar el documento.",
        prefill_cat="success",
    )

@app.route("/contrato/transporte")
def contrato_transporte_form():
    return render_template("form_transporte.html")

# --- PRE-LLENADO AUTOMÁTICO DESDE PLANTILLA WORD (solo Transporte de Material) ---

@app.route("/descargar_plantilla_transporte")
def descargar_plantilla_transporte():
    """Genera y descarga la plantilla Word 'Solicitud_Contrato_Transporte_Material.docx'.

    El documento se construye en memoria a partir de la lista de campos oficial
    (pdf_generators/plantilla_transporte.py), de modo que SIEMPRE refleja los campos
    exactos que exige el formulario de Transporte de Material.
    """
    try:
        buffer = io.BytesIO()
        generar_plantilla_transporte(buffer)
        buffer.seek(0)
        return send_file(
            buffer,
            as_attachment=True,
            download_name=PLANTILLA_TRANSPORTE_NOMBRE,
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
    except ImportError:
        return (
            "No se pudo generar la plantilla: falta la librería 'python-docx' "
            "(pip install -r requirements.txt).",
            500,
        )
    except Exception as e:
        return f"No se pudo generar la plantilla de Word: {e}", 500


@app.route("/cargar_word_transporte", methods=["POST"])
def cargar_word_transporte():
    """Lee un .docx diligenciado y RE-RENDERIZA el formulario de Transporte pre-llenado.

    IMPORTANTE: este endpoint NO guarda nada en 'contracts.xlsx' ni genera el PDF.
    Solo extrae los datos del Word y los devuelve al formulario para que el usuario
    los revise, corrija si hace falta y luego pulse "Generar Contrato PDF".
    """
    archivo = request.files.get("archivo_word")
    if archivo is None or not archivo.filename:
        return render_template(
            "form_transporte.html",
            prefill_msg="No se seleccionó ningún archivo. Elija un documento .docx y vuelva a intentarlo.",
            prefill_cat="warning",
        )
    if not archivo.filename.lower().endswith(".docx"):
        return render_template(
            "form_transporte.html",
            prefill_msg="El archivo debe tener formato Word (.docx). Descargue la plantilla y vuelva a intentarlo.",
            prefill_cat="warning",
        )

    try:
        datos = extraer_datos_transporte(archivo.stream)
    except ImportError:
        return render_template(
            "form_transporte.html",
            prefill_msg="No se pudo leer el Word: falta la librería 'python-docx' (pip install -r requirements.txt).",
            prefill_cat="danger",
        )
    except Exception as e:
        return render_template(
            "form_transporte.html",
            prefill_msg=f"No se pudo leer el archivo de Word. Verifique que use la plantilla oficial. Detalle: {e}",
            prefill_cat="danger",
        )

    if not datos:
        return render_template(
            "form_transporte.html",
            prefill_msg="No se encontraron datos diligenciados en el documento. "
                        "Asegúrese de llenar la columna derecha de la tabla sin alterar la izquierda.",
            prefill_cat="warning",
        )

    return render_template(
        "form_transporte.html",
        datos=datos,
        prefill_msg=f"Se cargaron {len(datos)} campos desde el Word. "
                    "Revise y corrija lo necesario; nada se ha guardado todavía. "
                    "Pulse \"Generar Contrato PDF\" para registrar el contrato.",
        prefill_cat="success",
    )

@app.route("/contrato/otrosi")
def otrosi_form():
    # Leer el archivo Excel con los contratos
    excel_file = "contracts.xlsx"
    contratos = []
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file).fillna("")
            # Se adjunta a cada registro su índice de fila (para selección exacta sin
            # colisiones de número repetido) y el año del contrato (para el desplegable).
            for i, rec in enumerate(df.to_dict(orient="records")):
                rec["row_index"] = i
                rec["anio_contrato"] = _anio_de_contrato(rec)
                rec["siguiente_otrosi"] = _siguiente_num_otrosi_rec(rec)
                contratos.append(rec)
        except Exception as e:
            contratos = []
    # Renderiza el formulario y pasa la lista de contratos
    return render_template("form_otrosi.html", contratos=contratos)

@app.route("/contrato/acta_inicio")
def acta_inicio_form():
    """Muestra el formulario del Acta de Inicio con la lista de contratos existentes
    para seleccionar uno y cargar sus datos automáticamente."""
    excel_file = "contracts.xlsx"
    contratos = []
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file).fillna("")
            contratos = df.to_dict(orient="records")
        except Exception:
            contratos = []
    return render_template("form_acta_inicio.html", contratos=contratos)

@app.route("/contrato/suspension")
def suspension_form():
    """Muestra el formulario del Acta de Suspensión con la lista de contratos existentes
    para seleccionar uno y autocompletar sus datos."""
    excel_file = "contracts.xlsx"
    contratos = []
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file).fillna("")
            contratos = df.to_dict(orient="records")
        except Exception:
            contratos = []
    return render_template("form_suspension.html", contratos=contratos)

@app.route("/contrato/acta_liquidacion")
def acta_liquidacion_form():
    """Muestra el formulario del Acta de Liquidación Bilateral con la lista de contratos
    existentes para seleccionar uno y autocompletar sus datos."""
    excel_file = "contracts.xlsx"
    contratos = []
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file).fillna("")
            contratos = df.to_dict(orient="records")
        except Exception:
            contratos = []
    return render_template("form_acta_liquidacion.html", contratos=contratos)

# --- RUTA PARA LISTAR LOS CONTRATOS GENERADOS ---

@app.route('/tabla_contratos')
def tabla_contratos():
    excel_file = "contracts.xlsx"
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel('contracts.xlsx')
            if df.empty:
                return "El archivo de contratos está vacío."
            # Convertir NaT a string vacío o un placeholder si es necesario para la plantilla
            df = df.fillna('')
            # Garantiza que la columna 'Fecha de Acta de Inicio' exista y quede ubicada
            # junto a las demás fechas, aunque el Excel provenga de una versión anterior.
            df = _reordenar_columnas_fechas(df)
            # Garantiza que las columnas de suspensión existan para que sus dos columnas
            # ('Fecha Inicio/Fin Suspensión') siempre se muestren en la tabla.
            for _col in ("suspension_inicio", "suspension_fin"):
                if _col not in df.columns:
                    df[_col] = ""
            # Garantiza que la columna del Acta de Liquidación exista para que su columna
            # (fecha de emisión + botón) siempre se muestre en la tabla.
            if "acta_liquidacion" not in df.columns:
                df["acta_liquidacion"] = ""
            # Garantiza que las columnas del Acta de Reinicio existan para que siempre se
            # muestren en la tabla ('Fecha Suspensión' y 'Fecha Reinicio').
            for _col in ("fecha_suspension", "fecha_reinicio"):
                if _col not in df.columns:
                    df[_col] = ""
            # Garantiza que las columnas de Terminación existan para que siempre se muestren
            # en la tabla ('Fecha Terminación' y 'Motivo de Terminación').
            for _col in ("fecha_terminacion", "motivo_terminacion"):
                if _col not in df.columns:
                    df[_col] = ""
            records = df.to_dict(orient="records")
            # Índice real de fila (antes de ordenar) para acciones por fila exacta (p. ej.
            # editar un otrosí concreto). Se retira del dict al armar 'pdf_info' para que NO
            # aparezca como columna en la tabla.
            for _i, _r in enumerate(records):
                _r["__row_index"] = _i
            # Orden de PRESENTACIÓN (solo en memoria; NO reordena ni reescribe el Excel, ni
            # afecta el orden A..I de Google Sheets): por FECHA DE CONTRATO ascendente
            # (cronológico, más antiguo primero: 2024 -> 2025 -> 2026) y, a igualdad, por
            # número de contrato (natural) ascendente. Fechas vacías/no-ISO quedan al final.
            # 'pdf_info' se arma después, en este mismo orden.
            records.sort(key=lambda r: (
                _clave_fecha_orden(r.get("contract_date", "")),
                _clave_natural_contrato(r.get("contract_number", "")),
            ))
            # Columnas crudas del historial de Otrosíes que se ocultan del listado dinámico
            # (se muestran consolidadas en la columna 'Otrosíes').
            hidden_cols = [c for c in df.columns if _OTROSI_COL_RE.match(str(c)) or str(c) in _INTERNAL_COLS]
            # Info de acciones por fila (PDF + edición), en lista paralela a 'records'
            # para no añadir columnas a la tabla dinámica.
            pdf_info = []
            for rec in records:
                row_index = rec.pop("__row_index")   # se retira: NO se muestra como columna
                tipo = str(rec.get("tipo_contrato", "")).strip()
                fname = _pdf_filename_para(tipo, rec.get("contract_number", ""))
                numero = _normalizar_numero(rec.get("contract_number", ""))
                # Existencia de PDF robusta: busca en la subcarpeta de expediente '<n>_<anio>/'
                # y, como respaldo, en la raíz pdfs/ (contratos antiguos sin migrar).
                def _pdf_ok(fn, _rec=rec, _num=numero):
                    return bool(fn) and _resolver_pdf(
                        fn, _num, _rec.get("contract_date"), _rec.get("start_date"),
                        _rec.get("acta_inicio_date"),
                    ) is not None
                acta_fname = _acta_filename_para(rec.get("contract_number", ""))
                susp_fname = _suspension_filename_para(rec.get("contract_number", ""))
                liq_fname = _acta_liq_filename_para(rec.get("contract_number", ""))
                # Historial de Otrosíes de la fila: conteo + lista con enlace al PDF de cada uno.
                otrosi_nums = _otrosi_nums_en_fila(rec)
                otrosi_items = []
                for n in otrosi_nums:
                    ofn = _otrosi_filename_para(rec.get("contract_number", ""), n)
                    ofn_word = _pdf_a_docx(ofn)
                    otrosi_items.append({
                        "num": n,
                        "filename": ofn,
                        "exists": _pdf_ok(ofn),
                        "word_filename": ofn_word,
                        "word_exists": bool(ofn_word) and os.path.exists(os.path.join(DOCUMENTOS_WORD_DIR, ofn_word)),
                    })
                acta_word = _pdf_a_docx(acta_fname)
                susp_word = _pdf_a_docx(susp_fname)
                liq_word = _pdf_a_docx(liq_fname)
                pdf_info.append({
                    "filename": fname,
                    "exists": _pdf_ok(fname),
                    "numero": numero,
                    "row_class": _clase_fila_semaforo(
                        rec.get("contract_status", ""), rec.get("end_date", "")
                    ),
                    "editable": bool(numero) and tipo in EDIT_FORM_BY_TIPO,
                    # El contrato base se puede exportar a Word bajo demanda si su tipo
                    # tiene generador y tiene número (se regenera desde el Excel).
                    "word_contrato": bool(numero) and tipo in GEN_BY_TIPO,
                    "acta_filename": acta_fname,
                    "acta_exists": _pdf_ok(acta_fname),
                    "acta_word_filename": acta_word,
                    "acta_word_exists": bool(acta_word) and os.path.exists(os.path.join(DOCUMENTOS_WORD_DIR, acta_word)),
                    "susp_filename": susp_fname,
                    "susp_exists": _pdf_ok(susp_fname),
                    "susp_word_filename": susp_word,
                    "susp_word_exists": bool(susp_word) and os.path.exists(os.path.join(DOCUMENTOS_WORD_DIR, susp_word)),
                    "liq_filename": liq_fname,
                    "liq_exists": _pdf_ok(liq_fname),
                    "liq_word_filename": liq_word,
                    "liq_word_exists": bool(liq_word) and os.path.exists(os.path.join(DOCUMENTOS_WORD_DIR, liq_word)),
                    "otrosi_count": len(otrosi_items),
                    "otrosi_items": otrosi_items,
                    "row_index": row_index,
                })
            return render_template(
                "tabla_contratos.html",
                data=records,
                pdfs=pdf_info,
                labels=COLUMN_LABELS,
                hidden_cols=hidden_cols,
                estados=CONTRACT_STATUSES,
                estado_default=DEFAULT_CONTRACT_STATUS,
                mensaje=request.args.get("msg"),
                categoria=request.args.get("cat", "success"),
            )
        except Exception as e:
            return f"Error al leer el archivo Excel: {e}"
    return "No hay contratos registrados o el archivo no existe."

# --- RUTA PARA FORZAR LA SINCRONIZACIÓN MANUAL CON GOOGLE SHEETS ---

@app.route("/sync_sheets")
def sync_sheets():
    """Fuerza una sincronización completa de 'contracts.xlsx' con Google Sheets.

    Redirige de vuelta a la tabla con un mensaje que refleja el resultado:
    éxito (verde) o aviso (amarillo) si la sincronización se omitió por falta de
    'gspread'/credenciales. Nunca genera un error 500.
    """
    if not GOOGLE_SYNC_ENABLED:
        msg = "La sincronización con Google Sheets está desactivada (GOOGLE_SYNC_ENABLED=0)."
        cat = "warning"
    elif not _GSPREAD_AVAILABLE:
        msg = "No se pudo sincronizar: falta instalar la librería 'gspread' (pip install -r requirements.txt)."
        cat = "warning"
    elif not os.path.exists(GOOGLE_CREDENTIALS_FILE):
        msg = "No se pudo sincronizar: falta el archivo de credenciales 'credentials.json'. Consulta GOOGLE_SHEETS_SETUP.md."
        cat = "warning"
    elif sincronizar_google_sheets():
        msg = "Contratos sincronizados con Google Sheets correctamente."
        cat = "success"
    else:
        msg = "No se pudo sincronizar con Google Sheets. Revisa la consola, las credenciales y que la hoja esté compartida con la cuenta de servicio."
        cat = "danger"
    return redirect(url_for("tabla_contratos", msg=msg, cat=cat))

# --- RUTA PARA SERVIR/VER LOS PDF GENERADOS ---

@app.route("/ver_pdf/<path:filename>")
def ver_pdf(filename):
    """Sirve de forma segura un PDF de la carpeta 'pdfs/' para verlo en el navegador.

    'send_from_directory' evita el path traversal (rutas fuera de 'pdfs/').
    Si el archivo no existe, se informa al usuario sin generar un error 500.
    """
    # Resuelve la ubicación real: subcarpeta de expediente '<n>_<anio>/' primero y, como
    # respaldo, la raíz pdfs/ (contratos antiguos aún sin migrar). 'filename' se reduce a
    # su nombre base y 'send_from_directory' impide el path traversal.
    resuelto = _resolver_pdf(filename)
    if not resuelto:
        return "El PDF no se encuentra disponible.", 404
    directorio, base = resuelto
    try:
        # as_attachment=False -> se muestra en línea (nueva pestaña), no se descarga.
        return send_from_directory(directorio, base, as_attachment=False)
    except Exception:
        return "El PDF no se encuentra disponible.", 404

# --- RUTAS PARA DESCARGAR LOS DOCUMENTOS EN WORD (.docx) ---

@app.route("/ver_word/<path:filename>")
def ver_word(filename):
    """Descarga de forma segura un .docx de la carpeta 'documentos_word/'.

    'send_from_directory' evita el path traversal. Si el archivo no existe, se informa
    sin generar un error 500 (el documento se puede regenerar desde su formulario).
    """
    if not os.path.exists(os.path.join(DOCUMENTOS_WORD_DIR, filename)):
        return ("El documento Word no está disponible todavía. Genérelo desde el "
                "formulario correspondiente y vuelva a intentarlo."), 404
    try:
        return send_from_directory(DOCUMENTOS_WORD_DIR, filename, as_attachment=True)
    except Exception:
        return "El documento Word no se encuentra disponible.", 404


@app.route("/contrato_word/<contract_number>")
def contrato_word(contract_number):
    """Genera y descarga en Word (.docx) un contrato base a partir de su fila en el Excel.

    Se regenera BAJO DEMANDA reutilizando el MISMO contenido del generador PDF (replay),
    de modo que el Word y el PDF nunca divergen y siempre reflejan los datos actuales del
    Excel. Nunca produce un error 500: ante cualquier fallo informa con un mensaje claro.
    """
    excel_file = "contracts.xlsx"
    if not os.path.exists(excel_file):
        return "No hay contratos registrados o el archivo no existe.", 404

    try:
        df = pd.read_excel(excel_file)
    except Exception as e:
        return f"No se pudo leer el archivo de contratos: {e}", 400

    numeros_norm = df["contract_number"].apply(_normalizar_numero)
    mask = numeros_norm == _normalizar_numero(contract_number)
    if not mask.any():
        return "Error: No se encontró el contrato con ese número.", 404

    idx = df.index[mask][0]
    tipo = str(df.at[idx, "tipo_contrato"]).strip()
    generador = GEN_BY_TIPO.get(tipo)
    if not generador:
        return (f"El tipo de contrato '{tipo}' no admite exportación a Word.", 400)

    datos = _fila_datos_para_documento(df.loc[idx].to_dict())
    datos["contract_number"] = _normalizar_numero(df.at[idx, "contract_number"])
    nombre_docx = _pdf_a_docx(_pdf_filename_para(tipo, datos["contract_number"]))
    if not nombre_docx:
        return "No se pudo determinar el nombre del documento Word.", 400

    # Estos contratos se emiten en Word SIN el encabezado corporativo (logo + marca),
    # para mayor fidelidad con el PDF (arrancan directo con el título). Las actas por
    # replay conservan su encabezado.
    _tipos_sin_encabezado_word = {
        "Obra Civil", "Suministro e Instalación", "Prestación de Servicios",
        "Orden de Servicio", "Transporte de Material", "Construcción",
    }
    try:
        filepath = generar_docx_desde_pdf(
            generador, datos, nombre_docx,
            incluir_encabezado_corporativo=(tipo not in _tipos_sin_encabezado_word),
        )
    except ImportError:
        return ("No se pudo generar el Word: falta la librería 'python-docx' "
                "(pip install -r requirements.txt)."), 503
    except Exception as e:
        return f"No se pudo generar el documento Word: {e}", 400

    return send_file(
        filepath,
        as_attachment=True,
        download_name=os.path.basename(filepath),
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )

# --- RUTA PARA ACTUALIZAR EL ESTADO DE UN CONTRATO (AJAX) ---

@app.route("/update_contract_status", methods=["POST"])
def update_contract_status():
    """Actualiza únicamente la columna 'contract_status' de un contrato en el Excel.

    Recibe 'contract_number' y 'new_status' (form-encoded, vía AJAX) y guarda el
    nuevo estado en la fila correspondiente sin alterar las demás columnas.
    """
    contract_number = request.form.get("contract_number", "").strip()
    new_status = request.form.get("new_status", "").strip()

    if not contract_number:
        return jsonify(ok=False, error="Falta el número de contrato."), 400
    if new_status not in CONTRACT_STATUSES:
        return jsonify(ok=False, error="Estado no válido."), 400

    excel_file = "contracts.xlsx"
    if not os.path.exists(excel_file):
        return jsonify(ok=False, error="No existe el archivo de contratos."), 404

    try:
        df = pd.read_excel(excel_file)
        # Garantiza la existencia de la columna sin tocar el resto del esquema.
        if "contract_status" not in df.columns:
            df["contract_status"] = ""
        # Máscara por número de contrato SIN modificar la columna almacenada
        # (se compara en versión texto para evitar choques de tipos).
        mask = df["contract_number"].astype(str).str.strip() == contract_number
        if not mask.any():
            return jsonify(ok=False, error="No se encontró el contrato."), 404

        df.loc[mask, "contract_status"] = new_status
        df.to_excel(excel_file, index=False)
        sincronizar_google_sheets()  # refleja el nuevo estado en Google Sheets
        return jsonify(ok=True, contract_number=contract_number, new_status=new_status)
    except Exception as e:
        return jsonify(ok=False, error=str(e)), 500

# --- RUTA PARA MODIFICAR / EDITAR UN CONTRATO EXISTENTE ---

@app.route("/editar_contrato/<contract_number>", methods=["GET", "POST"])
def editar_contrato(contract_number):
    """Edita un contrato existente: GET pre-llena el formulario; POST actualiza la
    fila (sin duplicar) y regenera su PDF."""
    excel_file = "contracts.xlsx"
    if not os.path.exists(excel_file):
        return "No hay contratos registrados o el archivo no existe.", 404

    try:
        df = pd.read_excel(excel_file)
    except Exception as e:
        return f"Error al leer el archivo Excel: {e}", 500

    mask = df["contract_number"].astype(str).str.strip() == str(contract_number).strip()
    if not mask.any():
        return "Error: No se encontró el contrato con ese número.", 404

    idx = df.index[mask][0]
    tipo = str(df.at[idx, "tipo_contrato"]).strip()
    template = EDIT_FORM_BY_TIPO.get(tipo)
    generador = GEN_BY_TIPO.get(tipo)
    if not template or not generador:
        return f"Tipo de contrato no editable: '{tipo}'.", 400

    # --- GET: renderiza el formulario con los datos existentes ---
    if request.method == "GET":
        datos = _row_para_edicion(df.loc[idx].to_dict())
        return render_template(
            template,
            datos=datos,
            form_action=url_for("editar_contrato", contract_number=contract_number),
            is_edit=True,
        )

    # --- POST: actualiza la fila y regenera el PDF ---
    datos = request.form.to_dict()
    datos.pop("is_edit", None)                # marca de control, no es columna
    datos["tipo_contrato"] = tipo             # el tipo no cambia en edición
    # Recorte seguro a 20 renglones del campo multilínea de acabados (solo si viene en el POST).
    if "acabados_caracteristicas_precios" in datos:
        datos["acabados_caracteristicas_precios"] = _cap_lineas(datos["acabados_caracteristicas_precios"])
    # Anticipo calculado en servidor a partir del porcentaje (solo si viene 'advance_percentage').
    _recalcular_anticipo(datos)
    _aplicar_opcion_anticipo(datos)  # 'sin_anticipo' limpia todo dato de anticipo
    # Conserva el estado actual del contrato (el formulario no lo incluye).
    estado_actual = df.at[idx, "contract_status"] if "contract_status" in df.columns else DEFAULT_CONTRACT_STATUS
    datos["contract_status"] = DEFAULT_CONTRACT_STATUS if pd.isna(estado_actual) else str(estado_actual)

    # Regenera el PDF con los valores numéricos crudos (el generador formatea internamente).
    generador(datos)
    _archivar_pdf(_pdf_filename_para(datos.get("tipo_contrato"), datos.get("contract_number")),
                  datos.get("contract_number"), datos.get("contract_date"), datos.get("start_date"))

    # Guarda en Excel los montos formateados (cifra + letras), igual que en la creación.
    for campo in MONEY_FIELDS_BY_TIPO.get(tipo, []):
        datos[campo] = formatear_moneda(datos.get(campo, ""))

    # Actualiza SOLO las columnas presentes en el formulario (el resto de la fila se conserva).
    for k, v in datos.items():
        if k not in df.columns:
            df[k] = ""
        df[k] = df[k].astype(object)   # evita conflictos de dtype al sobrescribir
        df.at[idx, k] = v

    df = _reordenar_columnas_fechas(df)
    df.to_excel(excel_file, index=False)
    sincronizar_google_sheets()  # refleja la edición del contrato en Google Sheets

    return redirect(url_for("tabla_contratos", msg="Contrato actualizado correctamente"))

# --- Rutas para crear contratos (procesar formularios) ---

#contrato de obra:

@app.route("/create_obra", methods=["POST"])
def create_obra():
    datos = request.form.to_dict()  # incluye start_date y end_date enviados por el formulario
    datos['tipo_contrato'] = 'Obra Civil' # Añadir tipo de contrato
    datos['contract_status'] = DEFAULT_CONTRACT_STATUS  # Estado inicial del contrato
    generar_pdf_obra(datos)  # el PDF formatea internamente los montos numéricos a letras
    _archivar_pdf(_pdf_filename_para(datos.get("tipo_contrato"), datos.get("contract_number")),
                  datos.get("contract_number"), datos.get("contract_date"), datos.get("start_date"))

    # Guardar en Excel la versión formateada (cifra + letras) de los montos
    datos['value'] = formatear_moneda(datos.get('value', ''))
    datos['advance_value'] = formatear_moneda(datos.get('advance_value', ''))

    # Guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e: # Manejo de error si el excel está corrupto o no es un excel válido
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()

    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    # Ubicar 'start_date' y 'end_date' justo después de 'contract_time' (duración)
    df_final = _reordenar_columnas_fechas(df_final)
    df_final.to_excel(excel_file, index=False)
    sincronizar_google_sheets()  # refleja el nuevo contrato en Google Sheets

    return redirect("/")

#contrato de construccion:

@app.route("/create_construccion", methods=["POST"])
def create_construccion():
    datos = request.form.to_dict()  # incluye start_date y end_date enviados por el formulario
    datos['tipo_contrato'] = 'Construcción' # Añadir tipo de contrato
    datos['contract_status'] = DEFAULT_CONTRACT_STATUS  # Estado inicial del contrato
    # Recorte seguro a 20 renglones del campo multilínea de acabados (si viene en el POST).
    if "acabados_caracteristicas_precios" in datos:
        datos["acabados_caracteristicas_precios"] = _cap_lineas(datos["acabados_caracteristicas_precios"])
    # Anticipo calculado en servidor a partir del porcentaje (determinista, no depende del JS).
    _recalcular_anticipo(datos)
    _aplicar_opcion_anticipo(datos)  # 'sin_anticipo' limpia todo dato de anticipo
    generar_pdf_construccion(datos)  # el PDF formatea internamente los montos numéricos a letras
    _archivar_pdf(_pdf_filename_para(datos.get("tipo_contrato"), datos.get("contract_number")),
                  datos.get("contract_number"), datos.get("contract_date"), datos.get("start_date"))

    # Guardar en Excel la versión formateada (cifra + letras) de los montos
    datos['value'] = formatear_moneda(datos.get('value', ''))
    datos['value_per_m2'] = formatear_moneda(datos.get('value_per_m2', ''))
    datos['advance_value'] = formatear_moneda(datos.get('advance_value', ''))
    datos['monthly_payment'] = formatear_moneda(datos.get('monthly_payment', ''))

    # Guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e: # Manejo de error si el excel está corrupto o no es un excel válido
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()

    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    # Ubicar 'start_date' y 'end_date' justo después de 'contract_time' (duración)
    df_final = _reordenar_columnas_fechas(df_final)
    df_final.to_excel(excel_file, index=False)
    sincronizar_google_sheets()  # refleja el nuevo contrato en Google Sheets

    return redirect("/")

#contrato de suministro:

@app.route("/create_suministro", methods=["POST"])
def create_suministro():
    datos = request.form.to_dict()
    datos['tipo_contrato'] = 'Suministro e Instalación' # Añadir tipo de contrato
    datos['contract_status'] = DEFAULT_CONTRACT_STATUS  # Estado inicial del contrato
    generar_pdf_suministro(datos)  # el PDF formatea internamente los montos numéricos a letras
    _archivar_pdf(_pdf_filename_para(datos.get("tipo_contrato"), datos.get("contract_number")),
                  datos.get("contract_number"), datos.get("contract_date"), datos.get("start_date"))

    # Guardar en Excel la versión formateada (cifra + letras) de los montos
    datos['value'] = formatear_moneda(datos.get('value', ''))
    datos['advance_value'] = formatear_moneda(datos.get('advance_value', ''))

    # Lógica para guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e:
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()

    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    # Ubicar 'start_date' y 'end_date' justo después de 'contract_time' (duración)
    df_final = _reordenar_columnas_fechas(df_final)
    df_final.to_excel(excel_file, index=False)
    sincronizar_google_sheets()  # refleja el nuevo contrato en Google Sheets

    return redirect("/")

#contrato de prestacion de servicios:

@app.route("/create_prestacion", methods=["POST"]) # NUEVA RUTA PARA CREAR CONTRATO DE PRESTACIÓN
def create_prestacion():
    datos = request.form.to_dict()
    datos['tipo_contrato'] = 'Prestación de Servicios' # Añadir tipo de contrato
    datos['contract_status'] = DEFAULT_CONTRACT_STATUS  # Estado inicial del contrato
    generar_pdf_prestacion(datos)  # el PDF formatea internamente los montos numéricos a letras
    _archivar_pdf(_pdf_filename_para(datos.get("tipo_contrato"), datos.get("contract_number")),
                  datos.get("contract_number"), datos.get("contract_date"), datos.get("start_date"))

    # Guardar en Excel la versión formateada (cifra + letras) de los montos
    datos['value'] = formatear_moneda(datos.get('value', ''))
    datos['advance_value'] = formatear_moneda(datos.get('advance_value', ''))

    # Lógica para guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e:
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()

    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    # Ubicar 'start_date' y 'end_date' justo después de 'contract_time' (duración)
    df_final = _reordenar_columnas_fechas(df_final)
    df_final.to_excel(excel_file, index=False)
    sincronizar_google_sheets()  # refleja el nuevo contrato en Google Sheets

    return redirect("/")

# orden de servicios:

@app.route("/create_orden_servicio", methods=["POST"]) # NUEVA RUTA PARA CREAR CONTRATO DE ORDEN DE SERVICIO
def create_orden_servicio():
    datos = request.form.to_dict()
    datos['tipo_contrato'] = 'Orden de Servicio' # Añadir tipo de contrato
    datos['contract_status'] = DEFAULT_CONTRACT_STATUS  # Estado inicial del contrato
    generar_pdf_orden_servicio(datos)  # el PDF formatea internamente el monto numérico a letras
    _archivar_pdf(_pdf_filename_para(datos.get("tipo_contrato"), datos.get("contract_number")),
                  datos.get("contract_number"), datos.get("contract_date"), datos.get("start_date"))

    # Guardar en Excel la versión formateada (cifra + letras) del valor
    datos['value'] = formatear_moneda(datos.get('value', ''))

    # Logica para guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e: # Manejo de error si el excel está corrupto o no es un excel válido
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()

    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    # Ubicar 'start_date' y 'end_date' justo después de 'contract_time' (duración)
    df_final = _reordenar_columnas_fechas(df_final)
    df_final.to_excel(excel_file, index=False)
    sincronizar_google_sheets()  # refleja el nuevo contrato en Google Sheets

    return redirect("/")

# contrato de transporte de material:

@app.route("/create_transporte", methods=["POST"])
def create_transporte():
    datos = request.form.to_dict()
    datos['tipo_contrato'] = 'Transporte de Material'  # Añadir tipo de contrato
    datos['contract_status'] = DEFAULT_CONTRACT_STATUS  # Estado inicial del contrato
    generar_pdf_transporte(datos)  # el PDF formatea internamente los montos numéricos a letras
    _archivar_pdf(_pdf_filename_para(datos.get("tipo_contrato"), datos.get("contract_number")),
                  datos.get("contract_number"), datos.get("contract_date"), datos.get("start_date"))

    # Guardar en Excel la versión formateada (cifra + letras) de los montos
    datos['value'] = formatear_moneda(datos.get('value', ''))
    datos['advance_value'] = formatear_moneda(datos.get('advance_value', ''))

    # Lógica para guardar en Excel
    excel_file = "contracts.xlsx"
    try:
        df_excel = pd.read_excel(excel_file) if os.path.exists(excel_file) else pd.DataFrame()
    except Exception as e:  # Manejo de error si el excel está corrupto o no es un excel válido
        print(f"Error leyendo el Excel: {e}. Se creará uno nuevo.")
        df_excel = pd.DataFrame()

    df_new_row = pd.DataFrame([datos])
    df_final = pd.concat([df_excel, df_new_row], ignore_index=True)
    # Ubicar 'start_date' y 'end_date' justo después de 'contract_time' (duración)
    df_final = _reordenar_columnas_fechas(df_final)
    df_final.to_excel(excel_file, index=False)
    sincronizar_google_sheets()  # refleja el nuevo contrato en Google Sheets

    return redirect("/")

# Otrosi:

def _siguiente_num_otrosi(df, idx):
    """Devuelve el siguiente consecutivo de Otrosí para la fila 'idx'.

    Cuenta las columnas numeradas 'objeto_otrosi_<N>' que ya tengan un valor no vacío
    en esa fila y devuelve el mayor N + 1 (1 si el contrato aún no tiene ningún Otrosí).
    """
    max_n = 0
    for col in df.columns:
        m = re.match(r"^objeto_otrosi_(\d+)$", str(col))
        if not m:
            continue
        val = df.at[idx, col]
        if not (pd.isna(val) or str(val).strip().lower() in ("", "nan", "none")):
            max_n = max(max_n, int(m.group(1)))
    return max_n + 1


@app.route("/create_otrosi", methods=["POST"])
def create_otrosi():
    # Obtener datos del formulario
    datos = request.form.to_dict()

    # Extraer las 4 variables específicas del Otrosí
    # El formulario SIEMPRE envía el número como texto (p. ej. "43"), mientras que en
    # el Excel la columna 'contract_number' puede estar almacenada como entero (int64).
    numero_contrato = (datos.get('contract_number') or "").strip()
    # ¿Se modifica el objeto contractual? ("si"/"no"). Por defecto "si" (retrocompatible).
    modifica_objeto = (datos.get('modifica_objeto') or 'si').strip().lower()
    if modifica_objeto == 'no':
        objeto_otrosi = "No se modifica el objeto contractual."
        datos['modifica_objeto'] = 'no'          # el PDF emite la PRIMERA fija
    else:
        modifica_objeto = 'si'
        objeto_otrosi = datos.get('contract_object')
        datos['modifica_objeto'] = 'si'
    duracion_otrosi = datos.get('contract_time')
    observaciones_otrosi = datos.get('special_observations')
    # Fechas del plazo prorrogado (opcionales): 'YYYY-MM-DD' o '' si se dejan vacías.
    fecha_inicio_otrosi = (datos.get('fecha_inicio_otrosi') or "").strip()
    fecha_fin_otrosi = (datos.get('fecha_fin_otrosi') or "").strip()

    # ¿Se adiciona valor al Otrosí? ("si"/"no"). Por defecto "si" para no romper el flujo previo.
    adiciona_valor = (datos.get('adiciona_valor') or 'si').strip().lower()
    LEYENDA_SIN_VALOR = "No se adicionó valor a este otrosí."
    if adiciona_valor == 'no':
        # No se adiciona valor: se ignora cualquier cifra y se registra la leyenda explícita.
        valor_otrosi = LEYENDA_SIN_VALOR
        datos['value'] = LEYENDA_SIN_VALOR      # se propaga a la plantilla del PDF
        datos['adiciona_valor'] = 'no'
    else:
        adiciona_valor = 'si'
        # El formulario envía el valor como número plano; se guarda en el Excel ya
        # formateado a cifra + letras (igual que en los demás contratos). El PDF recibe
        # 'datos' con el número crudo y lo formatea internamente.
        valor_otrosi = formatear_moneda(datos.get('value', ''))
        datos['adiciona_valor'] = 'si'

    # Validación temprana: sin número de contrato no hay nada que buscar.
    if not numero_contrato:
        print("[Otrosí] No se recibió número de contrato en el formulario.")
        return "Error: No se seleccionó ningún contrato para el Otrosí.", 400

    # Leer el Excel actual
    excel_file = "contracts.xlsx"
    if not os.path.exists(excel_file):
        print(f"[Otrosí] No existe el archivo de contratos: {excel_file}")
        return "Error: No hay contratos registrados o el archivo no existe.", 404

    try:
        df = pd.read_excel(excel_file)

        # Buscar la fila del contrato por número.
        # CLAVE: se comparan AMBOS lados como texto normalizado (mismo patrón que usan
        # update_contract_status, editar_contrato y obtener_datos_contrato_original).
        # Sin esto, comparar una columna int64 (43) contra el string del formulario
        # ("43") devuelve siempre False y el contrato "no se encuentra".
        # _normalizar_numero unifica enteros, flotantes (43.0 -> "43") y texto.
        numeros_norm = df['contract_number'].apply(_normalizar_numero)

        # Selección EXACTA por índice de fila (evita colisiones de número repetido en
        # años distintos). Si el índice no viene o no concuerda con el número, se usa el
        # comportamiento anterior: primera coincidencia por número.
        idx = None
        fila_sel = str(datos.get('contract_row', '') or '').strip()
        if fila_sel.isdigit():
            pos = int(fila_sel)
            if pos in df.index and _normalizar_numero(df.at[pos, 'contract_number']) == _normalizar_numero(numero_contrato):
                idx = pos
        if idx is None:
            mask = numeros_norm == _normalizar_numero(numero_contrato)
            if not mask.any():
                # Log detallado para diagnosticar rápidamente un fallo de coincidencia.
                disponibles = sorted(set(numeros_norm.tolist()))
                print(
                    f"[Otrosí] No se encontró el contrato '{numero_contrato}'. "
                    f"Números disponibles en el Excel: {disponibles}"
                )
                return (
                    f"Error: No se encontró el contrato con el número '{numero_contrato}'. "
                    f"Verifica que el contrato exista en la lista de contratos.",
                    404,
                )
            idx = df.index[mask][0]

        # --- NUMERACIÓN AUTOMÁTICA ---
        # Se asigna el siguiente consecutivo de Otrosí para ESTE contrato (1, 2, 3, ...).
        num_otrosi = _siguiente_num_otrosi(df, idx)
        fecha_otrosi = date.today().isoformat()  # fecha de creación del Otrosí (YYYY-MM-DD)

        # --- PERSISTENCIA EN COLUMNAS NUMERADAS DINÁMICAMENTE ---
        # Cada Otrosí vive en su propio juego de columnas ('..._1', '..._2', ...) para
        # conservar el historial completo sin sobrescribir los otrosíes anteriores.
        cols_otrosi = {
            f"objeto_otrosi_{num_otrosi}": str(objeto_otrosi),
            f"valor_otrosi_{num_otrosi}": str(valor_otrosi),
            f"duracion_otrosi_{num_otrosi}": str(duracion_otrosi),
            f"observaciones_otrosi_{num_otrosi}": str(observaciones_otrosi),
            f"adiciona_valor_otrosi_{num_otrosi}": "Sí" if adiciona_valor == 'si' else "No",
            f"modifica_objeto_otrosi_{num_otrosi}": "Sí" if modifica_objeto == 'si' else "No",
            f"fecha_otrosi_{num_otrosi}": fecha_otrosi,
            f"fecha_inicio_otrosi_{num_otrosi}": fecha_inicio_otrosi,
            f"fecha_fin_otrosi_{num_otrosi}": fecha_fin_otrosi,
        }
        for col, val in cols_otrosi.items():
            if col not in df.columns:
                df[col] = ""                 # crea la columna si aún no existe
            df[col] = df[col].astype(object)  # evita conflictos de dtype al escribir
            df.at[idx, col] = val

        # Consolida plazo/fechas/valor/estado de la fila con sus otrosíes (idempotente).
        _consolidar_fila(df, idx)

        # Guardar el Excel actualizado
        df.to_excel(excel_file, index=False)
        sincronizar_google_sheets()  # refleja el Otrosí en Google Sheets

        # Generar el PDF del Otrosí (numerado, sin sobrescribir los anteriores).
        datos['otrosi_num'] = str(num_otrosi)
        datos['fecha_otrosi'] = fecha_otrosi
        datos['contract_row'] = str(idx)        # fila exacta para el PDF (sin colisiones)
        generar_pdf_otrosi(datos)
        _archivar_pdf(_otrosi_filename_para(numero_contrato, num_otrosi), numero_contrato,
                      df.at[idx, "contract_date"] if "contract_date" in df.columns else None,
                      df.at[idx, "start_date"] if "start_date" in df.columns else None)
        # Generar también la versión Word del Otrosí (misma fuente de contenido; no rompe si falla).
        _generar_word_best_effort(
            generar_pdf_otrosi, datos, _pdf_a_docx(_otrosi_filename_para(numero_contrato, num_otrosi))
        )

        print(f"[Otrosí] Otrosí No. {num_otrosi} del contrato '{numero_contrato}' generado correctamente.")
        return redirect(url_for(
            "tabla_contratos",
            msg=f"Otrosí No. {num_otrosi} generado y registrado para el contrato {numero_contrato}.",
        ))

    except Exception as e:
        print(f"[Otrosí] Error al procesar el Otrosí para el contrato '{numero_contrato}': {e}")
        return f"Error al procesar el Otrosí: {e}", 500


@app.route("/editar_otrosi/<int:row_index>/<int:k>", methods=["GET", "POST"])
def editar_otrosi(row_index, k):
    """Edita el Otrosí N.° k de la fila exacta 'row_index': actualiza SOLO sus columnas
    '*_otrosi_<k>' y reemplaza su PDF 'Otrosi_<n>_<k>.pdf'. No crea otrosíes nuevos ni
    altera los demás (nunca llama a _siguiente_num_otrosi)."""
    excel_file = "contracts.xlsx"
    if not os.path.exists(excel_file):
        return "No hay contratos registrados o el archivo no existe.", 404
    df = pd.read_excel(excel_file)
    if row_index not in df.index:
        return "Error: fila de contrato no encontrada.", 404
    col_obj = f"objeto_otrosi_{k}"
    if col_obj not in df.columns or str(df.at[row_index, col_obj]).strip().lower() in ("", "nan", "none"):
        return f"Error: no existe el Otrosí N.° {k} para este contrato.", 404

    numero_contrato = _normalizar_numero(df.at[row_index, "contract_number"])

    def _cell(col):
        return "" if (col not in df.columns or pd.isna(df.at[row_index, col])) else str(df.at[row_index, col])

    # --- GET: pre-llenar el formulario en modo edición ---
    if request.method == "GET":
        es_si = _cell(f"adiciona_valor_otrosi_{k}").strip().lower() in ("sí", "si")
        # Por defecto "si" si la columna no existe (otrosíes creados antes de esta función).
        _mod_raw = _cell(f"modifica_objeto_otrosi_{k}").strip().lower()
        modifica_objeto = "no" if _mod_raw == "no" else "si"
        edit_otrosi = {
            "row_index": row_index, "k": k,
            "contract_number": numero_contrato,
            "employer_name": _cell("employer_name"),
            "anio_contrato": _anio_de_contrato(df.loc[row_index].to_dict()),
            "modifica_objeto": modifica_objeto,
            # Solo se pre-llena el objeto si efectivamente se modifica (si "no", el campo va oculto).
            "contract_object": _cell(col_obj) if modifica_objeto == "si" else "",
            "contract_time": _cell(f"duracion_otrosi_{k}"),
            "special_observations": _cell(f"observaciones_otrosi_{k}"),
            "adiciona_valor": "si" if es_si else "no",
            "value": _monto_a_numero(_cell(f"valor_otrosi_{k}")) if es_si else "",
            "fecha_inicio_otrosi": _fecha_iso(_cell(f"fecha_inicio_otrosi_{k}")),
            "fecha_fin_otrosi": _fecha_iso(_cell(f"fecha_fin_otrosi_{k}")),
        }
        return render_template("form_otrosi.html", contratos=[], edit_otrosi=edit_otrosi)

    # --- POST: actualizar SOLO las columnas del otrosí <k> y reemplazar el PDF ---
    datos = request.form.to_dict()
    adiciona_valor = (datos.get('adiciona_valor') or 'si').strip().lower()
    LEYENDA_SIN_VALOR = "No se adicionó valor a este otrosí."
    if adiciona_valor == 'no':
        valor_otrosi = LEYENDA_SIN_VALOR
        datos['value'] = LEYENDA_SIN_VALOR
        datos['adiciona_valor'] = 'no'
    else:
        adiciona_valor = 'si'
        valor_otrosi = formatear_moneda(datos.get('value', ''))
        datos['adiciona_valor'] = 'si'

    fecha_inicio_otrosi = (datos.get('fecha_inicio_otrosi') or "").strip()
    fecha_fin_otrosi = (datos.get('fecha_fin_otrosi') or "").strip()

    # ¿Se modifica el objeto? Recalcula objeto almacenado y flag; propaga al PDF.
    modifica_objeto = (datos.get('modifica_objeto') or 'si').strip().lower()
    if modifica_objeto == 'no':
        objeto_guardado = "No se modifica el objeto contractual."
        datos['modifica_objeto'] = 'no'
    else:
        modifica_objeto = 'si'
        objeto_guardado = str(datos.get('contract_object', ''))
        datos['modifica_objeto'] = 'si'

    # Actualiza EXCLUSIVAMENTE las columnas del otrosí <k> en la fila exacta.
    # 'fecha_otrosi_<k>' (fecha de creación) se CONSERVA intacta.
    updates = {
        f"objeto_otrosi_{k}": objeto_guardado,
        f"modifica_objeto_otrosi_{k}": "Sí" if modifica_objeto == 'si' else "No",
        f"valor_otrosi_{k}": str(valor_otrosi),
        f"duracion_otrosi_{k}": str(datos.get('contract_time', '')),
        f"observaciones_otrosi_{k}": str(datos.get('special_observations', '')),
        f"adiciona_valor_otrosi_{k}": "Sí" if adiciona_valor == 'si' else "No",
        f"fecha_inicio_otrosi_{k}": fecha_inicio_otrosi,
        f"fecha_fin_otrosi_{k}": fecha_fin_otrosi,
    }
    for col, val in updates.items():
        if col not in df.columns:
            df[col] = ""
        df[col] = df[col].astype(object)
        df.at[row_index, col] = val

    # Consolida plazo/fechas/valor/estado de la fila con sus otrosíes (idempotente).
    _consolidar_fila(df, row_index)

    df.to_excel(excel_file, index=False)
    sincronizar_google_sheets()

    # Regenera (sobrescribe) el PDF del otrosí <k> con el MISMO nombre y la misma fila.
    datos['contract_number'] = numero_contrato
    datos['contract_row'] = str(row_index)
    datos['otrosi_num'] = str(k)
    datos['fecha_otrosi'] = _fecha_iso(_cell(f"fecha_otrosi_{k}")) or date.today().isoformat()
    generar_pdf_otrosi(datos)
    _archivar_pdf(_otrosi_filename_para(numero_contrato, k), numero_contrato,
                  df.at[row_index, "contract_date"] if "contract_date" in df.columns else None,
                  df.at[row_index, "start_date"] if "start_date" in df.columns else None)
    _generar_word_best_effort(
        generar_pdf_otrosi, datos, _pdf_a_docx(_otrosi_filename_para(numero_contrato, k))
    )

    return redirect(url_for(
        "tabla_contratos",
        msg=f"Otrosí N.° {k} actualizado y su PDF reemplazado.",
    ))

# Acta de Inicio:

@app.route("/create_acta_inicio", methods=["POST"])
def create_acta_inicio():
    """Genera el Acta de Inicio en PDF a partir de un contrato existente y ancla la
    vigencia del contrato a la 'Fecha de Iniciación' establecida en el acta.

    - Genera 'pdfs/Acta_Inicio_<numero>.pdf'.
    - Registra la 'Fecha de Acta de Inicio' (columna 'acta_inicio_date') en el Excel.
    - Actualiza 'start_date' y 'end_date' del contrato con las fechas del acta, de modo
      que la contabilización de la vigencia parta de la fecha de iniciación del acta.
    """
    datos = request.form.to_dict()
    numero_contrato = (datos.get("contract_number") or "").strip()
    if not numero_contrato:
        return "Error: No se seleccionó ningún contrato para el Acta de Inicio.", 400

    excel_file = "contracts.xlsx"
    if not os.path.exists(excel_file):
        return "Error: No hay contratos registrados o el archivo no existe.", 404

    try:
        df = pd.read_excel(excel_file)
    except Exception as e:
        return f"Error al leer el archivo Excel: {e}", 500

    # Localizar el contrato (comparación normalizada como en las demás rutas).
    numeros_norm = df["contract_number"].apply(_normalizar_numero)
    mask = numeros_norm == _normalizar_numero(numero_contrato)
    if not mask.any():
        disponibles = sorted(set(numeros_norm.tolist()))
        print(f"[Acta de Inicio] No se encontró el contrato '{numero_contrato}'. Disponibles: {disponibles}")
        return (
            f"Error: No se encontró el contrato con el número '{numero_contrato}'. "
            f"Verifica que el contrato exista en la lista de contratos.",
            404,
        )

    # Usar el número normalizado del contrato (unifica 43.0 -> '43') para el nombre del
    # PDF, de modo que coincida con el enlace mostrado en la tabla de contratos.
    numero_norm = _normalizar_numero(df.loc[mask, "contract_number"].iloc[0])
    datos["contract_number"] = numero_norm

    try:
        # Generar el PDF (recibe el valor numérico crudo; lo formatea internamente).
        generar_pdf_acta_inicio(datos)
        _archivar_pdf(_acta_filename_para(numero_norm), numero_norm)
        # Generar también la versión Word (misma fuente de contenido; no rompe si falla).
        _generar_word_best_effort(
            generar_pdf_acta_inicio, datos, _pdf_a_docx(_acta_filename_para(numero_norm))
        )

        # Garantizar la existencia de las columnas de fecha sin alterar el resto del esquema.
        for col in ("acta_inicio_date", "start_date", "end_date"):
            if col not in df.columns:
                df[col] = ""
            df[col] = df[col].astype(object)

        fecha_inicio = datos.get("fecha_iniciacion", "")
        fecha_fin = datos.get("fecha_terminacion", "")

        # La vigencia del contrato se ancla a la fecha de iniciación del acta.
        df.loc[mask, "acta_inicio_date"] = fecha_inicio
        df.loc[mask, "start_date"] = fecha_inicio
        df.loc[mask, "end_date"] = fecha_fin

        df = _reordenar_columnas_fechas(df)
        df.to_excel(excel_file, index=False)
        sincronizar_google_sheets()  # refleja el acta/fechas en Google Sheets

        print(f"[Acta de Inicio] Contrato '{numero_norm}' actualizado y PDF generado correctamente.")
        return redirect(url_for(
            "tabla_contratos",
            msg=f"Acta de Inicio generada para el contrato {numero_norm}. La vigencia se ancló a la fecha de iniciación del acta.",
        ))
    except Exception as e:
        print(f"[Acta de Inicio] Error al procesar el acta del contrato '{numero_contrato}': {e}")
        return f"Error al procesar el Acta de Inicio: {e}", 500

# Acta de Suspensión Temporal:

@app.route("/create_suspension", methods=["POST"])
def create_suspension():
    """Genera el Acta de Suspensión Temporal en PDF a partir de un contrato existente y
    registra en el Excel las fechas de suspensión y los datos asociados.

    - Genera 'pdfs/Suspensión_contrato_<numero>.pdf'.
    - Crea/actualiza las columnas 'suspension_inicio' y 'suspension_fin' (y datos de apoyo).
    - Deja el contrato en estado 'Suspendido'.
    """
    datos = request.form.to_dict()
    numero_contrato = (datos.get("contract_number") or "").strip()
    if not numero_contrato:
        return "Error: No se seleccionó ningún contrato para la suspensión.", 400

    excel_file = "contracts.xlsx"
    if not os.path.exists(excel_file):
        return "Error: No hay contratos registrados o el archivo no existe.", 404

    try:
        df = pd.read_excel(excel_file)
    except Exception as e:
        return f"Error al leer el archivo Excel: {e}", 500

    # Localizar el contrato (comparación normalizada como en las demás rutas).
    numeros_norm = df["contract_number"].apply(_normalizar_numero)
    mask = numeros_norm == _normalizar_numero(numero_contrato)
    if not mask.any():
        disponibles = sorted(set(numeros_norm.tolist()))
        print(f"[Suspensión] No se encontró el contrato '{numero_contrato}'. Disponibles: {disponibles}")
        return (
            f"Error: No se encontró el contrato con el número '{numero_contrato}'. "
            f"Verifica que el contrato exista en la lista de contratos.",
            404,
        )

    # Usar el número normalizado (43.0 -> '43') para el nombre del PDF y las columnas.
    numero_norm = _normalizar_numero(df.loc[mask, "contract_number"].iloc[0])
    datos["contract_number"] = numero_norm

    try:
        # Generar el PDF (recibe el valor numérico crudo; lo formatea internamente).
        generar_pdf_suspension(datos)
        _archivar_pdf(_suspension_filename_para(numero_norm), numero_norm)
        # Generar también la versión Word (misma fuente de contenido; no rompe si falla).
        _generar_word_best_effort(
            generar_pdf_suspension, datos, _pdf_a_docx(_suspension_filename_para(numero_norm))
        )

        # Garantizar la existencia de las columnas de suspensión sin alterar el resto.
        columnas_susp = (
            "suspension_inicio", "suspension_fin", "valor_ejecutado",
            "porcentaje_avance", "motivo_suspension",
        )
        for col in columnas_susp:
            if col not in df.columns:
                df[col] = ""
            df[col] = df[col].astype(object)

        df.loc[mask, "suspension_inicio"] = datos.get("suspension_inicio", "")
        df.loc[mask, "suspension_fin"] = datos.get("suspension_fin", "")
        # El monto ejecutado se guarda formateado (cifra + letras), igual que los demás montos.
        df.loc[mask, "valor_ejecutado"] = formatear_moneda(datos.get("valor_ejecutado", ""))
        df.loc[mask, "porcentaje_avance"] = datos.get("avance_obra", "")
        df.loc[mask, "motivo_suspension"] = datos.get("motivo_suspension", "")

        # El contrato queda marcado como 'Suspendido' (estado válido del sistema).
        if "contract_status" not in df.columns:
            df["contract_status"] = ""
        df["contract_status"] = df["contract_status"].astype(object)
        df.loc[mask, "contract_status"] = "Suspendido"

        df = _reordenar_columnas_fechas(df)
        df.to_excel(excel_file, index=False)
        sincronizar_google_sheets()  # refleja la suspensión/estado en Google Sheets

        print(f"[Suspensión] Contrato '{numero_norm}' suspendido y PDF generado correctamente.")
        return redirect(url_for(
            "tabla_contratos",
            msg=f"Acta de Suspensión generada para el contrato {numero_norm}. El contrato quedó en estado 'Suspendido'.",
        ))
    except Exception as e:
        print(f"[Suspensión] Error al procesar la suspensión del contrato '{numero_contrato}': {e}")
        return f"Error al procesar el Acta de Suspensión: {e}", 500

# Acta de Liquidación Bilateral:

@app.route("/create_acta_liquidacion", methods=["POST"])
def create_acta_liquidacion():
    """Genera el Acta de Liquidación Bilateral en PDF a partir de un contrato existente y
    registra en el Excel la fecha de emisión del documento.

    - Genera 'pdfs/Acta_Liquidacion_<numero>.pdf'.
    - Crea/actualiza la columna 'acta_liquidacion' con la fecha (YYYY-MM-DD) de emisión.
    - Deja el contrato en estado 'Liquidado' (estado válido del sistema).
    """
    datos = request.form.to_dict()
    numero_contrato = (datos.get("contract_number") or "").strip()
    if not numero_contrato:
        return "Error: No se seleccionó ningún contrato para el Acta de Liquidación.", 400

    excel_file = "contracts.xlsx"
    if not os.path.exists(excel_file):
        return "Error: No hay contratos registrados o el archivo no existe.", 404

    try:
        df = pd.read_excel(excel_file)
    except Exception as e:
        return f"Error al leer el archivo Excel: {e}", 500

    # Localizar el contrato (comparación normalizada como en las demás rutas).
    numeros_norm = df["contract_number"].apply(_normalizar_numero)
    mask = numeros_norm == _normalizar_numero(numero_contrato)
    if not mask.any():
        disponibles = sorted(set(numeros_norm.tolist()))
        print(f"[Acta de Liquidación] No se encontró el contrato '{numero_contrato}'. Disponibles: {disponibles}")
        return (
            f"Error: No se encontró el contrato con el número '{numero_contrato}'. "
            f"Verifica que el contrato exista en la lista de contratos.",
            404,
        )

    # Usar el número normalizado (43.0 -> '43') para el nombre del PDF y las columnas.
    numero_norm = _normalizar_numero(df.loc[mask, "contract_number"].iloc[0])
    datos["contract_number"] = numero_norm

    try:
        # Generar el PDF (recibe los valores numéricos crudos; los formatea internamente).
        generar_pdf_acta_liquidacion(datos)
        _archivar_pdf(_acta_liq_filename_para(numero_norm), numero_norm)
        # Generar también la versión Word (misma fuente de contenido; no rompe si falla).
        _generar_word_best_effort(
            generar_pdf_acta_liquidacion, datos, _pdf_a_docx(_acta_liq_filename_para(numero_norm))
        )

        # Garantizar la existencia de la columna del Acta de Liquidación sin alterar el resto
        # del esquema; se crea al final del Excel si aún no existe.
        if "acta_liquidacion" not in df.columns:
            df["acta_liquidacion"] = ""
        df["acta_liquidacion"] = df["acta_liquidacion"].astype(object)

        # Se registra la fecha en la que se emitió/generó el documento.
        df.loc[mask, "acta_liquidacion"] = date.today().isoformat()

        # El contrato queda marcado como 'Liquidado' (estado válido del sistema).
        if "contract_status" not in df.columns:
            df["contract_status"] = ""
        df["contract_status"] = df["contract_status"].astype(object)
        df.loc[mask, "contract_status"] = "Liquidado"

        df = _reordenar_columnas_fechas(df)
        df.to_excel(excel_file, index=False)
        sincronizar_google_sheets()  # refleja el acta/estado en Google Sheets

        print(f"[Acta de Liquidación] Contrato '{numero_norm}' liquidado y PDF generado correctamente.")
        return redirect(url_for(
            "tabla_contratos",
            msg=f"Acta de Liquidación generada para el contrato {numero_norm}. El contrato quedó en estado 'Liquidado'.",
        ))
    except Exception as e:
        print(f"[Acta de Liquidación] Error al procesar la liquidación del contrato '{numero_contrato}': {e}")
        return f"Error al procesar el Acta de Liquidación: {e}", 500

# Acta de Reinicio de Contrato (genera documento Word .docx):

def _append_fecha_historial(valor_actual, nueva_fecha):
    """Concatena una fecha al historial de una celda sin duplicarla.

    Devuelve 'f1, f2, f3' preservando las fechas previas. Si la nueva fecha ya está
    registrada o viene vacía, no la vuelve a añadir.
    """
    nueva = str(nueva_fecha or "").strip()
    actual = "" if valor_actual is None else str(valor_actual).strip()
    if actual.lower() in ("", "nan", "none"):
        actual = ""
    if not nueva:
        return actual
    existentes = [p.strip() for p in actual.split(",") if p.strip()]
    if nueva in existentes:
        return actual
    existentes.append(nueva)
    return ", ".join(existentes)


@app.route("/acta_reinicio")
def acta_reinicio_form():
    """Muestra el formulario del Acta de Reinicio con la lista de contratos existentes
    para seleccionar uno y autocompletar sus datos."""
    excel_file = "contracts.xlsx"
    contratos = []
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file).fillna("")
            contratos = df.to_dict(orient="records")
        except Exception:
            contratos = []
    return render_template("form_acta_reinicio.html", contratos=contratos)


@app.route("/create_acta_reinicio", methods=["POST"])
def create_acta_reinicio():
    """Genera el Acta de Reinicio en Word (.docx) y actualiza el Excel.

    - Genera 'actas_word/Acta_Reinicio_<numero>.docx' y lo entrega para descarga.
    - Registra/concatena las fechas en las columnas 'fecha_suspension' y 'fecha_reinicio'.
    - Deja el contrato en estado 'Activo' (estado válido del sistema).
    - Nunca genera un error 500: si falta 'python-docx' lo informa con claridad.
    """
    datos = request.form.to_dict()
    numero_contrato = (datos.get("contract_number") or "").strip()
    if not numero_contrato:
        return "Error: Debe indicar el número de contrato para el Acta de Reinicio.", 400

    excel_file = "contracts.xlsx"

    # --- Actualización del Excel (solo si el contrato existe) ---
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file)
            numeros_norm = df["contract_number"].apply(_normalizar_numero)
            mask = numeros_norm == _normalizar_numero(numero_contrato)
            if mask.any():
                idx = df.index[mask][0]
                # Usa el número normalizado del Excel para el nombre del archivo.
                datos["contract_number"] = _normalizar_numero(df.at[idx, "contract_number"])
                for col in ("fecha_suspension", "fecha_reinicio"):
                    if col not in df.columns:
                        df[col] = ""
                    df[col] = df[col].astype(object)
                df.at[idx, "fecha_suspension"] = _append_fecha_historial(
                    df.at[idx, "fecha_suspension"], datos.get("fecha_ultima_suspension", "")
                )
                df.at[idx, "fecha_reinicio"] = _append_fecha_historial(
                    df.at[idx, "fecha_reinicio"], datos.get("fecha_reinicio", "")
                )
                # El contrato se reactiva al reiniciarse.
                if "contract_status" not in df.columns:
                    df["contract_status"] = ""
                df["contract_status"] = df["contract_status"].astype(object)
                df.at[idx, "contract_status"] = "Activo"

                df = _reordenar_columnas_fechas(df)
                df.to_excel(excel_file, index=False)
                sincronizar_google_sheets()  # refleja fechas/estado en Google Sheets
            else:
                print(f"[Acta de Reinicio] Contrato '{numero_contrato}' no está en el Excel; se genera el acta sin registrar fechas.")
        except Exception as e:
            print(f"[Acta de Reinicio] No se pudo actualizar el Excel: {e}")

    # --- Generación del documento Word y entrega al usuario ---
    try:
        filepath = generar_docx_acta_reinicio(datos)
    except ImportError:
        return (
            "No se pudo generar el Acta de Reinicio: falta la librería 'python-docx' "
            "(pip install -r requirements.txt).",
            500,
        )
    except Exception as e:
        return f"No se pudo generar el Acta de Reinicio: {e}", 500

    return send_file(
        filepath,
        as_attachment=True,
        download_name=os.path.basename(filepath),
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


# Terminación de Contrato (genera documento Word .docx):

@app.route("/terminacion_contrato")
def terminacion_contrato_form():
    """Muestra el formulario de Terminación de Contrato con la lista de contratos
    existentes para seleccionar uno y autocompletar sus datos."""
    excel_file = "contracts.xlsx"
    contratos = []
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file).fillna("")
            contratos = df.to_dict(orient="records")
        except Exception:
            contratos = []
    return render_template("form_terminacion_contrato.html", contratos=contratos)


@app.route("/create_terminacion_contrato", methods=["POST"])
def create_terminacion_contrato():
    """Genera el Acta/Notificación de Terminación en Word (.docx) y actualiza el Excel.

    - Genera 'actas_word/Terminacion_Contrato_<numero>.docx' y lo entrega para descarga.
    - Registra 'fecha_terminacion' y 'motivo_terminacion' en el contrato.
    - Deja el contrato en estado 'Finalizado' (estado válido del sistema).
    - Nunca genera un error 500: si falta 'python-docx' lo informa con claridad.
    """
    datos = request.form.to_dict()
    numero_contrato = (datos.get("contract_number") or "").strip()
    if not numero_contrato:
        return "Error: Debe indicar el número de contrato para la Terminación.", 400

    excel_file = "contracts.xlsx"

    # --- Actualización del Excel (solo si el contrato existe) ---
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file)
            numeros_norm = df["contract_number"].apply(_normalizar_numero)
            mask = numeros_norm == _normalizar_numero(numero_contrato)
            if mask.any():
                idx = df.index[mask][0]
                datos["contract_number"] = _normalizar_numero(df.at[idx, "contract_number"])
                for col in ("fecha_terminacion", "motivo_terminacion"):
                    if col not in df.columns:
                        df[col] = ""
                    df[col] = df[col].astype(object)
                df.at[idx, "fecha_terminacion"] = datos.get("fecha_terminacion", "")
                df.at[idx, "motivo_terminacion"] = datos.get("motivo_terminacion", "")
                # El contrato queda finalizado tras la terminación.
                if "contract_status" not in df.columns:
                    df["contract_status"] = ""
                df["contract_status"] = df["contract_status"].astype(object)
                df.at[idx, "contract_status"] = "Finalizado"

                df = _reordenar_columnas_fechas(df)
                df.to_excel(excel_file, index=False)
                sincronizar_google_sheets()  # refleja fecha/motivo/estado en Google Sheets
            else:
                print(f"[Terminación] Contrato '{numero_contrato}' no está en el Excel; se genera el acta sin registrar datos.")
        except Exception as e:
            print(f"[Terminación] No se pudo actualizar el Excel: {e}")

    # --- Generación del documento Word y entrega al usuario ---
    try:
        filepath = generar_docx_terminacion(datos)
    except ImportError:
        return (
            "No se pudo generar el Acta de Terminación: falta la librería 'python-docx' "
            "(pip install -r requirements.txt).",
            500,
        )
    except Exception as e:
        return f"No se pudo generar el Acta de Terminación: {e}", 500

    return send_file(
        filepath,
        as_attachment=True,
        download_name=os.path.basename(filepath),
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


#final del codigo

if __name__ == "__main__":
    app.run(debug=True)

