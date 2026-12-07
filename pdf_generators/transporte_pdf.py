# pdf_generators/transporte_pdf.py
"""Generador del Contrato de Transporte de Material en PDF (ReportLab).

Fuente jurídica: 'Documentos/Contrato_Transporte.docx'. Reproduce el clausulado
completo (TREINTA Y UN cláusulas: PRIMERA a TRIGÉSIMA PRIMERA), inyectando de
forma dinámica las variables diligenciadas en el formulario web. Comparte el tema
visual corporativo (pdf_theme.py) y la conversión de montos a letras
(numero_letras.py) con los demás generadores del sistema.
"""

import os
import re
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

from pdf_generators import pdf_theme as _pt  # acceso dinámico a colores (respeta la paleta activa)
from pdf_generators.pdf_theme import (
    PageCursor,
    activar_paleta_por_contratante,
    draw_clause,
    draw_document_header,
    draw_footer,
    draw_paragraph,
    draw_signatures,
    draw_table_flowing,
    fecha_larga_es,
    get_styles,
    section_title_bar,
    variable_table,
)
from pdf_generators.numero_letras import formatear_moneda


def _valor(datos, clave, por_defecto=""):
    """Devuelve el valor del campo si viene diligenciado; si está vacío/None usa el defecto."""
    v = datos.get(clave, "")
    if v is None:
        return por_defecto
    v = str(v).strip()
    return v if v else por_defecto


def _fecha_firma_larga(datos):
    """Convierte 'signature_date' (AAAA-MM-DD) a fecha larga en español.

    Si el valor ya viene como texto libre (p. ej. 'VEINTIUNO (21) de agosto de 2019')
    o no es interpretable, se devuelve tal cual para no perder lo diligenciado.
    """
    raw = _valor(datos, "signature_date", "")
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", raw)
    if m:
        try:
            return fecha_larga_es(datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))))
        except ValueError:
            pass
    return raw or fecha_larga_es()


def _tabla_notificaciones(datos):
    """Construye la tabla de dos columnas con las direcciones de notificación
    (EL CONTRATANTE / EL TRANSPORTADOR), según la Cláusula Décima Séptima."""
    styles = get_styles()

    def celda(texto):
        return Paragraph(texto, styles["cell_value"])

    emp_atencion = _valor(datos, "employer_name", "INGEURBANISMO S.A.S.")
    emp_dir = _valor(datos, "employer_address", "—")
    emp_ciudad = _valor(datos, "employer_city", _valor(datos, "project_city", "—"))
    emp_tel = _valor(datos, "employer_phone", "—")

    con_atencion = _valor(datos, "contractor_contact", _valor(datos, "legal_representative_contractor", "—"))
    con_dir = _valor(datos, "contractor_address", "—")
    con_ciudad = _valor(datos, "contractor_city", "—")
    con_tel = _valor(datos, "contractor_phone", "—")

    rows = [
        [Paragraph("<b>EL CONTRATANTE</b>", styles["cell_label"]),
         Paragraph("<b>EL TRANSPORTADOR</b>", styles["cell_label"])],
        [celda(f"<b>Atención:</b> {emp_atencion}"), celda(f"<b>Atención:</b> {con_atencion}")],
        [celda(f"<b>Dirección:</b> {emp_dir}"), celda(f"<b>Dirección:</b> {con_dir}")],
        [celda(f"<b>Ciudad:</b> {emp_ciudad}"), celda(f"<b>Ciudad:</b> {con_ciudad}")],
        [celda(f"<b>Teléfono:</b> {emp_tel}"), celda(f"<b>Teléfono:</b> {con_tel}")],
    ]
    table = Table(rows, colWidths=[3.5 * inch, 3.5 * inch])
    style_cmds = [
        ("BOX", (0, 0), (-1, -1), 0.75, _pt.COLOR_PRIMARY),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, _pt.COLOR_GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("BACKGROUND", (0, 0), (-1, 0), _pt.COLOR_PRIMARY_LIGHT),
    ]
    for i in range(1, len(rows)):
        bg = _pt.COLOR_ROW_ALT if i % 2 == 0 else _pt.COLOR_ROW_BASE
        style_cmds.append(("BACKGROUND", (0, i), (-1, i), bg))
    table.setStyle(TableStyle(style_cmds))
    return table


