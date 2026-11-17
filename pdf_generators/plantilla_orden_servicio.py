# pdf_generators/plantilla_orden_servicio.py
"""Plantilla Word (.docx) de "Solicitud de Orden de Servicio".

Define los campos de la Orden de Servicio y delega la construcción del .docx y la
extracción de datos en el núcleo genérico 'plantilla_word'. Es la fuente de verdad de
los campos para el flujo de "Pre-llenado Automático desde Plantilla Word" de este
documento.

A diferencia de Obra Civil y Suministro, la Orden de Servicio NO tiene sección de
pólizas ni valor de anticipo (24 campos en total).

Funciones públicas (usadas por app.py):
    - generar_plantilla_orden_servicio(destino)  -> construye el .docx modelo.
    - extraer_datos_orden_servicio(origen)       -> lee un .docx diligenciado y devuelve {name: valor}.
"""

from pdf_generators.plantilla_word import generar_plantilla, extraer_datos

# --- CAMPOS DE LA ORDEN DE SERVICIO (orden y nombres EXACTOS del formulario) ---
# Cada elemento: (name, label, placeholder/ayuda).
ORDEN_CAMPOS = [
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
    ("contract_time", "Duración del Contrato", "Ej: Treinta (30) días calendario"),
    ("start_date", "Fecha de Inicio del Contrato (AAAA-MM-DD)", "Ej: 2026-12-01"),
    ("end_date", "Fecha de Finalización del Contrato (AAAA-MM-DD)", "Ej: 2027-01-01"),
    # --- Condiciones de valor ---
    ("value", "Valor del Contrato (solo números)", "Ej: 10000000"),
    ("payment_frequency", "Período de Pago (Mensual / Quincenal / Acta)", "Escriba: Mensual, Quincenal o Acta"),
    # --- Condiciones especiales ---
    ("offer", "Número de la Oferta Comercial o Cotización", ""),
    ("special_observations", "Observaciones Especiales", ""),
]

# Campos cuyo valor debe quedar en formato 'AAAA-MM-DD' para los <input type="date">.
_DATE_FIELDS = {"contract_date", "start_date", "end_date"}
# Campos cuyo valor debe quedar como número plano para los <input type="number">.
_NUMERIC_FIELDS = {"value"}

NOMBRE_PLANTILLA = "Solicitud_Orden_Servicio.docx"
_SUBTITULO = "Solicitud de Orden de Servicio"


def generar_plantilla_orden_servicio(destino):
    """Construye el .docx modelo 'Solicitud de Orden de Servicio'."""
    return generar_plantilla(destino, _SUBTITULO, ORDEN_CAMPOS)


def extraer_datos_orden_servicio(origen):
    """Lee un .docx diligenciado y devuelve {nombre_input: valor} para pre-llenar el formulario."""
    return extraer_datos(origen, ORDEN_CAMPOS, _DATE_FIELDS, _NUMERIC_FIELDS)
