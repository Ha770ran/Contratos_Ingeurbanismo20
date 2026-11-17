# pdf_generators/plantilla_prestacion.py
"""Plantilla Word (.docx) de "Solicitud de Contrato de Prestación de Servicios".

Define los campos del Contrato de Prestación de Servicios y delega la construcción del
.docx y la extracción de datos en el núcleo genérico 'plantilla_word'. Es la fuente de
verdad de los campos para el flujo de "Pre-llenado Automático desde Plantilla Word" de
este tipo de contrato.

Particularidades frente a los demás:
    - La fecha del contrato usa el campo 'signature_date' (no 'contract_date').
    - Incluye 'employer_email' (correo del contratante).
    - El período de pago admite una opción extra: 'Contraentrega'.

Funciones públicas (usadas por app.py):
    - generar_plantilla_prestacion(destino)  -> construye el .docx modelo.
    - extraer_datos_prestacion(origen)       -> lee un .docx diligenciado y devuelve {name: valor}.
"""

from pdf_generators.plantilla_word import generar_plantilla, extraer_datos

# --- CAMPOS DEL CONTRATO DE PRESTACIÓN DE SERVICIOS (nombres EXACTOS del formulario) ---
PRESTACION_CAMPOS = [
    # --- Contratante ---
    ("contract_number", "Número de Contrato", "Ej: 85"),
    ("signature_date", "Fecha del Contrato (AAAA-MM-DD)", "Ej: 2026-11-16"),
    ("employer_name", "Nombre o Razón Social del Contratante", ""),
    ("employer_nit", "NIT del Contratante", ""),
    ("legal_representative", "Nombre del Representante Legal del Contratante", ""),
    ("legal_representative_id", "Cédula del Representante Legal del Contratante", ""),
    ("employer_address", "Dirección del Contratante", ""),
    ("employer_email", "Correo Electrónico del Contratante", ""),
    # --- Contratista ---
    ("contractor_name", "Nombre del Contratista", ""),
    ("contractor_id", "NIT del Contratista", ""),
    ("legal_representative_contractor", "Nombre del Representante Legal del Contratista", ""),
    ("legal_representative_contractor_id", "Cédula del Representante Legal del Contratista", ""),
    ("contractor_address", "Dirección del Contratista", ""),
    ("contractor_phone", "Teléfono del Contratista", ""),
    ("contractor_email", "Correo Electrónico del Contratista", ""),
    # --- Condiciones del contrato ---
    ("contract_object", "Objeto del Contrato", ""),
    ("project_name", "Nombre del Proyecto o Área de Trabajo", ""),
    ("project_city", "Ciudad de Ejecución del Proyecto", "Ej: Rionegro, Antioquia"),
    ("contract_time", "Duración del Contrato", "Ej: Seis (6) meses"),
    ("start_date", "Fecha de Inicio del Contrato (AAAA-MM-DD)", "Ej: 2026-12-01"),
    ("end_date", "Fecha de Finalización del Contrato (AAAA-MM-DD)", "Ej: 2027-06-01"),
    # --- Condiciones de valor ---
    ("value", "Valor del Contrato (solo números)", "Ej: 100000000"),
    ("payment_frequency", "Período de Pago (Mensual / Quincenal / Acta / Contraentrega)", "Escriba: Mensual, Quincenal, Acta o Contraentrega"),
    # --- Pólizas y garantías ---
    ("warranties_cum", "Póliza de Cumplimiento del Contrato", ""),
    ("warranties_ant", "Póliza de Anticipo", ""),
    ("advance_value", "Valor del Anticipo (solo números)", "Opcional. Ej: 30000000 (deje vacío si no aplica)"),
    ("warranties_amp_sal", "Póliza de Amparo de Salarios y Prestaciones Sociales", ""),
    ("warranties_rce", "Póliza de Responsabilidad Civil Extracontractual", ""),
    ("warranties_cal", "Póliza de Calidad", ""),
    ("warranties_other", "Otras Pólizas", "Escriba 'No aplica' si no hay"),
    # --- Condiciones especiales ---
    ("offer", "Número de la Oferta Comercial o Cotización", ""),
    ("special_observations", "Observaciones Especiales", ""),
]

# Campos cuyo valor debe quedar en formato 'AAAA-MM-DD' para los <input type="date">.
_DATE_FIELDS = {"signature_date", "start_date", "end_date"}
# Campos cuyo valor debe quedar como número plano para los <input type="number">.
_NUMERIC_FIELDS = {"value", "advance_value"}

NOMBRE_PLANTILLA = "Solicitud_Contrato_Prestacion_Servicios.docx"
_SUBTITULO = "Solicitud de Contrato de Prestación de Servicios"


def generar_plantilla_prestacion(destino):
    """Construye el .docx modelo 'Solicitud de Contrato de Prestación de Servicios'."""
    return generar_plantilla(destino, _SUBTITULO, PRESTACION_CAMPOS)


def extraer_datos_prestacion(origen):
    """Lee un .docx diligenciado y devuelve {nombre_input: valor} para pre-llenar el formulario."""
    return extraer_datos(origen, PRESTACION_CAMPOS, _DATE_FIELDS, _NUMERIC_FIELDS)
