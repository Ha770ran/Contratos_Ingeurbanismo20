# pdf_generators/plantilla_obra.py
"""Plantilla Word (.docx) de "Solicitud de Contrato de Obra Civil".

Define los campos del Contrato de Obra Civil y delega la construcción del .docx y la
extracción de datos en el núcleo genérico 'plantilla_word'. Es la fuente de verdad de
los campos para el flujo de "Pre-llenado Automático desde Plantilla Word" de Obra Civil.

Funciones públicas (usadas por app.py):
    - generar_plantilla_obra(destino)  -> construye el .docx modelo.
    - extraer_datos_obra(origen)       -> lee un .docx diligenciado y devuelve {name: valor}.
"""

from pdf_generators.plantilla_word import generar_plantilla, extraer_datos

# --- CAMPOS DEL CONTRATO DE OBRA CIVIL (orden y nombres EXACTOS del formulario) ---
# Cada elemento: (name, label, placeholder/ayuda).
OBRA_CAMPOS = [
    # --- Contratante ---
    ("contract_number", "Número de Contrato", "Ej: 85"),
    ("contract_date", "Fecha del Contrato (AAAA-MM-DD)", "Ej: 2026-11-16"),
    ("employer_name", "Nombre o Razón Social del Contratante", ""),
    ("employer_nit", "NIT del Contratante", ""),
    ("legal_representative", "Nombre del Representante Legal del Contratante", ""),
    ("legal_representative_id", "Cédula del Representante Legal del Contratante", ""),
    ("employer_address", "Dirección del Contratante", ""),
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
    ("contract_time", "Duración del Contrato", "Ej: Noventa (90) días calendario"),
    ("start_date", "Fecha de Inicio del Contrato (AAAA-MM-DD)", "Ej: 2026-12-01"),
    ("end_date", "Fecha de Finalización del Contrato (AAAA-MM-DD)", "Ej: 2027-03-01"),
    # --- Condiciones de valor ---
    ("value", "Valor del Contrato (solo números)", "Ej: 250000000"),
    ("payment_frequency", "Período de Pago (Mensual / Quincenal / Acta)", "Escriba: Mensual, Quincenal o Acta"),
    # --- Pólizas y garantías ---
    ("warranties_cum", "Póliza de Cumplimiento del Contrato", ""),
    ("warranties_ant", "Póliza de Anticipo", ""),
    ("advance_value", "Valor del Anticipo (solo números)", "Ej: 75000000 (0 si no aplica)"),
    ("warranties_amp_sal", "Póliza de Amparo de Salarios y Prestaciones Sociales", ""),
    ("warranties_rce", "Póliza de Responsabilidad Civil Extracontractual", ""),
    ("warranties_cal", "Póliza de Calidad", ""),
    ("warranties_other", "Otras Pólizas", "Escriba 'No aplica' si no hay"),
    # --- Condiciones especiales ---
    ("offer", "Número de la Oferta Comercial o Cotización", ""),
    ("special_observations", "Observaciones Especiales", ""),
]

# Campos cuyo valor debe quedar en formato 'AAAA-MM-DD' para los <input type="date">.
_DATE_FIELDS = {"contract_date", "start_date", "end_date"}
# Campos cuyo valor debe quedar como número plano para los <input type="number">.
_NUMERIC_FIELDS = {"value", "advance_value"}

NOMBRE_PLANTILLA = "Solicitud_Contrato_Obra_Civil.docx"
_SUBTITULO = "Solicitud de Contrato de Obra Civil"


def generar_plantilla_obra(destino):
    """Construye el .docx modelo 'Solicitud de Contrato de Obra Civil'."""
    return generar_plantilla(destino, _SUBTITULO, OBRA_CAMPOS)


def extraer_datos_obra(origen):
    """Lee un .docx diligenciado y devuelve {nombre_input: valor} para pre-llenar el formulario."""
    return extraer_datos(origen, OBRA_CAMPOS, _DATE_FIELDS, _NUMERIC_FIELDS)
