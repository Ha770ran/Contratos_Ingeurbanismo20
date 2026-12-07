# pdf_generators/construccion_pdf.py
"""Generador del Contrato de Construcción en PDF (ReportLab).

Replica el marco legal y las cláusulas de la minuta base
'Documentos/minuta contrato construccion.docx', parametrizando las variables
dinámicas (partes, ubicación, área, valor, anticipo, cuotas, plazo, fechas,
licencia y municipio de firma) y aplicando los estándares de maquetación del
proyecto (portada unificada, montos en letras, espaciado de 1 línea,
anti-huérfanos y flujo continuo entre hojas).
"""

import os
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from pdf_generators.pdf_theme import (
    PageCursor,
    activar_paleta_marca,
    draw_document_header,
    draw_footer,
    draw_paragraph,
    draw_clause,
    draw_signatures,
    draw_table_flowing,
    fecha_larga_es,
    get_styles,
    new_page,
    variable_table,
)
from pdf_generators.numero_letras import formatear_moneda


ORDINALES_MES = [
    "primer", "segundo", "tercer", "cuarto", "quinto", "sexto", "séptimo",
    "octavo", "noveno", "décimo", "undécimo", "duodécimo",
]


def _fecha_es(iso):
    """Convierte una fecha ISO ('YYYY-MM-DD') a formato largo en español; si no, la devuelve tal cual."""
    if not iso:
        return ""
    try:
        return fecha_larga_es(datetime.strptime(str(iso).strip(), "%Y-%m-%d"))
    except (ValueError, TypeError):
        return str(iso)


def _num(valor):
    """Extrae el entero de un monto (admite '300.000.000', '$300000000', 300000000); None si no es numérico."""
    if valor is None:
        return None
    s = str(valor).replace(".", "").replace(",", "").replace("$", "").replace(" ", "")
    return int(s) if s.isdigit() else None


