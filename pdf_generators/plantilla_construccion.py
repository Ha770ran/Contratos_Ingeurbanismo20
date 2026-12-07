# pdf_generators/plantilla_construccion.py
"""Plantilla Word (.docx) de "Solicitud de Contrato de Construcción".

Define los campos del Contrato de Construcción y delega la construcción del .docx y la
extracción de datos en el núcleo genérico 'plantilla_word'. Es la fuente de verdad de
los campos para el flujo de "Pre-llenado Automático desde Plantilla Word" de este
tipo de contrato.

A diferencia de los demás, Construcción tiene especificaciones de obra (parcelación,
lote, área, licencia) y condiciones económicas por m² (valor/m², cuota mensual, número
de cuotas). NO tiene campo de período de pago ni sección de pólizas.

Funciones públicas (usadas por app.py):
    - generar_plantilla_construccion(destino)  -> construye el .docx modelo.
    - extraer_datos_construccion(origen)       -> lee un .docx diligenciado y devuelve {name: valor}.
"""

from pdf_generators.plantilla_word import generar_plantilla, extraer_datos

# --- CAMPOS DEL CONTRATO DE CONSTRUCCIÓN (orden y nombres EXACTOS del formulario) ---
CONSTRUCCION_CAMPOS = [
    # --- Datos generales ---
    ("contract_number", "Número de Contrato", "Ej: 85"),
    ("contract_date", "Fecha del Contrato (AAAA-MM-DD)", "Ej: 2026-11-16"),
    # --- Contratante ---
    ("employer_name", "Nombre o Razón Social del Contratante", "Ej: TRES ESPIGAS SAS"),
    ("employer_nit", "NIT del Contratante", ""),
    ("legal_representative", "Nombre del Representante Legal del Contratante", ""),
    ("legal_representative_id", "Cédula del Representante Legal del Contratante", ""),
    ("employer_address", "Dirección del Contratante", ""),
    # --- Contratista ---
    ("contractor_name", "Nombre o Razón Social del Contratista", "Ej: INGEURBANISMO S.A.S"),
    ("contractor_id", "NIT del Contratista", ""),
    ("legal_representative_contractor", "Nombre del Representante Legal del Contratista", ""),
    ("legal_representative_contractor_id", "Cédula del Representante Legal del Contratista", ""),
    ("contractor_address", "Dirección del Contratista", ""),
    ("contractor_phone", "Teléfono del Contratista", ""),
    ("contractor_email", "Correo Electrónico del Contratista", ""),
    # --- Especificaciones de la obra ---
    ("contract_object", "Objeto de la Construcción", "Ej: una casa unifamiliar"),
    ("parcelacion", "Parcelación / Urbanización", "Ej: Promenade"),
    ("lote", "Lote", "Ej: 38"),
    ("project_city", "Municipio de Ejecución de la Obra", "Ej: Envigado"),
    ("area_m2", "Área a Construir (m²)", "Ej: 315.61"),
    ("license_resolution", "Resolución de Licencia de Construcción (N.º)", "Opcional"),
    ("license_date", "Fecha de la Resolución de Licencia (AAAA-MM-DD)", "Opcional. Ej: 2026-10-01"),
    ("license_authority", "Autoridad que Expide la Licencia (Curaduría)", "Opcional"),
    ("acabados_caracteristicas_precios", "Características y precios de los acabados",
     "Un ítem por renglón; hasta 20 renglones"),
    # --- Condiciones económicas ---
    ("advance_option", "Opción de Anticipo (Anticipo / Pago Anticipado / Sin Anticipo)",
     "Escriba una de las tres opciones"),
    ("value_per_m2", "Valor por Metro Cuadrado (solo números)", "Ej: 3700000"),
    ("value", "Valor Total Aproximado del Contrato (solo números)", "Ej: 1167757000"),
    ("advance_percentage", "Porcentaje de Anticipo (solo números, sin %)", "Ej: 30"),
    ("monthly_payment", "Valor de la Cuota Mensual (solo números)", "Ej: 108469625"),
    ("num_installments", "Número de Cuotas Mensuales", "Ej: 8"),
    # --- Duración y firma ---
    ("contract_time", "Plazo de Entrega / Duración", "Ej: Ocho (8) meses"),
    ("start_date", "Fecha de Inicio del Contrato (AAAA-MM-DD)", "Ej: 2026-12-01"),
    ("end_date", "Fecha de Finalización del Contrato (AAAA-MM-DD)", "Ej: 2027-08-01"),
    ("signing_city", "Municipio de Firma", "Ej: Rionegro"),
    # --- Pólizas y garantías ---
    ("warranties_cum", "Póliza de Cumplimiento del Contrato", ""),
    ("warranties_ant", "Póliza de Anticipo", ""),
    ("warranties_amp_sal", "Póliza de Amparo de Salarios y Prestaciones Sociales", ""),
    ("warranties_rce", "Póliza de Responsabilidad Civil Extracontractual", ""),
    ("warranties_cal", "Póliza de Calidad", ""),
    ("warranties_other", "Otras Pólizas", "Escriba 'No aplica' si no hay"),
    # --- Condiciones especiales ---
    ("offer", "Número de la Oferta Comercial o Cotización", "Opcional"),
    ("special_observations", "Observaciones Especiales", "Opcional"),
]

# Campos cuyo valor debe quedar en formato 'AAAA-MM-DD' para los <input type="date">.
_DATE_FIELDS = {"contract_date", "license_date", "start_date", "end_date"}
# Campos cuyo valor debe quedar como número plano para los <input type="number">.
# NOTA: 'area_m2' se deja como texto porque admite decimales (p. ej. 315.61).
_NUMERIC_FIELDS = {"value_per_m2", "value", "advance_value", "monthly_payment", "num_installments"}
# Campos multilínea: conservan los saltos de línea (máx. 20 renglones) al leer el .docx.
_MULTILINE_FIELDS = {"acabados_caracteristicas_precios"}
_MAX_LINEAS_ACABADOS = 20

NOMBRE_PLANTILLA = "Solicitud_Contrato_Construccion.docx"
_SUBTITULO = "Solicitud de Contrato de Construcción"


def generar_plantilla_construccion(destino):
    """Construye el .docx modelo 'Solicitud de Contrato de Construcción'."""
    return generar_plantilla(destino, _SUBTITULO, CONSTRUCCION_CAMPOS)


def _normalizar_opcion_anticipo(texto):
    """Mapea el texto libre del .docx a 'anticipo' / 'pago_anticipado' / 'sin_anticipo'.

    Tolerante a tildes y mayúsculas; si no se reconoce, devuelve '' para que el formulario
    use su valor por defecto.
    """
    import unicodedata
    s = str(texto or "").strip().lower()
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    if "sin" in s:
        return "sin_anticipo"
    if "pago" in s:
        return "pago_anticipado"
    if "anticip" in s:
        return "anticipo"
    return ""


def extraer_datos_construccion(origen):
    """Lee un .docx diligenciado y devuelve {nombre_input: valor} para pre-llenar el formulario."""
    datos = extraer_datos(
        origen, CONSTRUCCION_CAMPOS, _DATE_FIELDS, _NUMERIC_FIELDS,
        multiline_fields=_MULTILINE_FIELDS, max_lineas=_MAX_LINEAS_ACABADOS,
    )
    if "advance_option" in datos:
        _opt = _normalizar_opcion_anticipo(datos["advance_option"])
        if _opt:
            datos["advance_option"] = _opt
        else:
            datos.pop("advance_option", None)  # texto no reconocido: no preseleccionar
    return datos
