# pdf_generators/plantilla_transporte.py
"""Plantilla Word (.docx) de "Solicitud de Contrato de Transporte de Material".

Define los campos del Contrato de Transporte y delega la construcción del .docx y la
extracción de datos en el núcleo genérico 'plantilla_word'. Es la fuente de verdad de
los campos para el flujo de "Pre-llenado Automático desde Plantilla Word" de este tipo
de contrato.

Funciones públicas (usadas por app.py):
    - generar_plantilla_transporte(destino)  -> construye el .docx modelo.
    - extraer_datos_transporte(origen)       -> lee un .docx diligenciado y devuelve {name: valor}.
"""

from pdf_generators.plantilla_word import generar_plantilla, extraer_datos

# --- CAMPOS DEL CONTRATO DE TRANSPORTE DE MATERIAL (nombres EXACTOS del formulario) ---
TRANSPORTE_CAMPOS = [
    # --- Datos generales y de suscripción ---
    ("contract_number", "Número de Contrato", "Ej: 20"),
    ("contract_year", "Año del Contrato", "Ej: 2019"),
    ("contract_date", "Fecha del Contrato (AAAA-MM-DD)", "Ej: 2019-08-21"),
    ("signing_city", "Ciudad de Suscripción / Firma", "Ej: Medellín"),
    ("signature_date", "Fecha de Firma (AAAA-MM-DD)", "Ej: 2019-08-21"),
    ("num_copies", "Número de Ejemplares", "Ej: dos (2) ejemplares"),
    # --- El Contratante (Ingeurbanismo S.A.S.) ---
    ("employer_name", "Nombre o Razón Social del Contratante", "Ej: INGEURBANISMO S.A.S"),
    ("employer_nit", "NIT del Contratante", "Ej: 900.474.198-8"),
    ("employer_domicile", "Domicilio Principal del Contratante", "Ej: Rionegro (Antioquia)"),
    ("legal_representative", "Nombre del Representante Legal del Contratante", ""),
    ("legal_representative_id", "Cédula y Lugar de Expedición (Rep. Legal Contratante)", "Ej: 1.038.407.657 de Marinilla"),
    ("employer_address", "Dirección de Notificación del Contratante", ""),
    ("employer_city", "Ciudad de Notificación del Contratante", ""),
    ("employer_phone", "Teléfono de Notificación del Contratante", ""),
    ("employer_email", "Correo Electrónico del Contratante", ""),
    # --- El Transportador (Contratista) ---
    ("contractor_name", "Nombre o Razón Social del Transportador", ""),
    ("contractor_id", "NIT del Transportador", ""),
    ("contractor_domicile", "Domicilio Principal del Transportador", ""),
    ("legal_representative_contractor", "Nombre del Representante Legal del Transportador", ""),
    ("legal_representative_contractor_id", "Cédula del Representante Legal del Transportador", ""),
    ("contractor_contact", "Persona de Contacto (Atención en Notificaciones)", ""),
    ("contractor_address", "Dirección de Notificación del Transportador", ""),
    ("contractor_city", "Ciudad de Notificación del Transportador", ""),
    ("contractor_phone", "Teléfono del Transportador", ""),
    ("contractor_email", "Correo Electrónico del Transportador", ""),
    # --- Objeto, proyecto y lugar de ejecución ---
    ("contract_object", "Objeto / Material a Transportar", ""),
    ("project_name", "Nombre del Proyecto / Obra", ""),
    ("framework_contract", "Contrato Marco de Origen", "Ej: IP-011-2019"),
    ("project_city", "Ciudad / Lugar de Ejecución", ""),
    ("pickup_delivery_sites", "Sitios de Recogida y Entrega", ""),
    # --- Plazo, vigencia y liquidación ---
    ("contract_time", "Duración / Plazo del Contrato", "Ej: cuatro (4) meses"),
    ("start_date", "Fecha de Inicio (AAAA-MM-DD)", "Ej: 2019-08-21"),
    ("end_date", "Fecha de Finalización (AAAA-MM-DD)", "Ej: 2019-12-21"),
    ("bilateral_liquidation_term", "Plazo de Liquidación Bilateral", "Ej: dos (2) meses"),
    ("unilateral_liquidation_term", "Plazo de Liquidación Unilateral", "Ej: un (1) mes"),
    # --- Valor, tarifa y forma de pago ---
    ("value", "Valor del Contrato o Tarifa Unitaria (solo números)", "Ej: 50500"),
    ("billing_unit_iva", "Modalidad / Unidad de Cobro y Régimen de IVA", "Ej: por hora labor, con IVA"),
    ("advance_value", "Valor del Anticipo (solo números)", "Opcional. Deje vacío si no aplica"),
    ("payment_frequency", "Periodicidad y Forma de Pago", "Ej: Mensual mediante transferencia electrónica"),
    ("payment_term_days", "Plazo de Pago tras Radicación de Factura", "Ej: treinta (30) días"),
    ("retention_guarantee", "Retegarantía (aplica / no aplica)", "Ej: No se aplicará retegarantía"),
    # --- Requisitos operativos, vehículos, pólizas y anexos ---
    ("max_vehicle_age", "Antigüedad Máxima Permitida de Vehículos", "Ej: siete (7) años"),
    ("warranties_cum", "Póliza de Cumplimiento", ""),
    ("warranties_ant", "Póliza Buen Manejo del Anticipo", ""),
    ("warranties_amp_sal", "Póliza de Salarios y Prestaciones Sociales", ""),
    ("warranties_rce", "Póliza de Responsabilidad Civil Extracontractual", ""),
    ("warranties_cal", "Póliza de Calidad", ""),
    ("warranties_other", "SOAT / Seguro de Automóviles / Otras Garantías", ""),
    ("delay_fine_rate", "Multa Diaria por Retraso y Tope", "Ej: 1% diario hasta máximo 10%"),
    ("siso_maap_fine_rate", "Multas SISO / MAAP y Tope", "Ej: hasta 2% diario con tope del 20%"),
    ("penal_clause_rate", "Porcentaje de Cláusula Penal", "Ej: 20% del valor total del contrato"),
    ("contract_annexes", "Anexos del Contrato", "Ej: Anexo 1: cotización de servicios"),
    ("special_observations", "Observaciones Especiales", ""),
]

# Campos cuyo valor debe quedar en formato 'AAAA-MM-DD' para los <input type="date">.
_DATE_FIELDS = {"contract_date", "signature_date", "start_date", "end_date"}
# Campos cuyo valor debe quedar como número plano para los <input type="number">.
_NUMERIC_FIELDS = {"value", "advance_value"}

NOMBRE_PLANTILLA = "Solicitud_Contrato_Transporte_Material.docx"
_SUBTITULO = "Solicitud de Contrato de Transporte de Material"


def generar_plantilla_transporte(destino):
    """Construye el .docx modelo 'Solicitud de Contrato de Transporte de Material'."""
    return generar_plantilla(destino, _SUBTITULO, TRANSPORTE_CAMPOS)


def extraer_datos_transporte(origen):
    """Lee un .docx diligenciado y devuelve {nombre_input: valor} para pre-llenar el formulario."""
    return extraer_datos(origen, TRANSPORTE_CAMPOS, _DATE_FIELDS, _NUMERIC_FIELDS)
