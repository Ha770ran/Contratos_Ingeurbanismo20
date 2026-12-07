# pdf_generators/suministro_pdf.py
"""Generador del Contrato de Suministro e Instalación en PDF (ReportLab)."""

import os

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from pdf_generators.pdf_theme import (
    PageCursor,
    activar_paleta_por_contratante,
    draw_document_header,
    draw_footer,
    draw_paragraph,
    draw_clause,
    draw_signatures,
    draw_table_flowing,
    get_styles,
    new_page,
    variable_table,
)
from pdf_generators.numero_letras import formatear_moneda


def generar_pdf_suministro(datos):
    """
    Genera el PDF del Contrato de Suministro e Instalación.

    Args:
        datos (dict): Variables del contrato recolectadas desde el formulario web.
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    nombre_archivo = f"Contrato_Suministro_{datos.get('contract_number', 'SNS')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    # Paleta y logo según el contratante (grafito INGEURBANISMO / carmín ROMBO / azul por defecto).
    logo_marca = activar_paleta_por_contratante(datos.get("employer_name", ""))
    styles = get_styles()
    doc_ref = f"Contrato de Suministro e Instalación No. {datos.get('contract_number', 'S/N')}"

    # Montos formateados a moneda + letras (p. ej. "$ 15.000.000 (QUINCE MILLONES DE PESOS M/CTE)")
    value_fmt = formatear_moneda(datos.get("value", ""))
    advance_value_fmt = formatear_moneda(datos.get("advance_value", ""))

    # Tipo de persona del contratista: 'natural' ajusta la redacción (sin representante legal).
    es_natural = str(datos.get("contractor_person_type", "")).strip().lower() == "natural"

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---
    draw_document_header(c, cursor, "Contrato de Suministro e Instalación", doc_ref, logo_path=logo_marca)

    data_for_table = [
        ("Número de Contrato:", datos.get("contract_number", "")),
        ("Fecha del Contrato:", datos.get("contract_date", "")),
        ("Nombre del Contratante:", datos.get("employer_name", "")),
        ("NIT del Contratante:", datos.get("employer_nit", "")),
        ("Representante Legal del Contratante:", datos.get("legal_representative", "")),
        ("C.C. Representante Legal Contratante:", datos.get("legal_representative_id", "")),
        ("Dirección del Contratante:", datos.get("employer_address", "")),
        ("Nombre del Contratista:", datos.get("contractor_name", "")),
        ("NIT del Contratista:", datos.get("contractor_id", "")),
        ("Representante Legal del Contratista:", datos.get("legal_representative_contractor", "")),
        ("C.C. Representante Legal Contratista:", datos.get("legal_representative_contractor_id", "")),
        ("Dirección del Contratista:", datos.get("contractor_address", "")),
        ("Teléfono del Contratista:", datos.get("contractor_phone", "")),
        ("Correo Electrónico del Contratista:", datos.get("contractor_email", "")),
        ("Objeto del Contrato:", datos.get("contract_object", "")),
        ("Proyecto / Lugar de Entrega:", datos.get("project_name", "")),
        ("Ciudad del Proyecto / Entrega:", datos.get("project_city", "")),
        ("Valor del Contrato:", value_fmt),
        ("Forma de Pago:", datos.get("payment_frequency", "")),
        ("Plazo de Entrega / Ejecución:", datos.get("contract_time", "")),
        ("Fecha de Inicio del Contrato:", datos.get("start_date", "")),
        ("Fecha de Finalización del Contrato:", datos.get("end_date", "")),
        ("Póliza de Cumplimiento:", datos.get("warranties_cum", "")),
        ("Póliza de Anticipo:", datos.get("warranties_ant", "")),
        ("Póliza de Calidad del Bien/Servicio:", datos.get("warranties_cal", "")),
        ("Póliza RCE (si aplica):", datos.get("warranties_rce", "")),
        ("Póliza de Salarios (si aplica instalación):", datos.get("warranties_amp_sal", "")),
        ("Otras Pólizas:", datos.get("warranties_other", "")),
        ("Valor del Anticipo (si aplica):", advance_value_fmt),
        ("Oferta / Cotización No.:", datos.get("offer", "")),
        ("Observaciones Especiales:", datos.get("special_observations", "")),
    ]
    if es_natural:
        # Persona natural: sin representante legal; el NIT pasa a ser la cédula del contratista.
        _sin_rep = {"Representante Legal del Contratista:", "C.C. Representante Legal Contratista:"}
        data_for_table = [
            ("C.C. del Contratista:" if lbl == "NIT del Contratista:" else lbl, val)
            for (lbl, val) in data_for_table if lbl not in _sin_rep
        ]
    tabla = variable_table(data_for_table, col_widths=[2.6 * inch, 4.4 * inch])
    draw_table_flowing(c, cursor, tabla, doc_ref)

    intro_text = (
        "Las partes identificadas en el presente contrato de suministro e instalación deciden libre y "
        "voluntariamente pactar y cumplir las cláusulas contractuales siguientes, las cuales se regirán por "
        "las normas civiles y comerciales colombianas."
    )
    draw_paragraph(c, cursor, intro_text, styles["intro"], doc_ref)

    # --- CLÁUSULAS DEL CONTRATO (flujo continuo, sin salto de página forzado) ---
    # No se fuerza un salto de página: las cláusulas fluyen de forma natural a
    # continuación de la portada y saltan de hoja solo cuando el contenido no cabe.
    cursor.y -= 4

    contract_time = datos.get("contract_time", "[Plazo no especificado]")
    start_date = datos.get("start_date", "[Fecha de inicio no especificada]")
    end_date = datos.get("end_date", "[Fecha de finalización no especificada]")
    advance_value = advance_value_fmt or "No aplica"
    warranties_cal = datos.get("warranties_cal", "[Tiempo de garantía no especificado; usualmente 1 año]")
    warranties_cum = datos.get("warranties_cum", "No aplica")
    warranties_ant = datos.get("warranties_ant", "No aplica")
    warranties_rce = datos.get("warranties_rce", "No aplica")
    warranties_amp_sal = datos.get("warranties_amp_sal", "No aplica")
    warranties_other = datos.get("warranties_other", "No aplica")
    employer_address = datos.get("employer_address", "[Dirección Contratante no especificada]")
    contractor_address = datos.get("contractor_address", "[Dirección Contratista no especificada]")
    contractor_email = datos.get("contractor_email", "[Correo Contratista no especificado]")
    offer = datos.get("offer", "N/A")

    clausulas = [
        (
            "PRIMERA. OBJETO DEL CONTRATO:",
            "EL CONTRATISTA se obliga para con EL CONTRATANTE a realizar el suministro e instalación del "
            "objeto contratado, de acuerdo con las especificaciones descritas en la preorden generada por la "
            "dirección de obra y en el lugar pactado por las partes. EL CONTRATISTA ejecutará el objeto "
            "pactado y demás actividades relacionadas con el contrato de forma correcta, utilizando toda su "
            "pericia, diligencia y mayor esfuerzo.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> Las actividades y costos extras o adicionales serán autorizados por EL "
            "CONTRATANTE y se cobrarán conforme a los precios previamente pactados. En caso contrario, EL "
            "CONTRATISTA no tendrá derecho a facturarlos ni reclamarlos.<br/><br/>"
            "<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATISTA suministrará todos los materiales, equipos, herramientas "
            "y elementos necesarios para la completa ejecución de este contrato, salvo que expresamente se "
            "pacte lo contrario.<br/><br/>",
        ),
        (
            "SEGUNDA. PLAZO DE ENTREGA Y/O EJECUCIÓN:",
            f"El plazo de entrega y/o ejecución del contrato es el determinado por las partes en el cuadro "
            f"general del presente contrato ({contract_time}), y se ejecutará entre la fecha de inicio pactada "
            f"({start_date}) y la fecha de finalización pactada ({end_date}), contándose a partir de dicha "
            f"fecha de inicio o desde la orden de inicio emitida por escrito por EL CONTRATANTE a EL "
            f"CONTRATISTA.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> Durante este período, EL CONTRATISTA se obliga a la ejecución completa "
            "del objeto del contrato a entera satisfacción de EL CONTRATANTE, pudiéndose prorrogar por mutuo "
            "acuerdo por escrito entre las partes, detallando el motivo de dicha prórroga.<br/><br/>"
            "<b>PARÁGRAFO SEGUNDO:</b> Podrá suspenderse temporalmente la ejecución del contrato por "
            "circunstancias de fuerza mayor, caso fortuito o por acuerdo de las partes. El tiempo de "
            "suspensión no se computará dentro del plazo del contrato, y se formalizará por escrito. EL "
            "CONTRATISTA se compromete a mantener vigentes las pólizas durante el tiempo que dure la "
            "suspensión del contrato; de no hacerlo, incurrirá en incumplimiento grave.<br/><br/>"
            "<b>PARÁGRAFO TERCERO:</b> Toda modificación en plazo, precio o demás condiciones deberá ser "
            "informada por EL CONTRATISTA a la compañía de seguros, siendo este responsable de la vigencia y "
            "actualización de las pólizas del contrato.<br/><br/>",
        ),
        (
            "TERCERA. VALOR Y FORMA DE PAGO:",
            f"El valor del presente contrato es la suma estipulada y pactada por las partes en el cuadro "
            f"general del contrato, incluido el IVA y demás impuestos aplicables. La forma de pago será la "
            f"determinada por las partes en dicho cuadro general.<br/><br/>"
            f"<b>ANTICIPO:</b> Si se pactó un anticipo por valor de {advance_value}, EL CONTRATANTE lo "
            f"entregará a EL CONTRATISTA previa constitución y aprobación de la póliza de buen manejo y "
            f"correcta inversión del anticipo. Dicho anticipo se amortizará en los pagos subsiguientes, en la "
            f"proporción que acuerden las partes, o en su totalidad en el primer pago posterior a su "
            f"entrega.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Para efectos de pago, EL CONTRATISTA deberá presentar factura o cuenta "
            f"de cobro que cumpla con los requisitos legales, acompañada de los soportes que acrediten la "
            f"entrega de los bienes y/o la ejecución de los servicios a satisfacción de EL CONTRATANTE, así "
            f"como la vigencia de las pólizas, si fueren exigidas. Las facturas deberán identificar el número "
            f"de contrato y contar con el visto bueno de EL CONTRATANTE.<br/><br/>"
            f"<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATANTE podrá rechazar las facturas o cuentas de cobro que no "
            f"cumplan con los requisitos exigidos, sin que ello genere mora ni intereses.<br/><br/>"
            f"<b>PARÁGRAFO TERCERO:</b> Cuando la factura o cuenta de cobro cumpla con todos los requisitos "
            f"exigidos previamente, el contratante cancelará el valor al contratista máximo dentro de los 15 "
            f"días hábiles siguientes.<br/><br/>",
        ),
        (
            "CUARTA. OBLIGACIONES DEL CONTRATISTA:",
            "Además de las inherentes a la naturaleza del contrato, serán obligaciones especiales de EL "
            "CONTRATISTA: 1. Ejecutar el objeto contractual con la pericia, diligencia, idoneidad y calidad "
            "requeridas, dentro de los plazos convenidos. 2. Suministrar bienes y/o servicios que cumplan con "
            "las especificaciones técnicas ofrecidas y/o pactadas. 3. Realizar la instalación, cuando aplique, "
            "de acuerdo con las normas técnicas, planos y diseños aprobados, utilizando personal calificado. "
            "4. Obtener por su cuenta las licencias, permisos o autorizaciones que se requieran para la "
            "ejecución del contrato, cuando aplique. 5. Contratar y pagar al personal necesario para la "
            "ejecución del contrato, cumpliendo con todas sus obligaciones laborales y de seguridad social. "
            "6. Mantener indemne a EL CONTRATANTE frente a reclamaciones de sus trabajadores o de terceros "
            "derivadas de su actuación. 7. Constituir y mantener vigentes las pólizas de garantía exigidas. "
            "8. Responder por la calidad de los bienes suministrados y/o los servicios prestados, y por los "
            "vicios ocultos de los mismos. 9. Entregar manuales de operación, mantenimiento, fichas técnicas y "
            "certificados de calidad de los bienes, cuando aplique. 10. Cumplir con la normatividad de "
            "seguridad y salud en el trabajo durante la ejecución de las labores de instalación. 11. Informar "
            "oportunamente a EL CONTRATANTE sobre cualquier circunstancia que pueda afectar la ejecución del "
            "contrato. 12. Liquidar el contrato una vez cumplido su objeto. 13. Actuar siempre de buena "
            "fe.<br/><br/>",
        ),
        (
            "QUINTA. OBLIGACIONES DEL CONTRATANTE:",
            "Serán obligaciones especiales de EL CONTRATANTE: a) Pagar el valor del contrato en la forma y "
            "plazos convenidos. b) Suministrar la información y documentación necesaria que requiera EL "
            "CONTRATISTA para la ejecución del contrato. c) Facilitar el acceso a las instalaciones o lugares "
            "donde deba realizarse el suministro o la instalación, cuando aplique. d) Realizar la supervisión "
            "y dar el visto bueno a los trabajos o entregas, o manifestar sus observaciones de manera "
            "oportuna. e) Cumplir con las demás obligaciones que se deriven de la naturaleza del "
            "contrato.<br/><br/>",
        ),
        (
            "SEXTA. RETENCIONES Y GARANTÍAS DE PAGO:",
            "EL CONTRATANTE podrá efectuar las retenciones de ley (Retefuente, ReteICA, ReteIVA, entre otras) "
            "a que haya lugar sobre los pagos. Si se pacta una retención en garantía, esta será del diez por "
            "ciento (10%) del valor de cada pago, y será devuelta a EL CONTRATISTA una vez se haya liquidado "
            "el contrato a satisfacción y cumplido el objeto del mismo, sin que genere intereses.<br/><br/>",
        ),
        (
            "SÉPTIMA. TERMINACIÓN DEL CONTRATO:",
            "El presente contrato terminará por: 1. Vencimiento del plazo pactado. 2. Cumplimiento total del "
            "objeto contractual. 3. Mutuo acuerdo entre las partes, constando por escrito. 4. Incumplimiento "
            "grave de las obligaciones por alguna de las partes, que faculte a la otra para darlo por "
            "terminado unilateralmente, previa comunicación escrita. 5. Decisión unilateral de EL CONTRATANTE, "
            "con notificación escrita a EL CONTRATISTA con al menos quince (15) días calendario de antelación, "
            "reconociendo los trabajos ejecutados y/o bienes entregados a satisfacción. 6. Fuerza mayor o caso "
            "fortuito que imposibilite de forma definitiva la continuación del contrato. 7. Las demás "
            "causales legales.<br/><br/>",
        ),
        (
            "OCTAVA. SUPERVISIÓN:",
            "EL CONTRATANTE ejercerá la supervisión del contrato a través de la persona o dependencia que "
            "designe, quien podrá formular observaciones y solicitar correcciones para asegurar el "
            "cumplimiento del objeto contractual.<br/><br/>",
        ),
        (
            "NOVENA. CALIDAD Y GARANTÍA DE LOS BIENES Y SERVICIOS:",
            f"EL CONTRATISTA garantiza que los bienes suministrados son nuevos, de primera calidad, libres de "
            f"defectos de fabricación, y cumplen con las especificaciones ofrecidas. La garantía mínima será "
            f"de {warranties_cal}, contada a partir de la entrega y recibo a satisfacción. En caso de "
            f"instalación, se garantiza la correcta ejecución de los trabajos. EL CONTRATISTA se obliga a "
            f"reparar o reemplazar, a su costo, cualquier bien defectuoso, o a corregir cualquier servicio "
            f"deficiente cubierto por la garantía, dentro de un plazo razonable.<br/><br/>",
        ),
        (
            "DÉCIMA. ENTREGA Y RECIBO:",
            "La entrega de los bienes y/o la finalización de la instalación se formalizará mediante acta de "
            "entrega y recibo a satisfacción, suscrita por ambas partes. EL CONTRATANTE dispondrá de un plazo "
            "razonable para verificar la conformidad de lo entregado antes de firmar el recibo. Los recibos "
            "parciales no implican aceptación final.<br/><br/>",
        ),
        (
            "DÉCIMA PRIMERA. DEVOLUCIONES O RECHAZOS:",
            "EL CONTRATANTE podrá rechazar los bienes o servicios que no cumplan con las especificaciones o "
            "presenten defectos. En tal caso, EL CONTRATISTA deberá retirarlos y/o corregirlos a su costo "
            "dentro del plazo que se le indique, sin perjuicio de las demás acciones a que haya lugar.<br/><br/>",
        ),
        (
            "DÉCIMA SEGUNDA. INDEPENDENCIA LABORAL (SI APLICA INSTALACIÓN):",
            "Si el contrato incluye instalación, se reitera que no existirá vínculo laboral entre EL "
            "CONTRATANTE y el personal de EL CONTRATISTA. Este último es el único empleador y responsable de "
            "todas las obligaciones laborales y de seguridad social de sus trabajadores.<br/><br/>",
        ),
        (
            "DÉCIMA TERCERA. INDEMNIDAD:",
            "EL CONTRATISTA mantendrá indemne a EL CONTRATANTE frente a cualquier reclamación, demanda, "
            "sanción o costo derivado del incumplimiento de sus obligaciones contractuales, legales o "
            "laborales (cuando aplique), o por daños causados a terceros durante la ejecución del "
            "contrato.<br/><br/>",
        ),
        (
            "DÉCIMA CUARTA. CESIÓN Y SUBCONTRATACIÓN:",
            "EL CONTRATISTA no podrá ceder total ni parcialmente este contrato sin la autorización previa y "
            "escrita de EL CONTRATANTE. Podrá subcontratar actividades específicas, pero seguirá siendo el "
            "único responsable ante EL CONTRATANTE por la totalidad del objeto contractual.<br/><br/>",
        ),
        (
            "DÉCIMA QUINTA. INCUMPLIMIENTO Y MULTAS:",
            "En caso de incumplimiento de las obligaciones por parte de EL CONTRATISTA, EL CONTRATANTE podrá, "
            "previo requerimiento escrito, imponer multas diarias sucesivas equivalentes al cero punto cinco "
            "por ciento (0.5%) del valor total del contrato por cada día de retraso o incumplimiento, hasta un "
            "máximo del diez por ciento (10%) del valor del contrato, sin perjuicio de poder declarar la "
            "terminación del contrato y exigir el pago de la cláusula penal y/o la indemnización de "
            "perjuicios.<br/><br/>",
        ),
        (
            "DÉCIMA SEXTA. GARANTÍAS:",
            f"En caso de que en la información general del presente contrato se solicite a EL CONTRATISTA "
            f"constituir pólizas a favor de EL CONTRATANTE (Cumplimiento: {warranties_cum}; Anticipo: "
            f"{warranties_ant}; Salarios: {warranties_amp_sal}; RCE: {warranties_rce}; Calidad: "
            f"{warranties_cal}; Otras: {warranties_other}). La Garantía de Responsabilidad Civil deberá tener "
            f"subamparos como: RC cruzada, Patronal, Vehículos propios y no propios, Contratistas y "
            f"subcontratistas, Daño emergente y lucro cesante.<br/><br/>"
            f"<b>EL CONTRATISTA se compromete a:</b><br/><br/>"
            f"<b>1.</b> Para la emisión de las pólizas el CONTRATISTA, a través de la agencia Seguros BLIN "
            f"SEGUROS LTDA, expedirá las pólizas bajo la mitigación de riesgos del CONTRATANTE de Grandes "
            f"Beneficiarios; el CONTRATISTA hará entrega de los siguientes documentos requeridos para la "
            f"expedición de las pólizas dentro de los tres (3) días hábiles siguientes contados a partir de la "
            f"suscripción del contrato.<br/><br/>"
            f"<b>2. Documentos requeridos para la expedición de las pólizas:</b> EL CONTRATISTA hará entrega de "
            f"los siguientes documentos dentro de los tres (3) días hábiles siguientes a la suscripción del "
            f"contrato:<br/>"
            f"<b>Persona Jurídica:</b> Formulario de conocimiento del cliente (Formulario SARLAFT); estados "
            f"financieros actualizados de los dos (2) últimos años contables; certificado de cámara de comercio "
            f"con vigencia no mayor a treinta (30) días; RUT; documento de identidad del representante legal; y "
            f"récord de obras, cuando sea necesario.<br/>"
            f"<b>Persona Natural:</b> Formulario de conocimiento del cliente (Formulario SARLAFT); declaración "
            f"de renta del año anterior; certificado de cámara de comercio con vigencia no mayor a treinta (30) "
            f"días; RUT; documento de identidad; y récord de obras.<br/><br/>"
            f"La persona de contacto para la expedición de las pólizas es: <b>Ansorena Orjuela Arango</b> "
            f"(gerenciagenerales@blinseguros.com, celular 310 891 8342) y <b>Claudia Mejía</b> "
            f"(dirtecnico@blinseguros.com, celular 301 589 2626).<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Las anteriores garantías están sujetas a la aprobación de EL "
            f"CONTRATANTE, y se solicitará a la compañía de seguros respectiva que los plazos de vigencia se "
            f"desplacen para su inicio desde la fecha de recibo a satisfacción, o desde la culminación de los "
            f"trabajos, según lo exigido en esta cláusula.<br/><br/>"
            f"<b>PARÁGRAFO SEGUNDO:</b> Será responsabilidad de EL CONTRATISTA ampliar y ajustar las garantías "
            f"en caso de modificación al contrato, dando el aviso respectivo a la compañía de seguros "
            f"correspondiente.<br/><br/>",
        ),
        (
            "DÉCIMA SÉPTIMA. CLÁUSULA PENAL:",
            "En caso de incumplimiento grave de las obligaciones por parte de EL CONTRATISTA, este pagará a "
            "EL CONTRATANTE, a título de pena, una suma equivalente al veinte por ciento (20%) del valor total "
            "del contrato. El pago de la pena no extingue la obligación principal ni el derecho a reclamar "
            "indemnización por perjuicios mayores.<br/><br/>",
        ),
        (
            "DÉCIMA OCTAVA. NOTIFICACIONES:",
            f"Toda notificación se dirigirá a las siguientes direcciones: EL CONTRATANTE: {employer_address}. "
            f"EL CONTRATISTA: {contractor_address}, correo electrónico: {contractor_email}. Cualquier cambio "
            f"deberá ser notificado por escrito.<br/><br/>",
        ),
        (
            "DÉCIMA NOVENA. CONFIDENCIALIDAD:",
            "Las partes guardarán confidencialidad sobre la información técnica, comercial o de cualquier "
            "otra naturaleza que conozcan con ocasión de este contrato y que no sea de dominio "
            "público.<br/><br/>",
        ),
        (
            "VIGÉSIMA. PROPIEDAD INTELECTUAL:",
            "Si de la ejecución del contrato resultaren obras protegidas por derechos de autor o propiedad "
            "industrial, los derechos patrimoniales sobre estas se cederán en su totalidad a EL "
            "CONTRATANTE.<br/><br/>",
        ),
        (
            "VIGÉSIMA PRIMERA. ACTA DE LIQUIDACIÓN:",
            "Una vez terminado el contrato, las partes procederán a su liquidación de común acuerdo dentro de "
            "los treinta (30) días siguientes, dejando constancia de las obligaciones cumplidas, pendientes, y "
            "de los saldos a favor o en contra de cada una.<br/><br/>",
        ),
        (
            "VIGÉSIMA SEGUNDA. ANEXOS:",
            f"Forman parte integral de este contrato: 1. La propuesta económica o cotización No. {offer}. 2. "
            f"Fotocopia de la cédula del representante legal de EL CONTRATISTA. 3. Certificado de existencia y "
            f"representación legal de EL CONTRATISTA. 4. RUT de EL CONTRATISTA. 5. Pólizas de garantía, cuando "
            f"apliquen.<br/><br/>",
        ),
        (
            "VIGÉSIMA TERCERA. NEGOCIOS LÍCITOS Y PREVENCIÓN LA/FT:",
            "Las partes declaran que sus recursos provienen de actividades lícitas y que no se encuentran en "
            "listas restrictivas (OFAC, ONU, entre otras). Se comprometen a cumplir con la normatividad sobre "
            "prevención de lavado de activos y financiación del terrorismo.<br/><br/>",
        ),
        (
            "VIGÉSIMA CUARTA. LEGISLACIÓN APLICABLE Y DOMICILIO:",
            "Este contrato se rige por las leyes de la República de Colombia. Para todos los efectos legales, "
            "el domicilio contractual es el municipio de Rionegro, Antioquia.<br/><br/>",
        ),
    ]

    for titulo, texto in clausulas:
        draw_clause(c, cursor, titulo, texto, styles, doc_ref)

    texto_final_constancia = (
        "Para constancia de lo anterior, se firma por las partes en dos (2) ejemplares del mismo tenor "
        "literal, en el municipio de Rionegro, Antioquia, en la fecha indicada en el encabezado."
    )
    draw_paragraph(c, cursor, texto_final_constancia, styles["clause_body"], doc_ref)

    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 2.15 * inch,
                "role": "EL CONTRATANTE",
                "lines": [
                    datos.get("employer_name", ""),
                    f"Rep. Legal: {datos.get('legal_representative', '')}",
                    f"C.C. No.: {datos.get('legal_representative_id', '')}",
                ],
            },
            {
                "x_center": page_width - 2.15 * inch,
                "role": "EL CONTRATISTA",
                "lines": (
                    [
                        datos.get("contractor_name", ""),
                        f"C.C. No.: {datos.get('contractor_id', '')}",
                    ]
                    if es_natural else
                    [
                        datos.get("contractor_name", ""),
                        f"Rep. Legal: {datos.get('legal_representative_contractor', '')}",
                        f"C.C. No.: {datos.get('legal_representative_contractor_id', '')}",
                    ]
                ),
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"PDF de Suministro generado exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo_suministro = {
        "contract_number": "CS-2024-005", "contract_date": "20/05/2024",
        "employer_name": "INGETECH S.A.S.", "employer_nit": "900.123.456-7",
        "legal_representative": "Carlos Pérez", "legal_representative_id": "12345678",
        "employer_address": "Calle Falsa 123, Medellín",
        "contractor_name": "Suministros Industriales XYZ Ltda.", "contractor_id": "800.987.654-3",
        "legal_representative_contractor": "Laura Gómez", "legal_representative_contractor_id": "87650000",
        "contractor_address": "Avenida Siempreviva 742, Rionegro", "contractor_phone": "3017654321",
        "contractor_email": "ventas@suministrosxyz.com",
        "contract_object": "Suministro e instalación de 10 luminarias LED tipo industrial para bodega y 5 cámaras de seguridad IP.",
        "project_name": "Bodega Principal INGETECH - Ampliación", "project_city": "Rionegro, Antioquia",
        "value": "15000000",
        "payment_frequency": "50% anticipo, 50% contra entrega e instalación a satisfacción.",
        "contract_time": "Quince (15) días calendario.",
        "start_date": "01/06/2024",
        "end_date": "15/06/2024",
        "warranties_cum": "Póliza de Cumplimiento por el 20% del valor del contrato.",
        "warranties_ant": "Póliza de Buen Manejo del Anticipo por el 100% del anticipo.",
        "warranties_cal": "Garantía de los bienes por 1 año contra defectos de fábrica. Garantía de instalación por 6 meses.",
        "warranties_rce": "No aplica.", "warranties_amp_sal": "No aplica.", "warranties_other": "No aplica.",
        "advance_value": "7500000",
        "offer": "Cotización No. SUM-088-2024 del 15/05/2024.",
        "special_observations": "Las luminarias deben ser de mínimo 150W y las cámaras con visión nocturna.",
    }
    generar_pdf_suministro(datos_ejemplo_suministro)