def generar_pdf_construccion(datos):
    """
    Genera el PDF del Contrato de Construcción.

    Args:
        datos (dict): Variables del contrato recolectadas desde el formulario web.
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    nombre_archivo = f"Contrato_Construccion_{datos.get('contract_number', 'SNC')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    # El Contrato de Construcción lleva SIEMPRE la marca INGEURBANISMO (constructora emisora):
    # paleta grafito + logo arriba a la derecha, independiente del contratante.
    logo_marca = activar_paleta_marca("ingeurbanismo")
    styles = get_styles()
    doc_ref = f"Contrato de Construcción No. {datos.get('contract_number', 'S/N')}"

    # --- Montos formateados a moneda + letras ---
    value_fmt = formatear_moneda(datos.get("value", ""))
    value_per_m2_fmt = formatear_moneda(datos.get("value_per_m2", ""))
    advance_value_fmt = formatear_moneda(datos.get("advance_value", ""))
    monthly_payment_fmt = formatear_moneda(datos.get("monthly_payment", ""))

    # Opción de anticipo: 'pago_anticipado' (por defecto / contratos antiguos), 'anticipo'
    # o 'sin_anticipo'. En 'sin_anticipo' no se menciona anticipo en ninguna parte.
    _advance_option = str(datos.get("advance_option", "") or "").strip().lower().replace(" ", "_")
    if _advance_option not in ("anticipo", "pago_anticipado", "sin_anticipo"):
        _advance_option = "pago_anticipado"
    _sin_anticipo = _advance_option == "sin_anticipo"

    # --- Variables de obra / partes ---
    contract_object = datos.get("contract_object", "[Objeto no especificado]")
    parcelacion = datos.get("parcelacion", "[Parcelación no especificada]")
    lote = datos.get("lote", "[Lote no especificado]")
    project_city = datos.get("project_city", "[Municipio no especificado]")
    area_m2 = datos.get("area_m2", "[Área no especificada]")
    contract_time = datos.get("contract_time", "[Plazo no especificado]")
    start_date = datos.get("start_date", "")
    end_date = datos.get("end_date", "")

    license_resolution = datos.get("license_resolution", "").strip() or "__________"
    license_date_es = _fecha_es(datos.get("license_date", "")) or "__________"
    license_authority = (
        datos.get("license_authority", "").strip()
        or f"la curaduría competente del municipio de {project_city}"
    )

    employer_name = datos.get("employer_name", "")
    employer_nit = datos.get("employer_nit", "")
    legal_representative = datos.get("legal_representative", "")
    legal_representative_id = datos.get("legal_representative_id", "")
    contractor_name = datos.get("contractor_name", "")
    contractor_id = datos.get("contractor_id", "")
    legal_representative_contractor = datos.get("legal_representative_contractor", "")
    legal_representative_contractor_id = datos.get("legal_representative_contractor_id", "")
    signing_city = datos.get("signing_city", "Rionegro")

    # Tipo de persona del CONTRATANTE: 'natural' ajusta la redacción (sin representante legal).
    es_natural_contratante = str(datos.get("employer_person_type", "")).strip().lower() == "natural"

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---
    draw_document_header(c, cursor, "Contrato de Construcción", doc_ref, logo_path=logo_marca)

    data_for_table = [
        ("Número de Contrato:", datos.get("contract_number", "")),
        ("Fecha del Contrato:", datos.get("contract_date", "")),
        ("Contratante:", employer_name),
        ("NIT del Contratante:", employer_nit),
        ("Representante Legal del Contratante:", legal_representative),
        ("C.C. Representante Legal Contratante:", legal_representative_id),
        ("Dirección del Contratante:", datos.get("employer_address", "")),
        ("Contratista:", contractor_name),
        ("NIT del Contratista:", contractor_id),
        ("Representante Legal del Contratista:", legal_representative_contractor),
        ("C.C. Representante Legal Contratista:", legal_representative_contractor_id),
        ("Dirección del Contratista:", datos.get("contractor_address", "")),
        ("Teléfono del Contratista:", datos.get("contractor_phone", "")),
        ("Correo Electrónico del Contratista:", datos.get("contractor_email", "")),
        ("Objeto:", contract_object),
        ("Parcelación:", parcelacion),
        ("Lote:", lote),
        ("Municipio de Ejecución:", project_city),
        ("Área a Construir (m²):", area_m2),
        ("Valor por m²:", value_per_m2_fmt),
        ("Valor Total Aproximado:", value_fmt),
        ("Valor del Anticipo:", advance_value_fmt),
        ("Valor de Cuota Mensual:", monthly_payment_fmt),
        ("Plazo de Entrega:", contract_time),
        ("Fecha de Inicio del Contrato:", start_date),
        ("Fecha de Finalización del Contrato:", end_date),
        ("Resolución de Licencia:", datos.get("license_resolution", "")),
        ("Municipio de Firma:", signing_city),
        ("Observaciones Especiales:", datos.get("special_observations", "")),
    ]
    if es_natural_contratante:
        # Contratante persona natural: sin representante legal; el NIT pasa a ser su cédula.
        _sin_rep = {"Representante Legal del Contratante:", "C.C. Representante Legal Contratante:"}
        data_for_table = [
            ("C.C. del Contratante:" if lbl == "NIT del Contratante:" else lbl, val)
            for (lbl, val) in data_for_table if lbl not in _sin_rep
        ]

    # Con 'sin_anticipo' se elimina la fila "Valor del Anticipo:" del cuadro de variables.
    if _sin_anticipo:
        data_for_table = [(l, v) for (l, v) in data_for_table if l != "Valor del Anticipo:"]

    # --- Pólizas y Garantías (opcionales) ---
    # Solo se reflejan las pólizas diligenciadas: filas para el cuadro de variables y un
    # resumen para la cláusula DÉCIMA. Si no hay ninguna (contratos antiguos), no se agrega
    # nada, de modo que el documento queda idéntico al anterior.
    def _esc_xml(s):
        return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    _polizas_def = [
        ("Póliza de Cumplimiento:", "Cumplimiento", datos.get("warranties_cum", "")),
        ("Póliza de Anticipo:", "Anticipo", datos.get("warranties_ant", "")),
        ("Póliza de Amparo de Salarios y Prestaciones Sociales:",
         "Amparo de Salarios y Prestaciones Sociales", datos.get("warranties_amp_sal", "")),
        ("Póliza de Responsabilidad Civil Extracontractual:",
         "Responsabilidad Civil Extracontractual", datos.get("warranties_rce", "")),
        ("Póliza de Calidad:", "Calidad", datos.get("warranties_cal", "")),
        ("Otras Pólizas:", "Otras", datos.get("warranties_other", "")),
    ]
    def _poliza_visible(etq, v):
        # Con 'sin_anticipo' se oculta la Póliza de Anticipo aunque tuviera valor.
        if _sin_anticipo and etq == "Póliza de Anticipo:":
            return False
        return bool(str(v).strip())

    _polizas_rows = [(etq, str(v).strip()) for (etq, _n, v) in _polizas_def if _poliza_visible(etq, v)]
    _polizas_items = [(n, str(v).strip()) for (etq, n, v) in _polizas_def if _poliza_visible(etq, v)]
    if _polizas_items:
        _resumen_pol = "; ".join(f"{n}: {_esc_xml(v)}" for (n, v) in _polizas_items)
        polizas_dec_extra = (
            f"<b>PARÁGRAFO CUARTO:</b> Las pólizas y garantías específicas requeridas en el presente "
            f"contrato, según lo diligenciado por las partes, son las siguientes — {_resumen_pol}.<br/><br/>"
        )
    else:
        polizas_dec_extra = ""
    if _polizas_rows:
        _idx_obs = next(
            (i for i, (l, _) in enumerate(data_for_table) if l == "Observaciones Especiales:"),
            len(data_for_table),
        )
        data_for_table[_idx_obs:_idx_obs] = _polizas_rows

    tabla = variable_table(data_for_table, col_widths=[2.6 * inch, 4.4 * inch])
    draw_table_flowing(c, cursor, tabla, doc_ref)

    if es_natural_contratante:
        contratante_intro = (
            f"Entre los suscritos a saber, {employer_name}, mayor de edad, identificado(a) con cédula de "
            f"ciudadanía No. {employer_nit}, actuando en nombre propio, quien en este caso actuará como EL "
            f"CONTRATANTE, "
        )
    else:
        contratante_intro = (
            f"Entre los suscritos a saber, {legal_representative}, mayor de edad, identificado(a) con cédula de "
            f"ciudadanía No. {legal_representative_id}, actuando en representación legal de la sociedad comercial "
            f"{employer_name}, identificada con NIT {employer_nit}, quien en este caso actuará como EL "
            f"CONTRATANTE, "
        )
    intro_text = (
        contratante_intro
        + f"y {legal_representative_contractor}, mayor de edad, identificado(a) con cédula de "
        f"ciudadanía No. {legal_representative_contractor_id}, actuando en representación legal de la sociedad "
        f"comercial {contractor_name}, tal como consta en el Certificado de Existencia y Representación de la "
        f"Cámara de Comercio, identificada con NIT {contractor_id}, quien se denominará EL CONTRATISTA, se ha "
        f"celebrado el presente contrato, estipulado bajo las siguientes cláusulas:"
    )
    draw_paragraph(c, cursor, intro_text, styles["intro"], doc_ref)

    # --- CLÁUSULAS (flujo continuo, sin salto de página forzado) ---
    cursor.y -= 4

    # Porcentaje de anticipo para la Cláusula Novena.
    # Prioridad: el porcentaje diligenciado por el usuario ('advance_percentage', sin %).
    # Fallback (contratos antiguos sin ese campo): se deduce del anticipo y el valor total.
    _pct_raw = str(datos.get("advance_percentage", "") or "").strip().replace("%", "").replace(",", ".")
    pct_txt = ""
    if _pct_raw:
        try:
            _pctf = float(_pct_raw)
            _pct_str = str(int(_pctf)) if _pctf == int(_pctf) else ("%s" % _pctf).rstrip("0").rstrip(".")
            pct_txt = f", equivalente al {_pct_str}% del valor del contrato"
        except ValueError:
            pct_txt = ""
    else:
        adv_n, val_n = _num(datos.get("advance_value")), _num(datos.get("value"))
        if adv_n and val_n:
            pct = round(adv_n / val_n * 100, 1)
            pct_txt = f", equivalente al {pct}% del valor del contrato"

    # Cuotas mensuales dinámicas.
    try:
        num_cuotas = int(float(datos.get("num_installments", 8)))
    except (ValueError, TypeError):
        num_cuotas = 8
    num_cuotas = max(1, num_cuotas)
    lineas_cuotas = []
    for i in range(num_cuotas):
        ordinal = ORDINALES_MES[i] if i < len(ORDINALES_MES) else f"{i + 1}.º"
        lineas_cuotas.append(
            f"• Al finalizar el {ordinal} mes de construcción, LOS CONTRATANTES pagarán a EL CONTRATISTA la "
            f"suma de {monthly_payment_fmt}."
        )
    bloque_cuotas = "<br/>".join(lineas_cuotas)

    # PARÁGRAFO SEGUNDO (Cláusula Tercera): si el usuario diligenció "Características y precios
    # de los acabados", se usa ese contenido (respetando saltos de línea, escapando caracteres
    # especiales y con tope de 20 renglones). Si viene vacío (contratos antiguos o sin
    # diligenciar), se conserva INTACTA la lista fija de la minuta (fallback).
    _acabados = str(datos.get("acabados_caracteristicas_precios", "") or "").strip()
    if _acabados:
        def _esc_rl(s):
            return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        _lineas_ac = _acabados.replace("\r\n", "\n").replace("\r", "\n").split("\n")[:20]
        _cuerpo_ac = "<br/>".join(_esc_rl(ln) for ln in _lineas_ac)
        parrafo_segundo = f"<b>PARÁGRAFO SEGUNDO:</b> {_cuerpo_ac}<br/><br/>"
    else:
        parrafo_segundo = (
            f"<b>PARÁGRAFO SEGUNDO:</b> Los acabados de obra blanca incluyen lo siguiente:<br/>"
            f"• Bloque arquitectónico, revoque y pintura en fachada, como se describe en los planos "
            f"arquitectónicos.<br/>"
            f"• Enchape de pisos internos en cerámica, porcelanato o PVC (valor material máximo $90.000/m²).<br/>"
            f"• Enchape de área de paredes en zona de ducha de baños (valor material máximo $90.000/m²).<br/>"
            f"• Aparatos sanitarios ($600.000 c/u).<br/>"
            f"• Lavamanos en cerámica ($500.000 c/u).<br/>"
            f"• Grifería de lavamanos ($500.000 c/u).<br/>"
            f"• Mezclador y regadera ($700.000 el combo).<br/>"
            f"• Cocina integral en madecor RH de 18 mm de espesor, según diseño arquitectónico presentado.<br/>"
            f"• Mesón en granito natural o piedra sinterizada.<br/>"
            f"• Vestieres y muebles de baño en madecor RH de 15 mm de espesor, según planos arquitectónicos "
            f"presentados. No se incluyen muebles de cuarto útil, de biblioteca ni demás mobiliario "
            f"decorativo.<br/>"
            f"• Puertas internas en madecor RH de 36 mm de espesor.<br/>"
            f"• Puerta principal en madera natural (roble o pino).<br/>"
            f"• Ventanería externa en aluminio, vidrio de 6 mm y/o vidrio templado según necesidad.<br/>"
            f"• Zócalos internos en madecor RH.<br/>"
            f"• Cielo falso en drywall, drywall RH o madera, según planos arquitectónicos.<br/>"
            f"• Se incluyen electrodomésticos de cocina, como cubierta a gas de cuatro puestos y horno "
            f"convencional a gas (máximo $2.000.000 la suma de los dos). Los demás electrodomésticos (campana "
            f"extractora, horno microondas, calentador a gas, entre otros) serán por cuenta de EL "
            f"CONTRATANTE.<br/>"
            f"• Al momento de la cotización no existe diseño de redes eléctricas internas, por lo cual se "
            f"cotiza con base en 200 salidas eléctricas; los puntos adicionales tendrán un costo de $120.000 "
            f"c/u.<br/>"
            f"• Cinco puntos internos de red de gas (cubierta a gas, horno, secadora, calentador y "
            f"chimenea).<br/>"
            f"• No se incluyen los equipos para el turco.<br/>"
            f"• No se incluyen espejos.<br/>"
            f"• No se incluyen lámparas decorativas.<br/><br/>"
        )

    # --- Redacción condicional según la opción de anticipo ---
    if _sin_anticipo:
        octava_inicio = "después de la firma del acta de inicio"
        novena_intro = "Las partes acuerdan las siguientes formas de pago establecidas en el presente contrato:"
        novena_primer_item = (
            "• LOS CONTRATANTES pagarán a EL CONTRATISTA el valor pactado en el presente contrato.<br/>"
        )
        garantia_anticipo_txt = ""
        _primer_anticipo_txt = "antes de recibir el primer pago"
    else:
        octava_inicio = "después del pago del anticipo"
        novena_intro = "Las partes acuerdan las siguientes formas de pago:"
        if _advance_option == "anticipo":
            novena_primer_item = (
                f"• LOS CONTRATANTES pagarán a EL CONTRATISTA un anticipo de {advance_value_fmt} para "
                f"iniciar la obra{pct_txt}.<br/>"
            )
        else:  # 'pago_anticipado' (comportamiento por defecto / contratos antiguos)
            novena_primer_item = (
                f"• LOS CONTRATANTES pagarán a EL CONTRATISTA un pago anticipado de {advance_value_fmt} para "
                f"iniciar la obra{pct_txt}.<br/>"
            )
        garantia_anticipo_txt = (
            "<b>GARANTÍA DE PAGO ANTICIPADO:</b> EL CONTRATISTA deberá constituir, a su costa y a favor de LOS "
            "CONTRATANTES, una póliza que cubra el cien por ciento (100%) del valor entregado como pago "
            "anticipado, con el fin de garantizar la debida aplicación de los fondos y asegurar su devolución "
            "en caso de incumplimiento contractual o uso indebido de los recursos. Su vigencia se extenderá "
            "desde la firma del contrato hasta la liquidación final del mismo, o hasta que el saldo del pago "
            "anticipado haya sido totalmente amortizado a satisfacción de LOS CONTRATANTES.<br/><br/>"
        )
        _primer_anticipo_txt = "antes de recibir el primer anticipo"

    clausulas = [
        (
            "PRIMERA. OBJETO:",
            f"EL CONTRATISTA se obliga para con EL CONTRATANTE a desarrollar las siguientes actividades, {contract_object} en el "
            f"lote {lote} de la parcelación {parcelacion}, según las especificaciones contenidas en el "
            f"presente contrato.<br/><br/>",
        ),
        (
            "SEGUNDA. LUGAR DE EJECUCIÓN DE LA OBRA:",
            f"La obra se ejecutará en la parcelación {parcelacion}, lote {lote}, en el municipio de "
            f"{project_city}, con un área a construir de {area_m2} m² aproximadamente, en un nivel, según "
            f"planos suministrados por EL CONTRATANTE.<br/><br/>",
        ),
        (
            "TERCERA. ESPECIFICACIONES DE CONSTRUCCIÓN:",
            f"Construcción a todo costo de fundaciones, estructura en obra negra y acabados en obra blanca, "
            f"redes hidrosanitarias, eléctricas y red de gas, cubierta en estructura de madera y teja shingle "
            f"para vivienda unifamiliar, de acuerdo con el diseño arquitectónico presentado por el propietario "
            f"y el diseño estructural aprobado por {license_authority}, cumpliendo con la norma sismo "
            f"resistente colombiana NSR-10.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> La licencia en virtud de la cual se aprobaron las obras contratadas "
            f"mediante el presente documento corresponde a la resolución número {license_resolution} del "
            f"{license_date_es}, expedida por {license_authority}.<br/><br/>"
            + parrafo_segundo
            + f"<b>PARÁGRAFO TERCERO:</b> Todas las redes internas (red hidrosanitaria, red de gas, red eléctrica "
            f"y ductos de telecomunicaciones) serán instaladas por EL CONTRATISTA hasta la fachada de la "
            f"vivienda. La conexión entre este punto y los medidores correspondientes, así como el pago de "
            f"certificaciones, derechos de conexión y demás obras civiles externas necesarias para su "
            f"instalación, estará a cargo de LOS CONTRATANTES.<br/><br/>"
            f"<b>PARÁGRAFO CUARTO:</b> Todas las obras civiles externas, como cerco perimetral del lote, "
            f"engramado, cubierta y piso duro del parqueadero, pérgola de acceso y demás actividades no "
            f"descritas específicamente en este contrato, no están incluidas en el costo del presente "
            f"contrato.<br/><br/>",
        ),
        (
            "CUARTA. OBLIGACIONES DEL CONTRATISTA:",
            "Sin perjuicio de las demás obligaciones a cargo de EL CONTRATISTA previstas en este contrato o en "
            "documentos anexos, en desarrollo del objeto citado, EL CONTRATISTA asumirá las siguientes "
            "obligaciones y las demás que sean necesarias para dar cumplimiento a las labores contratadas:<br/>"
            "• En su condición de experto en la realización de las actividades materia de este acuerdo, "
            "ejecutar a cabalidad el objeto, con la mayor diligencia, responsabilidad, profesionalismo y con "
            "excelentes estándares de calidad.<br/>"
            "• Garantizar la calidad y estabilidad de la obra a ejecutar y de los servicios prestados.<br/>"
            "• Actuar con total autonomía en la ejecución del presente contrato y garantizar la idoneidad y "
            "calidad de las obras, tanto en los medios y técnicas utilizados como en el personal empleado.<br/>"
            "• Poner toda su experiencia, capacidad y responsabilidad en el cumplimiento de las obligaciones "
            "asumidas, hasta la realización satisfactoria del objeto del presente contrato.<br/>"
            "• Suministrar el personal de mano de obra, recurriendo al grupo humano que conforma su "
            "organización y/o contratando mano de obra específica para cumplir con el objeto del presente "
            "contrato. El cubrimiento de los costos de salarios y prestaciones sociales que genere dicha "
            "nómina estará a cargo de EL CONTRATISTA y estará incluido en el valor del presente contrato. Las "
            "partes dejan expresa constancia de que el personal de manejo administrativo y técnico de la obra, "
            "así como los obreros, subcontratistas y demás trabajadores empleados en ella, no tienen relación "
            "jurídica directa con LOS CONTRATANTES, sino con EL CONTRATISTA, quien está obligado a atender el "
            "pago de salarios, prestaciones y demás obligaciones que le impone la legislación laboral, así "
            "como las de carácter civil con los subcontratistas.<br/>"
            "• Afiliar a sus trabajadores y demás personas que emplee para la ejecución de este contrato al "
            "sistema de seguridad social (salud, pensión y riesgos laborales) y realizar su pago oportuno.<br/>"
            "• Pagar cumplidamente al personal a su cargo los salarios, prestaciones, seguros, bonificaciones, "
            "indemnizaciones y demás cargos que ordena la ley.<br/>"
            "• Presentar, dentro de la oportunidad estipulada, la cuenta de cobro o la factura correspondiente, "
            "según el caso, para el pago de sus honorarios.<br/>"
            "• Retirar, al concluir la obra, y hacer entrega a quien corresponda de todos los residuos, "
            "herramientas y elementos que resultaren, dejando la construcción en condiciones óptimas de orden "
            "y aseo.<br/>"
            "• Realizar la construcción de la obra con pleno acatamiento de la norma sismo resistente "
            "NSR-10.<br/>"
            "• Las demás obligaciones previstas en la ley.<br/><br/>",
        ),
        (
            "QUINTA. OBLIGACIONES DE LOS CONTRATANTES:",
            "Sin perjuicio de otras obligaciones establecidas en este contrato, LOS CONTRATANTES se obligan "
            "a lo siguiente:<br/>"
            "• Proveer a EL CONTRATISTA las condiciones mínimas para que ejecute el contrato, así como el "
            "suministro de agua y energía eléctrica necesarios para la ejecución de la obra.<br/>"
            "• Pagar a EL CONTRATISTA el valor del contrato según lo pactado y en los términos "
            "estipulados.<br/>"
            "• Realizar, directamente o a través de un tercero, la supervisión de la ejecución de la obra, "
            "verificando el cumplimiento de los diseños, la calidad de los materiales utilizados y las obras "
            "entregadas.<br/>"
            "• Suministrar la información que requiera EL CONTRATISTA para la adecuada y oportuna prestación "
            "de sus servicios o la ejecución de la obra.<br/>"
            "• Tener a disposición de EL CONTRATISTA los planos generales de obra para la adecuada y oportuna "
            "ejecución de la obra contratada.<br/>"
            "• Suscribir el acta de recibo a satisfacción al finalizar la obra contratada.<br/>"
            "• Como titular de la licencia, dar cumplimiento a las obligaciones de índole urbanístico "
            "generadas como consecuencia de la licencia de construcción que autoriza las obras contratadas.<br/>"
            "• Cumplir las demás obligaciones previstas en la ley y en el presente contrato.<br/><br/>",
        ),
        (
            "SEXTA. GARANTÍAS:",
            "Para los acabados, redes de servicios en general, demás elementos no estructurales y partes de "
            "los inmuebles entregados por el constructor, el plazo de garantía será de un (1) año a partir de "
            "la entrega del inmueble.<br/><br/>"
            "Para la estabilidad de la estructura, el plazo de garantía será de diez (10) años contados a "
            "partir de la entrega del inmueble.<br/><br/>"
            "Las garantías aquí indicadas no cubren deterioros por el uso normal del inmueble y se perderán "
            "cuando los propietarios, arrendatarios y/o usuarios, entre otros, hagan mal uso o uso indebido "
            "del inmueble, o realicen modificaciones o reparaciones sin reportar debidamente el daño "
            "existente.<br/><br/>",
        ),
        (
            "SÉPTIMA. VALOR:",
            f"El valor del presente contrato se estipula en {value_per_m2_fmt} por metro cuadrado de "
            f"construcción, para un costo aproximado de {value_fmt}, más el IVA del diecinueve por ciento "
            f"(19%) sobre la utilidad del cinco por ciento (5%).<br/><br/>"
            f"No obstante, el valor total de construcción se liquidará de acuerdo con los metros cuadrados "
            f"efectivamente construidos, por lo cual el valor total podrá tener variaciones durante la "
            f"construcción.<br/><br/>",
        ),
        (
            "OCTAVA. PLAZO DE ENTREGA:",
            f"El plazo de entrega será de {contract_time}, contados a partir del inicio de la obra, y se "
            f"ejecutará entre la fecha de inicio pactada ({start_date}) y la fecha de finalización pactada "
            f"({end_date}). La obra iniciará cinco (5) días hábiles {octava_inicio}. La fecha se "
            f"podrá prorrogar o anticipar de común acuerdo entre las partes, dejando constancia por "
            f"escrito.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Los pagos por impuestos de construcción, el paz y salvo del impuesto "
            f"predial y el certificado de tradición y libertad serán por cuenta de LOS CONTRATANTES y están "
            f"expresamente excluidos de este contrato.<br/><br/>",
        ),
        (
            "NOVENA. FORMA DE PAGO:",
            f"{novena_intro}<br/>"
            f"{novena_primer_item}"
            f"{bloque_cuotas}<br/>"
            f"• Al finalizar la construcción, las partes liquidarán la obra de acuerdo con los metros "
            f"cuadrados ejecutados y se ajustará el valor total con un último pago, según sea "
            f"necesario.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> En todo caso, el pago de las facturas deberá efectuarse dentro de los "
            f"ocho (8) días calendario siguientes a su presentación, para garantizar la continua ejecución de "
            f"las obras por parte de EL CONTRATISTA. Si transcurridos quince (15) días calendario no se "
            f"efectúa dicho pago, se procederá a suspender la obra, al cobro de intereses de mora, al retiro "
            f"del personal y a la terminación unilateral del contrato por parte de EL CONTRATISTA, sin "
            f"perjuicio del cobro de la cláusula por incumplimiento.<br/><br/>"
            f"<b>PARÁGRAFO SEGUNDO:</b> Las sumas que, a cualquier título en razón del presente contrato, "
            f"resultaren a cargo de LOS CONTRATANTES y que no hubiesen sido pagadas oportunamente serán "
            f"pagadas con intereses a una tasa igual a la máxima certificada por la Superintendencia "
            f"Financiera, liquidados desde la fecha de su causación hasta la fecha en que se realice el "
            f"pago.<br/><br/>",
        ),
        (
            "DÉCIMA. PÓLIZAS:",
            "EL CONTRATISTA se compromete a constituir a favor de LOS CONTRATANTES las siguientes garantías, "
            "expedidas por una compañía de seguros legalmente establecida en Colombia, cuyas primas serán "
            "pagadas por EL CONTRATISTA:<br/><br/>"
            "<b>DE CUMPLIMIENTO:</b> Una póliza para garantizar el fiel cumplimiento de todas las obligaciones "
            "contraídas en virtud de este contrato, otorgada y previamente aceptada por LOS CONTRATANTES, que "
            "deberá presentarse dentro de los cinco (5) días calendario siguientes a la firma del contrato. La "
            "cuantía será del diez por ciento (10%) del valor del contrato. Esta garantía podrá hacerse "
            "efectiva por LOS CONTRATANTES en caso de incumplimiento de EL CONTRATISTA y deberá estar vigente "
            "por el plazo del contrato y tres (3) meses más. El afianzado será EL CONTRATISTA, y el asegurado "
            "y beneficiario serán LOS CONTRATANTES.<br/><br/>"
            + garantia_anticipo_txt
            + "<b>RESPONSABILIDAD CIVIL EXTRACONTRACTUAL:</b> Una póliza para amparar patrimonialmente a los "
            "asegurados frente a la responsabilidad derivada de lesiones o muerte causadas a terceros y/o "
            "daños o destrucción a la propiedad de terceros, con ocasión de la ejecución, inejecución o "
            "indebida ejecución del contrato. El valor asegurado será equivalente al veinticinco por ciento "
            "(25%) del valor del contrato, y la cobertura estará vigente por todo el plazo del contrato y "
            "cuatro (4) meses más. Los asegurados serán LOS CONTRATANTES, EL CONTRATISTA y los beneficiarios "
            "o terceros afectados.<br/><br/>"
            "<b>SALARIOS, PRESTACIONES SOCIALES E INDEMNIZACIONES LABORALES:</b> Una póliza del cinco por "
            "ciento (5%) del valor de este contrato, con vigencia igual al plazo del contrato y tres (3) años "
            "más, para garantizar el pago de salarios, prestaciones sociales e indemnizaciones laborales de "
            "los trabajadores de la obra. Deberá constituirse dentro de los cinco (5) días siguientes a la "
            "firma del contrato.<br/><br/>"
            "<b>ESTABILIDAD DE OBRA Y CALIDAD DE SUMINISTRO:</b> Una póliza para garantizar la estabilidad de "
            "las obras ejecutadas a favor de LOS CONTRATANTES, cuya cuantía será del veinte por ciento (20%) "
            "del valor del contrato, que deberá constituirse antes del pago de la última cuenta y con una "
            "duración de dos (2) años a partir de la fecha del acta de liquidación y entrega final. Tendrá por "
            "objeto garantizar la estabilidad o reparación de las obras cuyo defecto o mala calidad se "
            "descubra después de la aceptación final de todo trabajo contratado, así como del equipo y "
            "materiales suministrados por EL CONTRATISTA.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> La constitución de estas garantías por parte de EL CONTRATISTA no "
            "significa renuncia por parte de LOS CONTRATANTES a lo dispuesto en el numeral 3.º del artículo "
            "2060 del Código Civil.<br/><br/>"
            "<b>PARÁGRAFO SEGUNDO:</b> En caso de ampliación de los términos del contrato, EL CONTRATISTA "
            "deberá ampliar las pólizas establecidas en la presente cláusula, en los mismos términos y "
            "condiciones.<br/><br/>"
            "<b>PARÁGRAFO TERCERO:</b> EL CONTRATISTA deberá entregar copia de las pólizas y el comprobante de "
            f"las primas pagadas a la aseguradora {_primer_anticipo_txt}.<br/><br/>"
            + polizas_dec_extra,
        ),
        (
            "DÉCIMA PRIMERA. CAUSALES DE TERMINACIÓN:",
            "Este contrato terminará en cualquiera de los siguientes casos:<br/>"
            "• De común acuerdo entre las partes, manifestado por escrito.<br/>"
            "• Con la realización total de la obra contratada, recibida a entera satisfacción por parte de LOS "
            "CONTRATANTES y con el pago del precio respectivo, todo lo cual se hará constar en acta suscrita "
            "por ambas partes.<br/>"
            "• Por incumplimiento de cualquiera de las partes de las obligaciones contraídas en este contrato, "
            "o de las definidas en la ley o en cualquier reglamentación sobre el particular.<br/>"
            "• Por la imposibilidad de la ejecución de la obra.<br/><br/>",
        ),
        (
            "DÉCIMA SEGUNDA. CLÁUSULA POR INCUMPLIMIENTO:",
            "Las partes han decidido fijar una cláusula penal, en caso de incumplimiento o cumplimiento tardío "
            "de las obligaciones contraídas mediante el presente contrato, del veinte por ciento (20%) del "
            "valor total del contrato, suma que deberá pagar la parte que incumpla a favor de la parte "
            "cumplida o allanada a cumplir, desde el día siguiente a su incumplimiento o cumplimiento tardío, "
            "y podrá ser exigida sin necesidad de requerimiento alguno. Esta cláusula no será aplicable si se "
            "demuestra que el incumplimiento obedece a caso fortuito o fuerza mayor.<br/><br/>",
        ),
        (
            "DÉCIMA TERCERA. CESIÓN:",
            "Ninguna de las partes podrá ceder o traspasar este contrato, salvo que medie autorización "
            "previa, expresa y escrita de la otra parte.<br/><br/>",
        ),
        (
            "DÉCIMA CUARTA. INDEMNIDAD:",
            "EL CONTRATISTA se obliga a mantener a LOS CONTRATANTES indemnes y libres de todo reclamo "
            "extrajudicial, demanda o litigio, acción judicial y fallo de cualquier especie que se entable o "
            "pueda entablarse contra LOS CONTRATANTES por acciones u omisiones en que incurra EL CONTRATISTA, "
            "sus agentes o empleados durante la ejecución de este contrato o con ocasión del mismo.<br/><br/>",
        ),
        (
            "DÉCIMA QUINTA. MÉRITO EJECUTIVO:",
            "El presente contrato presta mérito ejecutivo para exigir el pago de la multa estipulada como "
            "cláusula penal y de cualquiera de las obligaciones derivadas de este contrato, sin necesidad de "
            "requerimientos previos ni de la exhibición del título.<br/><br/>",
        ),
    ]

    for titulo, texto in clausulas:
        draw_clause(c, cursor, titulo, texto, styles, doc_ref)

    fecha_firma_es = _fecha_es(datos.get("contract_date", ""))
    complemento_fecha = f", el {fecha_firma_es}" if fecha_firma_es else ""
    texto_final_constancia = (
        f"Para constancia se firma por las partes en el municipio de {signing_city}, en dos (2) ejemplares "
        f"del mismo tenor{complemento_fecha}."
    )
    draw_paragraph(c, cursor, texto_final_constancia, styles["clause_body"], doc_ref)

    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 2.15 * inch,
                "role": "EL CONTRATANTE",
                "lines": (
                    [
                        employer_name,
                        f"C.C. No.: {employer_nit}",
                    ]
                    if es_natural_contratante else
                    [
                        employer_name,
                        f"Rep. Legal: {legal_representative}",
                        f"C.C. No.: {legal_representative_id}",
                    ]
                ),
            },
            {
                "x_center": page_width - 2.15 * inch,
                "role": "EL CONTRATISTA",
                "lines": [
                    contractor_name,
                    f"Rep. Legal: {legal_representative_contractor}",
                    f"C.C. No.: {legal_representative_contractor_id}",
                ],
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"PDF de Contrato de Construcción generado exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo = {
        "contract_number": "CC-2026-001",
        "contract_date": "2026-03-24",
        "employer_name": "TRES ESPIGAS SAS",
        "employer_nit": "901.681.106-1",
        "legal_representative": "ÁLVARO VILLEGAS CALLE",
        "legal_representative_id": "70.563.708",
        "employer_address": "Envigado, Antioquia",
        "contractor_name": "INGEURBANISMO S.A.S",
        "contractor_id": "900.474.198-8",
        "legal_representative_contractor": "ELIANA MARÍA ARBELAEZ ALZATE",
        "legal_representative_contractor_id": "1.038.407.657",
        "contractor_address": "Carrera 51 # 49-21 Oficina 301, Rionegro",
        "contractor_phone": "3104567890",
        "contractor_email": "juridico@ingeurbanismo.com",
        "contract_object": "una casa unifamiliar",
        "parcelacion": "Promenade",
        "lote": "38",
        "project_city": "Envigado",
        "area_m2": "315.61",
        "license_resolution": "S2-0123",
        "license_date": "2026-01-15",
        "license_authority": "la Curaduría Segunda del municipio de Envigado",
        "value_per_m2": "3700000",
        "value": "1167757000",
        "advance_value": "300000000",
        "monthly_payment": "108469625",
        "num_installments": "8",
        "contract_time": "Ocho (8) meses",
        "start_date": "01/04/2026",
        "end_date": "01/12/2026",
        "signing_city": "Rionegro",
        "offer": "Cotización CONS-001-2026",
        "special_observations": "El valor final se ajustará según los metros cuadrados efectivamente construidos.",
    }
    generar_pdf_construccion(datos_ejemplo)