def generar_pdf_transporte(datos):
    """
    Genera el PDF del Contrato de Transporte de Material.

    Args:
        datos (dict): Variables del contrato recolectadas desde el formulario web
                      (los montos llegan como número crudo y se formatean aquí).
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    nombre_archivo = f"Contrato_Transporte_{datos.get('contract_number', 'SNT')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    # Paleta y logo según el contratante (grafito INGEURBANISMO / carmín ROMBO / azul por defecto).
    logo_marca = activar_paleta_por_contratante(datos.get("employer_name", ""))
    styles = get_styles()

    numero = _valor(datos, "contract_number", "S/N")
    anio = _valor(datos, "contract_year", str(datetime.now().year))
    doc_ref = f"Contrato de Transporte de Material No. {numero} de {anio}"

    # Montos formateados a moneda + letras (idempotente: respeta textos no numéricos).
    value_fmt = formatear_moneda(datos.get("value", ""))
    advance_value_fmt = formatear_moneda(datos.get("advance_value", ""))

    # Tipo de persona del transportador: 'natural' ajusta la redacción (sin representante legal).
    es_natural = str(datos.get("contractor_person_type", "")).strip().lower() == "natural"

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---
    draw_document_header(c, cursor, "Contrato de Transporte de Material", doc_ref, logo_path=logo_marca)

    billing_unit_iva = _valor(datos, "billing_unit_iva", "por hora labor, con IVA")
    data_for_table = [
        ("Número de Contrato:", numero),
        ("Año del Contrato:", anio),
        ("Fecha del Contrato:", _valor(datos, "contract_date")),
        ("Ciudad de Suscripción:", _valor(datos, "signing_city")),
        ("Nombre del Contratante:", _valor(datos, "employer_name")),
        ("NIT del Contratante:", _valor(datos, "employer_nit")),
        ("Domicilio Principal del Contratante:", _valor(datos, "employer_domicile")),
        ("Representante Legal del Contratante:", _valor(datos, "legal_representative")),
        ("C.C. Representante Legal Contratante:", _valor(datos, "legal_representative_id")),
        ("Nombre del Transportador:", _valor(datos, "contractor_name")),
        ("NIT del Transportador:", _valor(datos, "contractor_id")),
        ("Domicilio Principal del Transportador:", _valor(datos, "contractor_domicile")),
        ("Representante Legal del Transportador:", _valor(datos, "legal_representative_contractor")),
        ("C.C. Representante Legal Transportador:", _valor(datos, "legal_representative_contractor_id")),
        ("Objeto / Material a Transportar:", _valor(datos, "contract_object")),
        ("Proyecto / Obra:", _valor(datos, "project_name")),
        ("Contrato Marco de Origen:", _valor(datos, "framework_contract")),
        ("Ciudad / Lugar de Ejecución:", _valor(datos, "project_city")),
        ("Plazo del Contrato:", _valor(datos, "contract_time")),
        ("Fecha de Inicio:", _valor(datos, "start_date")),
        ("Fecha de Finalización:", _valor(datos, "end_date")),
        ("Valor / Tarifa Unitaria:", value_fmt),
        ("Modalidad y Régimen de IVA:", billing_unit_iva),
        ("Valor del Anticipo (si aplica):", advance_value_fmt),
        ("Periodicidad y Forma de Pago:", _valor(datos, "payment_frequency")),
        ("Plazo de Pago (tras radicación):", _valor(datos, "payment_term_days")),
        ("Retegarantía:", _valor(datos, "retention_guarantee")),
        ("Antigüedad Máxima de Vehículos:", _valor(datos, "max_vehicle_age")),
        ("Póliza de Cumplimiento:", _valor(datos, "warranties_cum")),
        ("Póliza Buen Manejo del Anticipo:", _valor(datos, "warranties_ant")),
        ("Póliza Salarios y Prestaciones:", _valor(datos, "warranties_amp_sal")),
        ("Póliza Resp. Civil Extracontractual:", _valor(datos, "warranties_rce")),
        ("Póliza de Calidad:", _valor(datos, "warranties_cal")),
        ("SOAT / Seguro de Automóviles / Otras:", _valor(datos, "warranties_other")),
        ("Anexos del Contrato:", _valor(datos, "contract_annexes")),
        ("Observaciones Especiales:", _valor(datos, "special_observations")),
    ]
    if es_natural:
        # Persona natural: sin representante legal; el NIT pasa a ser la cédula del transportador.
        _sin_rep = {"Representante Legal del Transportador:", "C.C. Representante Legal Transportador:"}
        data_for_table = [
            ("C.C. del Transportador:" if lbl == "NIT del Transportador:" else lbl, val)
            for (lbl, val) in data_for_table if lbl not in _sin_rep
        ]
    tabla = variable_table(data_for_table, col_widths=[2.8 * inch, 4.2 * inch])
    draw_table_flowing(c, cursor, tabla, doc_ref)

    # --- PÁRRAFOS DE APERTURA (PARTES) ---
    emp_name = _valor(datos, "employer_name", "EL CONTRATANTE")
    emp_nit = _valor(datos, "employer_nit", "N/A")
    emp_domicile = _valor(datos, "employer_domicile", _valor(datos, "project_city", "N/A"))
    emp_rep = _valor(datos, "legal_representative", "N/A")
    emp_rep_id = _valor(datos, "legal_representative_id", "N/A")
    con_name = _valor(datos, "contractor_name", "EL TRANSPORTADOR")
    con_nit = _valor(datos, "contractor_id", "N/A")
    con_domicile = _valor(datos, "contractor_domicile", "N/A")
    con_rep = _valor(datos, "legal_representative_contractor", "N/A")
    con_rep_id = _valor(datos, "legal_representative_contractor_id", "N/A")

    intro_text = (
        "El presente contrato de transporte, el cual se regirá por las cláusulas consignadas en el presente "
        "documento y en lo no previsto en ellas por la ley colombiana, se celebra entre las partes que se "
        "identifican a continuación:"
    )
    draw_paragraph(c, cursor, intro_text, styles["intro"], doc_ref)

    if es_natural:
        transportador_txt = (
            f"<b>EL TRANSPORTADOR:</b> {con_name}, mayor de edad, identificado(a) con cédula de ciudadanía "
            f"N° {con_nit} y con domicilio principal en la ciudad de {con_domicile}.<br/><br/>"
        )
        cierre_partes = (
            "Para los efectos del presente Contrato, las partes antes identificadas se denominarán "
            "colectivamente Las Partes."
        )
    else:
        transportador_txt = (
            f"<b>EL TRANSPORTADOR:</b> {con_name} identificado con Nit. N° {con_nit} representado legalmente por "
            f"{con_rep}, identificado con C.C. {con_rep_id} y con domicilio principal en la ciudad de "
            f"{con_domicile}.<br/><br/>"
        )
        cierre_partes = (
            "Para los efectos del presente Contrato, las personas jurídicas antes identificadas se denominarán "
            "colectivamente Las Partes."
        )
    partes_text = (
        f"<b>EL CONTRATANTE:</b> {emp_name} identificado(a) con Nit. {emp_nit} y con domicilio principal en la "
        f"ciudad de {emp_domicile}, representada legalmente por {emp_rep} mayor de edad e identificado con "
        f"cédula de ciudadanía N° {emp_rep_id}.<br/><br/>"
        + transportador_txt
        + cierre_partes
    )
    draw_paragraph(c, cursor, partes_text, styles["clause_body"], doc_ref)

    # --- VARIABLES DINÁMICAS PARA EL CLAUSULADO ---
    objeto = _valor(datos, "contract_object", "EL TRANSPORTE DE MERCANCÍA DEL PROYECTO")
    proyecto = _valor(datos, "project_name", "[Proyecto no especificado]")
    framework = _valor(datos, "framework_contract", "[contrato marco no especificado]")
    pickup = _valor(
        datos, "pickup_delivery_sites",
        "los sitios que le indique el contratante y que se encuentren relacionados con el Proyecto, "
        "entregándolos en los sitios que disponga el contratante, Director de Obra o su Administrador de Obra",
    )
    plazo = _valor(datos, "contract_time", "[plazo no especificado]")
    inicio = _valor(datos, "start_date", "[fecha de inicio no especificada]")
    fin = _valor(datos, "end_date", "[fecha de finalización no especificada]")
    liq_bilateral = _valor(datos, "bilateral_liquidation_term", "dos (2) meses")
    liq_unilateral = _valor(datos, "unilateral_liquidation_term", "un (1) mes")
    precio = value_fmt or "[valor/tarifa no especificado]"
    forma_pago = _valor(
        datos, "payment_frequency",
        "El TRANSPORTADOR presentará de forma mensual la respectiva factura o cuenta de cobro, por el valor "
        "causado durante el mes facturado",
    )
    plazo_pago = _valor(datos, "payment_term_days", "treinta (30) días")
    retegarantia = _valor(
        datos, "retention_guarantee",
        "No se aplicará retegarantía al presente contrato, ya que se pagará la factura, previo visto bueno del "
        "contratante",
    )
    antiguedad = _valor(datos, "max_vehicle_age", "siete (7) años")
    multa_retraso = _valor(
        datos, "delay_fine_rate",
        "uno por ciento (1%) por cada día natural de retraso hasta un máximo del diez por ciento (10%)",
    )
    multa_siso = _valor(datos, "siso_maap_fine_rate", "dos por ciento (2%)")
    clausula_penal = _valor(datos, "penal_clause_rate", "veinte por ciento (20%)")
    anexos = _valor(datos, "contract_annexes", "Anexo 1: cotización de servicios")
    advance_txt = advance_value_fmt or "No aplica"

    cursor.y -= 4

    clausulas = [
        (
            "PRIMERA. OBJETO:",
            f"Por virtud del presente Contrato EL TRANSPORTADOR se obliga a realizar {objeto}, originado del "
            f"contrato marco {framework} a cambio de un precio, en los sitios donde EL CONTRATANTE indique en "
            f"el presente contrato.<br/><br/>"
            "<b>Parágrafo:</b> EL TRANSPORTADOR deberá ejecutar la actividad objeto del presente contrato y "
            "todas las que directa o indirectamente se relacionen con ella, una vez EL CONTRATANTE lo requiera "
            "por escrito o telefónicamente, debiendo el primero cumplir con lo requerido de manera diligente y "
            "oportuna.",
        ),
        (
            "SEGUNDA. LUGAR DE EJECUCIÓN DEL CONTRATO:",
            f"EL TRANSPORTADOR deberá llevar a cabo el transporte del (los) bien(es) indicado(s) en la Cláusula "
            f"Primera, recogiéndolos y entregándolos en {pickup}.<br/><br/>"
            "<b>Parágrafo Primero:</b> EL TRANSPORTADOR deberá velar porque se deje constancia de la entrega "
            "del (los) bien(es) indicado(s) en la Cláusula Primera y del estado de la entrega.<br/><br/>"
            "<b>Parágrafo Segundo:</b> EL TRANSPORTADOR declara conocer y aceptar las condiciones locales del "
            "sitio donde se va a ejecutar el objeto contractual y sus obligaciones relacionadas, su "
            "localización y configuración del terreno, accesos y demás circunstancias particulares y generales "
            "que de cualquier forma puedan incidir en el valor, desarrollo y ejecución del objeto contratado. "
            "Por lo anterior, EL TRANSPORTADOR acepta como propios todos los riesgos y costos derivados de la "
            "materialización del conocimiento declarado, asume en forma directa todos los daños que pueda sufrir "
            "su personal, sus bienes, dotaciones y equipos por cualquier causa, y no podrá repetir contra EL "
            "CONTRATANTE por concepto de las indemnizaciones que deba pagar a terceros. EL TRANSPORTADOR será el "
            "único responsable por los daños que cause a terceros, al medio ambiente, a empleados o bienes de EL "
            "CONTRATANTE y a su propio personal. Si EL CONTRATANTE llegase a pagar alguna indemnización por "
            "daños imputables a EL TRANSPORTADOR, tendrá derecho a repetir contra éste por la totalidad de la "
            "indemnización asumida y a ejercer el derecho de retención sobre los bienes o cuentas por pagar de "
            "EL TRANSPORTADOR que se encuentren en su poder.",
        ),
        (
            "TERCERA. CONDUCTOR, COMBUSTIBLE Y REPARACIONES DEL VEHÍCULO:",
            "EL TRANSPORTADOR suministrará al conductor del vehículo, su salario, prestaciones sociales, "
            "seguridad social, salud, alimentación, vivienda y demás gastos. EL TRANSPORTADOR deberá asumir el "
            "combustible, mantenimiento del vehículo, gastos en arreglos y reparaciones, etc.",
        ),
        (
            "CUARTA. PLAZO, VIGENCIA Y LIQUIDACIÓN DEL CONTRATO:",
            f"<b>4.1. Plazo.</b> El presente contrato tendrá un plazo de {plazo} contados desde el día {inicio} "
            f"hasta el día {fin}, cuyo inicio será con la firma del presente documento o mediante acta de inicio "
            f"por las partes. En caso de que las Partes no manifiesten su intención de darlo por terminado en el "
            f"vencimiento del plazo, éste procederá a prorrogarse de manera automática por el mismo plazo "
            f"inicialmente pactado. En caso de presentarse suspensión en el proyecto y contrato marco, el "
            f"presente contrato también será suspendido por los mismos términos, sin reconocer o pagar valores "
            f"por la suspensión.<br/><br/>"
            f"<b>4.2. Vigencia y Liquidación.</b> La liquidación de mutuo acuerdo se realizará dentro de los "
            f"{liq_bilateral} siguientes a la fecha del acta de recibo final del contratista al contratante y "
            f"contando con visto bueno del contratante. Si no hay acuerdo, EL CONTRATANTE realizará la "
            f"liquidación unilateral del contrato dentro de {liq_unilateral} siguiente, y ésta obligará a EL "
            f"TRANSPORTADOR. En caso de terminación anticipada de EL CONTRATANTE a EL TRANSPORTADOR sin "
            f"presentar conflictos en EL TRANSPORTADOR, se le pagará lo realmente ejecutado hasta la fecha, "
            f"previo descuento de deudas a favor del contratante si las hubiere.",
        ),
        (
            "QUINTA. PRECIO:",
            f"Como contraprestación al servicio prestado, EL CONTRATANTE pagará a EL TRANSPORTADOR la suma de "
            f"{precio} {billing_unit_iva}, de acuerdo a lo ejecutado en el mes. Para emitir el pago, el "
            f"contratista deberá allegar un informe detallado de las horas laboradas durante el mes, indicando "
            f"el recorrido y el tiempo, además, estar aprobada previamente por el contratante o a quien "
            f"delegue.<br/><br/>"
            "En caso de alguna incompatibilidad con el valor facturado, Las Partes podrán corroborar durante la "
            "ejecución del presente contrato o en su liquidación, que éste se encuentre conforme a lo "
            "efectivamente realizado por EL TRANSPORTADOR.<br/><br/>"
            "<b>Parágrafo Primero:</b> EL TRANSPORTADOR manifiesta que los precios determinados en este contrato "
            "incluyen todos los costos directos e indirectos requeridos para la correcta ejecución del objeto "
            "contractual y que por lo tanto asume todas las variaciones en la rentabilidad del negocio, toda vez "
            "que, mediante el valor pactado, se entienden enteramente remuneradas todas las obligaciones y "
            "riesgos asumidos por EL TRANSPORTADOR.",
        ),
        (
            "SEXTA. FORMA DE PAGO:",
            f"{forma_pago}.<br/><br/>"
            "<b>Parágrafo Primero:</b> Al momento del pago, EL CONTRATANTE eliminará los centavos, aproximando "
            "la cifra por pagar al peso más cercano. El pago se efectuará mediante transferencia electrónica en "
            "la cuenta bancaria que informe el representante legal de EL TRANSPORTADOR.<br/><br/>"
            "<b>Parágrafo Segundo:</b> Para EL CONTRATANTE proceder a realizar los pagos, EL TRANSPORTADOR "
            "deberá presentar una factura o cuenta de cobro según su régimen tributario, indicando el número de "
            "cuenta bancaria, el valor del IVA cuando se cause, el Tipo de Contrato y su numeración consecutiva, "
            "adjuntando el Acta de avance o Constancia de Recibido a Satisfacción, los soportes de seguridad "
            "social del personal cuando aplique y la constancia de pago de las pólizas exigidas en el presente "
            f"Contrato.<br/><br/>"
            f"<b>Parágrafo Tercero:</b> Una vez radicada la factura en las oficinas de EL CONTRATANTE, éste "
            f"procederá al respectivo trámite para aprobación y posterior pago, para lo cual tendrá un término "
            f"de {plazo_pago} siguientes a su radicación, siempre y cuando se hayan entregado los documentos "
            f"soporte requeridos. En caso de errores u omisiones, el término empezará a contar nuevamente a "
            f"partir de la última fecha de radicación. EL CONTRATANTE se reserva el derecho de no pagar alguna "
            f"factura, sin que ello constituya incumplimiento o mora, cuando exista incumplimiento del objeto "
            f"contractual, no se cumplan los requisitos de esta cláusula, EL TRANSPORTADOR no esté al día en la "
            f"documentación exigida o no haya adquirido, renovado y/o pagado las pólizas requeridas.",
        ),
        (
            "SÉPTIMA. RETEGARANTÍA, RETENCIONES Y DESCUENTOS:",
            "<b>7.1. Retenciones.</b> EL CONTRATANTE podrá retener y, de ser el caso, descontar a EL "
            "TRANSPORTADOR de sus facturas o de cualquier monto que le adeude, cuando suministre material, "
            "equipos, herramientas, dotación o elementos de protección personal (EPP), alimentación, alojamiento "
            "o transporte a los trabajadores, o combustible para los vehículos, equipos o máquinas de EL "
            "TRANSPORTADOR, sus proveedores o subcontratistas, o cuando EL TRANSPORTADOR no haya pagado las "
            "pólizas requeridas en el mes siguiente a su expedición. Para tal efecto, EL TRANSPORTADOR autoriza "
            "de forma irrevocable a EL CONTRATANTE para realizar el respectivo descuento por el valor adeudado "
            f"de los pagos pendientes.<br/><br/>"
            f"<b>7.2. Retegarantía.</b> {retegarantia}.",
        ),
        (
            "OCTAVA. IMPUESTOS:",
            "Estarán a cargo de EL TRANSPORTADOR todos los impuestos, tasas, contribuciones, garantías y "
            "seguros que se originen por la ejecución de las Actividades y las obligaciones derivadas del "
            "presente Contrato. EL CONTRATANTE efectuará las retenciones en la fuente a que haya lugar. EL "
            "TRANSPORTADOR se obliga a dar cumplimiento a las disposiciones sobre facturación, a defender e "
            "indemnizar a EL CONTRATANTE de cualquier perjuicio por el incumplimiento de las normas tributarias "
            "y a utilizar todos los beneficios tributarios vigentes que puedan afectar la tarifa y/o pagos del "
            "Contrato.",
        ),
        (
            "NOVENA. OBLIGACIONES DE EL TRANSPORTADOR:",
            "En desarrollo del presente Contrato EL TRANSPORTADOR se obliga expresamente a: transportar de "
            "forma oportuna y diligente los bienes descritos en la Cláusula Primera; adquirir y mantener "
            "vigentes las licencias y permisos exigidos por las autoridades de tránsito; emplear conductores con "
            "amplia experiencia e idoneidad; realizar los recorridos que determine EL CONTRATANTE; asumir el "
            "valor del combustible, lubricantes y mantenimiento de los vehículos; mantener vigente el Seguro "
            "Obligatorio de Accidentes de Tránsito (SOAT) y una Póliza de Responsabilidad Civil o Seguro de "
            "Automóviles para cada vehículo; realizar la revisión técnico-mecánica en los periodos legales; "
            "descargar y suministrar, cuando EL CONTRATANTE lo solicite, los datos del sistema de grabación "
            "(VDR) o de posicionamiento global (GPS); proporcionar una fuerza laboral suficiente y entrenada; "
            "afiliar, cotizar y pagar oportunamente al Sistema de Seguridad Social (salud, pensiones, riesgos "
            "laborales y parafiscales) del personal que utilice; suministrar los elementos de protección "
            "personal (EPP); reportar cualquier accidente laboral dentro de las doce (12) horas siguientes; "
            "constituir, entregar y mantener vigentes las garantías y seguros; actuar de buena fe y guardar "
            "confidencialidad; y cumplir las demás obligaciones que se deriven de la naturaleza del "
            "Contrato.<br/><br/>"
            "<b>Parágrafo:</b> El incumplimiento de las obligaciones relativas al ingreso de personal y de "
            "vehículos facultará a EL CONTRATANTE para suspender los pagos pendientes y/o prohibir el ingreso de "
            "personal, equipos, máquinas y vehículos al lugar de ejecución, sin perjuicio de las demás sanciones "
            "previstas en el presente documento.",
        ),
        (
            "DÉCIMA. OBLIGACIONES DE EL CONTRATANTE:",
            "En desarrollo del presente Contrato EL CONTRATANTE se obliga expresamente a: pagar a EL "
            "TRANSPORTADOR el precio del presente Contrato en los términos estipulados; e informar a EL "
            "TRANSPORTADOR cualquier cambio o modificación que genere efectos sobre la prestación del servicio "
            "contratado.",
        ),
        (
            "DÉCIMA PRIMERA. CONDUCTOR, COMBUSTIBLE Y REPARACIONES DEL VEHÍCULO:",
            "EL TRANSPORTADOR suministrará al conductor del vehículo, por consiguiente, deberá pagar debidamente "
            "su salario, prestaciones sociales, seguridad social, salud, alimentación, vivienda y demás gastos. "
            "EL TRANSPORTADOR deberá asumir el combustible, mantenimiento del vehículo, gastos en arreglos y "
            "reparaciones, etc.",
        ),
        (
            "DÉCIMA SEGUNDA. REQUISITOS DEL O LOS VEHÍCULOS:",
            f"EL TRANSPORTADOR garantiza que los vehículos que utilice para dar cumplimiento a las obligaciones "
            f"del presente Contrato se encuentran en óptimas condiciones mecánicas y operativas. Adicionalmente "
            f"EL TRANSPORTADOR garantiza que los vehículos no tienen más de {antiguedad} de antigüedad, cuentan "
            f"con cinturones de seguridad, sillas reclinables, aire acondicionado, llantas tipo MT o AT, "
            f"martillo rompe vidrio, señalización de las salidas de emergencia, dispositivo de control de "
            f"conducción segura, kit ambiental, botiquín de primeros auxilios y alarma de reversa.",
        ),
        (
            "DÉCIMA TERCERA. REVISIÓN TÉCNICA Y AUDITORÍA:",
            "EL CONTRATANTE designará un funcionario de mantenimiento que hará una verificación del estado de "
            "los vehículos antes del inicio del Contrato, consignada en el formato de inspección periódica de "
            "equipos. En caso de que el vehículo no esté en condiciones óptimas, EL TRANSPORTADOR deberá hacer "
            "las reparaciones necesarias o reemplazarlo por otro que será sometido a la misma revisión. EL "
            "CONTRATANTE podrá realizar en cualquier momento auditorías o chequeos del estado de los "
            "vehículos.<br/><br/>"
            "<b>Parágrafo:</b> La inspección de los vehículos que realice EL CONTRATANTE no exonera a EL "
            "TRANSPORTADOR de realizar revisiones constantes a sus vehículos y de responder por cualquier daño "
            "que ocasione.",
        ),
        (
            "DÉCIMA CUARTA. CONDUCTOR VINCULADO POR EL TRANSPORTADOR:",
            "En caso de que sea EL TRANSPORTADOR quien vincule el conductor, éste se obliga a que sus "
            "conductores cumplan con altos estándares de seguridad en la conducción y con todas las normas de "
            "seguridad vial, salud ocupacional y manejo ambiental. EL TRANSPORTADOR deberá realizar los exámenes "
            "y controles necesarios para garantizar que los conductores no presten sus servicios bajo el influjo "
            "del alcohol o sustancias psicotrópicas; adoptará las medidas para que tomen los tiempos de reposo "
            "necesarios; no excederá la jornada máxima de trabajo autorizada; y exigirá la licencia de "
            "conducción vigente y apropiada a la categoría del vehículo.<br/><br/>"
            "<b>Parágrafo:</b> En cualquier momento, EL CONTRATANTE podrá solicitar a EL TRANSPORTADOR que un "
            "conductor sea removido de su cargo, obligándose éste a suministrar de manera inmediata un nuevo "
            "conductor.",
        ),
        (
            "DÉCIMA QUINTA. SEGUROS:",
            f"Para garantizar las obligaciones establecidas, EL TRANSPORTADOR tramitará las garantías "
            f"necesarias, donde el tomador, asegurado y beneficiario será EL CONTRATANTE y el afianzado será EL "
            f"TRANSPORTADOR. EL TRANSPORTADOR deberá asegurar el cumplimiento de sus obligaciones mediante, entre "
            f"otras: Póliza de Cumplimiento ({_valor(datos, 'warranties_cum', 'según se pacte')}); Buen Manejo "
            f"del Anticipo ({_valor(datos, 'warranties_ant', 'según se pacte')}); Salarios y Prestaciones "
            f"({_valor(datos, 'warranties_amp_sal', 'según se pacte')}); Responsabilidad Civil Extracontractual "
            f"({_valor(datos, 'warranties_rce', 'según se pacte')}) que ampare predios, labores y operaciones, "
            f"patronal, contratistas y subcontratistas, cruzada, bienes bajo cuidado, tenencia o control y "
            f"vehículos propios y no propios; Calidad ({_valor(datos, 'warranties_cal', 'según se pacte')}); y "
            f"las demás ({_valor(datos, 'warranties_other', 'SOAT y seguro de automóviles')}).<br/><br/>"
            "<b>Parágrafo Primero:</b> EL TRANSPORTADOR se obliga igualmente a tener vigentes las pólizas "
            "propias del vehículo.<br/><br/>"
            "<b>Parágrafo Segundo:</b> El pago de la prima correrá por cuenta de EL TRANSPORTADOR. Cuando haya "
            "modificación del plazo o del valor del contrato, EL TRANSPORTADOR deberá acogerse a la modificación "
            "de la garantía o seguro para conservar el monto porcentual y la vigencia mencionada en el contrato "
            "y/u otrosí, y no podrá modificar, revocar o cancelar la garantía o seguro sin previa autorización "
            "escrita de EL CONTRATANTE.",
        ),
        (
            "DÉCIMA SEXTA. REPRESENTANTE DE LAS PARTES:",
            "EL TRANSPORTADOR se obliga, dentro de los cinco (5) días calendario siguientes a la firma de este "
            "Contrato o a la suscripción del Acta de Inicio, a designar un representante autorizado y competente "
            "para actuar en su nombre en todo lo relativo a la ejecución de la actividad. El representante de EL "
            "CONTRATANTE será el administrador del presente contrato. Las facultades del Representante de EL "
            "CONTRATANTE serán, entre otras: aprobar o rechazar las cuentas que presente EL TRANSPORTADOR; "
            "emitir el visto bueno al objeto contractual; verificar que el personal, equipos y herramientas sean "
            "calificados e idóneos; inspeccionar y aceptar o rechazar los materiales; resolver las consultas; y "
            "firmar todas las actas derivadas de la ejecución del Contrato.",
        ),
        (
            "DÉCIMA SÉPTIMA. NOTIFICACIONES:",
            "Cualquier notificación o comunicación exigida o permitida en el presente Contrato deberá ser "
            "realizada por escrito y entregada personalmente, por correo certificado o correo electrónico a las "
            "direcciones que se relacionan a continuación, sin perjuicio de las nuevas instrucciones que puedan "
            "recibirse de EL CONTRATANTE.",
        ),
        (
            "DÉCIMA OCTAVA. INCUMPLIMIENTO:",
            "Cuando EL TRANSPORTADOR no esté cumpliendo con todas o alguna de las obligaciones contractuales, "
            "deberá tomar las medidas correctivas necesarias y suficientes, sin que por ello se cause costo "
            "adicional alguno para EL CONTRATANTE. Si dentro del plazo dado logra subsanar la situación, no se "
            "configurará incumplimiento; en caso contrario, se configurará el incumplimiento de las obligaciones "
            "a su cargo, pudiendo EL CONTRATANTE imponer las sanciones del caso y dar por terminada parcial o "
            "totalmente la ejecución de la actividad. EL TRANSPORTADOR deberá pagar todos los gastos y costos "
            "ocasionados por el incumplimiento dentro de los treinta (30) días siguientes a la presentación de "
            "la factura correspondiente, pudiendo EL CONTRATANTE compensarlos contra la retención de garantía, "
            "el pago mensual o cualquier suma debida.",
        ),
        (
            "DÉCIMA NOVENA. MULTAS, PENALIDADES Y CLÁUSULA PENAL:",
            f"<b>19.1. Penalidades.</b> En caso de incumplimiento por parte de EL TRANSPORTADOR en cualquiera de "
            f"las obligaciones de este contrato, sus anexos y otrosíes, EL CONTRATANTE queda facultado para "
            f"efectuar retenciones con fines de sanción y/o sancionar a EL TRANSPORTADOR, siempre que el "
            f"incumplimiento sea injustificado y atribuible a éste. En caso de incumplimiento o cuando peligrara "
            f"la calidad o el cumplimiento del plazo final, EL CONTRATANTE podrá continuar con el Contrato "
            f"aplicando a EL TRANSPORTADOR una penalización del {multa_retraso} del valor del contrato, sin "
            f"perjuicio de las acciones legales que le asistan. Superado dicho porcentaje, EL CONTRATANTE podrá "
            f"acumulativamente terminar unilateralmente el Contrato, suspender el pago de las facturas "
            f"pendientes, reclamar judicialmente las indemnizaciones a que haya lugar y hacer efectiva la "
            f"retención en garantía.<br/><br/>"
            f"<b>19.2. Procedimiento.</b> Configurado un incumplimiento, EL CONTRATANTE notificará por escrito a "
            f"EL TRANSPORTADOR, quien tendrá tres (3) días hábiles para rendir descargos. EL CONTRATANTE "
            f"analizará los argumentos y, dentro de los diez (10) días siguientes, informará si hubo lugar o no "
            f"a la retención con fines de sanción o a la sanción.<br/><br/>"
            f"<b>19.3. Multas SISO y MAAP.</b> La inobservancia de las normas de Seguridad Industrial y Salud "
            f"Ocupacional (SISO) y de Manejo Ambiental y Asuntos Públicos y Comunitarios (MAAP) dará derecho a "
            f"EL CONTRATANTE a imponer multas diarias sucesivas equivalentes hasta del {multa_siso} del valor "
            f"total del contrato por cada falta, sin que el monto total exceda del veinte por ciento (20%) del "
            f"valor total del contrato. La reincidencia facultará a EL CONTRATANTE para dar por terminado el "
            f"presente contrato.<br/><br/>"
            f"<b>19.4. Cláusula Penal.</b> El incumplimiento por cualquiera de las partes de la totalidad o de "
            f"alguna de las obligaciones derivadas del presente contrato dará derecho a la parte cumplida para "
            f"exigir a la incumplida, a título de pena, el {clausula_penal} del valor total del contrato, sin "
            f"perjuicio de obtener el pago de la totalidad de la indemnización de los demás perjuicios causados. "
            f"La presente cláusula presta mérito ejecutivo para las partes, conforme a los artículos 870 del "
            f"Código de Comercio y 1546 y 1600 del Código Civil.",
        ),
        (
            "VIGÉSIMA. COMPENSACIÓN:",
            "EL TRANSPORTADOR autoriza desde ahora a EL CONTRATANTE para deducir y/o compensar directamente de "
            "las sumas que estén en su poder y a favor de EL TRANSPORTADOR, los dineros que por cualquier "
            "concepto laboral, civil, comercial, etc., hubiere tenido que pagar o le cobren y sean debidos por "
            "éste, sin que por efectuar dicho pago pueda derivársele responsabilidad alguna a EL CONTRATANTE, y "
            "sin perjuicio de las acciones legales pertinentes.",
        ),
        (
            "VIGÉSIMA PRIMERA. TERMINACIÓN ANTICIPADA DEL CONTRATO:",
            "El presente contrato podrá terminar de forma anticipada cuando se configure uno o varios de los "
            "siguientes supuestos: la terminación total o parcial del Contrato Marco; la disolución de la "
            "persona jurídica de cualquiera de Las Partes; la incapacidad financiera de alguna de ellas; la "
            "cesión de derechos u obligaciones o la subcontratación sin autorización previa y escrita de EL "
            "CONTRATANTE; la ocurrencia de un evento de fuerza mayor o caso fortuito que implique un retraso "
            "igual o superior a la cuarta parte de la duración del Contrato; el abandono de la actividad por un "
            "plazo superior a cinco (5) días continuos o quince (15) días discontinuos; el incumplimiento de "
            "cualquiera de las obligaciones pactadas; el mutuo acuerdo de Las Partes por escrito; o la decisión "
            "unilateral de EL CONTRATANTE comunicada con cinco (5) días de anticipación, caso en el cual sólo se "
            "pagará lo efectivamente ejecutado y recibido a satisfacción, excluyendo cualquier concepto por "
            "Administración, Imprevistos o Utilidad.",
        ),
        (
            "VIGÉSIMA SEGUNDA. SUSPENSIÓN:",
            "<b>22.1. Suspensión de la Actividad.</b> EL CONTRATANTE tendrá la facultad de suspender en "
            "cualquier momento, de forma temporal y en todo o en parte, los servicios contratados, por causas "
            "justificadas, sin que ello implique la terminación del contrato, notificando a EL TRANSPORTADOR las "
            "causas, la fecha de inicio de la suspensión y la fecha probable de reanudación; en este caso la "
            "fecha de terminación de los servicios se prorrogará en igual proporción al periodo de suspensión. "
            "Así mismo, se suspenderá el contrato cuando EL CLIENTE decida suspender total o parcialmente el "
            "Contrato Marco.<br/><br/>"
            "<b>22.2. Reanudación.</b> Una vez configurada la suspensión, Las Partes de común acuerdo "
            "establecerán las condiciones de tiempo, modo y lugar de su reanudación. En caso de superar el tope "
            "de reanudación o de no existir acuerdo, se procederá a la terminación y liquidación del Contrato.",
        ),
        (
            "VIGÉSIMA TERCERA. FUERZA MAYOR:",
            "Las Partes únicamente podrán exonerarse de responsabilidad por el incumplimiento de sus "
            "obligaciones por razones de fuerza mayor o caso fortuito, es decir, por todo evento irresistible e "
            "impredecible, salvo que sobrevenga por su culpa o durante la mora. La parte que invoque fuerza mayor "
            "deberá notificar a la otra en un plazo no mayor a dos (2) días calendario e intentará por todos los "
            "medios remediar las consecuencias. EL TRANSPORTADOR no podrá alegar como fuerza mayor la entrega "
            "tardía de insumos por proveedores, la falta o ineficiencia de su personal, ni huelgas o paros.",
        ),
        (
            "VIGÉSIMA CUARTA. TRANSPORTADOR INDEPENDIENTE:",
            "EL TRANSPORTADOR se considera un transportador independiente y no como representante, intermediario "
            "o trabajador de EL CONTRATANTE y/o EL CLIENTE. EL TRANSPORTADOR se compromete a asumir todos los "
            "riesgos y a ejecutar la actividad con sus propios medios y absoluta autonomía técnica y directiva, y "
            "defenderá e indemnizará a EL CONTRATANTE y/o EL CLIENTE de todo perjuicio derivado de cualquier "
            "demanda, reclamo, denuncia, sanción o litigio que surja con ocasión del incumplimiento de esta "
            "cláusula.",
        ),
        (
            "VIGÉSIMA QUINTA. CESIÓN Y SUBCONTRATACIÓN:",
            "<b>25.1. Cesión del Contrato.</b> EL TRANSPORTADOR no podrá ceder el presente Contrato, ni los "
            "derechos u obligaciones emanados del mismo, sin previo consentimiento escrito y expreso de EL "
            "CONTRATANTE.<br/><br/>"
            "<b>25.2. Subcontratación.</b> EL TRANSPORTADOR podrá, previa autorización escrita de EL "
            "CONTRATANTE, subcontratar actividades específicas con terceros, exigiéndoles las mismas garantías y "
            "seguros. La subcontratación no liberará a EL TRANSPORTADOR de sus obligaciones, quien continuará "
            "siendo el directamente responsable ante EL CONTRATANTE por cualquier acto o incumplimiento de los "
            "subcontratistas autorizados.",
        ),
        (
            "VIGÉSIMA SEXTA. INDEMNIDAD:",
            "EL TRANSPORTADOR deberá mantener a EL CONTRATANTE, a sus representantes y empleados, indemnes y "
            "libres de los daños y perjuicios que puedan derivarse de todo reclamo, demanda, litigio, acción "
            "judicial y fallo que se entable contra EL CONTRATANTE por causa de las acciones u omisiones de EL "
            "TRANSPORTADOR, sus agentes, empleados o subcontratistas autorizados. Será a cargo de EL "
            "TRANSPORTADOR la responsabilidad civil frente a terceros. Durante los cinco (5) años después de "
            "liquidado el contrato, EL TRANSPORTADOR continuará obligado a mantener libre, defender e indemnizar "
            "a EL CONTRATANTE de todo perjuicio que llegare a sufrir con ocasión de la ejecución de la Obra.",
        ),
        (
            "VIGÉSIMA SÉPTIMA. CONFIDENCIALIDAD:",
            "La información que Las Partes conozcan en virtud del presente Contrato se considera confidencial, y "
            "por tanto La Parte que la reciba no la podrá divulgar ni utilizar en su propio beneficio o de "
            "terceros, excluyéndose la información que deba ser suministrada por mandato legal o por orden de "
            "autoridad competente. Cada Parte será responsable por la divulgación de la Información Confidencial "
            "que realicen sus representantes, funcionarios, empleados, agentes, asesores y/o afiliadas.",
        ),
        (
            "VIGÉSIMA OCTAVA. LEY APLICABLE Y RESOLUCIÓN DE CONFLICTOS:",
            "<b>28.1. Ley Aplicable.</b> La validez, interpretación y ejecución de este Contrato se regirá por "
            "las leyes de la República de Colombia.<br/><br/>"
            "<b>28.2. Cláusula compromisoria.</b> Toda controversia o diferencia relativa a este contrato se "
            "resolverá por un Tribunal de Arbitramento que funcionará en el Centro de Arbitraje y Conciliación "
            "de la Cámara de Comercio de Medellín, cuyos árbitros serán nombrados de común acuerdo por Las Partes "
            "o, en su defecto, por dicho Centro. El tribunal decidirá en derecho y el proceso se tramitará como "
            "arbitraje legal.",
        ),
        (
            "VIGÉSIMA NOVENA. MODIFICACIONES AL CONTRATO:",
            "Cualquier modificación a los términos de este Contrato, sus anexos y sus otrosíes, sólo será "
            "efectiva si se hace por escrito y es firmada por los Representantes Legales de Las Partes mediante "
            "otrosí. EL TRANSPORTADOR se obliga a respaldar cualquier modificación con un anexo a las pólizas "
            "exigidas que resulten afectadas, que ampare y cubra los riesgos del contrato y las nuevas "
            "condiciones.",
        ),
        (
            "TRIGÉSIMA. ANEXOS:",
            f"Las Partes acuerdan que harán parte integral del presente Contrato los siguientes documentos: "
            f"{anexos}.",
        ),
        (
            "TRIGÉSIMA PRIMERA. DISPOSICIONES VARIAS:",
            "<b>31.1. H.S.E. y responsabilidad social:</b> EL TRANSPORTADOR se obliga a cumplir con todas las "
            "obligaciones de seguridad industrial, salud ocupacional y medio ambiente establecidas por la "
            "normatividad vigente y por EL CONTRATANTE.<br/><br/>"
            "<b>31.2. No Renuncia:</b> La omisión por cualquiera de las partes de requerir el cumplimiento de "
            "alguna disposición no podrá interpretarse como una renuncia a exigir su cumplimiento "
            "posterior.<br/><br/>"
            "<b>31.3. Nulidad parcial:</b> Si se llegare a declarar la nulidad o ineficacia de cualquiera de las "
            "cláusulas, las demás conservarán su validez y eficacia.<br/><br/>"
            "<b>31.4. Mérito Ejecutivo:</b> El presente contrato prestará mérito ejecutivo para hacer exigible a "
            "EL TRANSPORTADOR el cumplimiento o pago de cualquier obligación, sanción, pena o suma de dinero que "
            "se cause en virtud de él.<br/><br/>"
            "<b>31.5. Exclusividad:</b> EL CONTRATANTE conserva el derecho de contratar a otros contratistas "
            "para ejecutar el mismo tipo de actividad. EL TRANSPORTADOR se compromete, durante la vigencia del "
            "contrato, a no realizar acuerdos con el cliente u otras firmas para asuntos relacionados con el "
            "objeto de este documento.<br/><br/>"
            "<b>31.6. Ausencia de Vinculación Laboral:</b> EL TRANSPORTADOR es una empresa de explotación "
            "económica con libertad y autonomía técnica y directiva; por lo tanto, no existirá ninguna relación "
            "laboral entre el personal que vincule y EL CONTRATANTE.<br/><br/>"
            "<b>31.7. Exoneración de Responsabilidad:</b> EL TRANSPORTADOR exonera a EL CONTRATANTE de toda "
            "responsabilidad que se pueda derivar del apoyo que éste le brinde en actividades relacionadas "
            "indirectamente con el objeto principal.<br/><br/>"
            "<b>31.8. Acuerdo Completo:</b> Este Contrato constituye el único acuerdo completo entre Las Partes "
            "relacionado con la actividad objeto del mismo y reemplaza toda negociación, declaración o contrato "
            "previo, verbal o escrito.",
        ),
    ]

    for titulo, texto in clausulas:
        draw_clause(c, cursor, titulo, texto, styles, doc_ref)

    # --- TABLA DE NOTIFICACIONES (Cláusula Décima Séptima) ---
    section_title_bar(c, cursor, "DIRECCIONES PARA NOTIFICACIONES")
    draw_table_flowing(c, cursor, _tabla_notificaciones(datos), doc_ref)

    # --- CONSTANCIA Y FIRMAS ---
    cursor.y -= 8
    signing_city = _valor(datos, "signing_city", "Medellín")
    num_copies = _valor(datos, "num_copies", "dos (2) ejemplares")
    fecha_firma = _fecha_firma_larga(datos)
    texto_constancia = (
        f"En constancia de aceptación, el presente Contrato se suscribe por LAS PARTES en la ciudad de "
        f"{signing_city}, el día {fecha_firma}, en {num_copies}."
    )
    draw_paragraph(c, cursor, texto_constancia, styles["clause_body"], doc_ref)

    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 2.15 * inch,
                "role": "EL CONTRATANTE",
                "lines": [
                    _valor(datos, "employer_name", ""),
                    f"Rep. Legal: {_valor(datos, 'legal_representative', '')}",
                    f"C.C. No.: {_valor(datos, 'legal_representative_id', '')}",
                ],
            },
            {
                "x_center": page_width - 2.15 * inch,
                "role": "EL TRANSPORTADOR",
                "lines": (
                    [
                        _valor(datos, "contractor_name", ""),
                        f"C.C. No.: {_valor(datos, 'contractor_id', '')}",
                    ]
                    if es_natural else
                    [
                        _valor(datos, "contractor_name", ""),
                        f"Rep. Legal: {_valor(datos, 'legal_representative_contractor', '')}",
                        f"C.C. No.: {_valor(datos, 'legal_representative_contractor_id', '')}",
                    ]
                ),
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"PDF de Transporte generado exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo = {
        "contract_number": "20", "contract_year": "2019", "contract_date": "2019-08-21",
        "signing_city": "Medellín", "signature_date": "2019-08-21", "num_copies": "dos (2) ejemplares",
        "employer_name": "INGEURBANISMO S.A.S", "employer_nit": "900.474.198-8",
        "employer_domicile": "Rionegro (Antioquia)", "employer_city": "Rionegro (Antioquia)",
        "employer_phone": "4796939", "employer_address": "Km 4, vía Llano Grande – Don Diego",
        "legal_representative": "ELIANA MARIA ARBELAEZ ALZATE",
        "legal_representative_id": "1.038.407.657 de Marinilla",
        "contractor_name": "ARENAS Y TRITURADOS DEL ORIENTE S.A.S.", "contractor_id": "900.014.867-4",
        "contractor_domicile": "Rionegro (Antioquia)", "contractor_contact": "BERNARDO ARBELAEZ GÓMEZ",
        "legal_representative_contractor": "BERNARDO ARBELAEZ GÓMEZ",
        "legal_representative_contractor_id": "3.528.928",
        "contractor_address": "Vía Rionegro Llanogrande kilómetro 3, Vereda Chipre, Finca el Rosario",
        "contractor_city": "Rionegro (Antioquia)", "contractor_phone": "5633036",
        "contract_object": "EL TRANSPORTE DE MERCANCÍA DEL PROYECTO JARDÍN DE CIMARRONAS",
        "project_name": "JARDÍN DE CIMARRONAS", "framework_contract": "IP-011-2019",
        "project_city": "Rionegro (Antioquia)",
        "contract_time": "cuatro (4) meses", "start_date": "2019-08-21", "end_date": "2019-12-21",
        "value": "50500", "billing_unit_iva": "por hora labor, con IVA",
        "payment_frequency": "Mensual mediante transferencia electrónica previa aprobación de informe de horas",
        "payment_term_days": "treinta (30) días", "retention_guarantee": "No se aplicará retegarantía",
        "max_vehicle_age": "siete (7) años",
        "delay_fine_rate": "uno por ciento (1%) diario hasta un máximo del diez por ciento (10%)",
        "siso_maap_fine_rate": "dos por ciento (2%)", "penal_clause_rate": "veinte por ciento (20%)",
        "contract_annexes": "Anexo 1: cotización de servicios",
        "warranties_cum": "Póliza de Cumplimiento por el 20% del valor del contrato.",
        "warranties_ant": "No aplica.", "warranties_amp_sal": "Salarios y prestaciones por el 10%.",
        "warranties_rce": "RCE por 200 SMMLV.", "warranties_cal": "No aplica.",
        "warranties_other": "SOAT y Póliza de Automóviles vigentes.",
        "special_observations": "Disponibilidad diaria de vehículos.",
    }
    generar_pdf_transporte(datos_ejemplo)
