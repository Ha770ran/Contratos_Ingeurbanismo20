# pdf_generators/obra_pdf.py
"""Generador del Contrato Civil de Obra en PDF (ReportLab)."""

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


def generar_pdf_obra(datos):
    """
    Genera el PDF del Contrato Civil de Obra.

    Args:
        datos (dict): Variables del contrato recolectadas desde el formulario web.
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    nombre_archivo = f"Contrato_Obra_{datos.get('contract_number', 'SNC')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    # Paleta y logo según el contratante (grafito INGEURBANISMO / carmín ROMBO / azul por defecto).
    logo_marca = activar_paleta_por_contratante(datos.get("employer_name", ""))
    styles = get_styles()
    doc_ref = f"Contrato de Obra Civil No. {datos.get('contract_number', 'S/N')}"

    # Montos formateados a moneda + letras (p. ej. "$ 250.000.000 (DOSCIENTOS ... M/CTE)")
    value_fmt = formatear_moneda(datos.get("value", ""))
    advance_value_fmt = formatear_moneda(datos.get("advance_value", ""))

    # Tipo de persona del contratista: 'natural' ajusta la redacción (sin representante legal).
    es_natural = str(datos.get("contractor_person_type", "")).strip().lower() == "natural"

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---
    draw_document_header(c, cursor, "Contrato Civil de Obra", doc_ref, logo_path=logo_marca)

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
        ("Nombre del Proyecto:", datos.get("project_name", "")),
        ("Ciudad del Proyecto:", datos.get("project_city", "")),
        ("Valor del Contrato:", value_fmt),
        ("Período de Pago:", datos.get("payment_frequency", "")),
        ("Duración del Contrato:", datos.get("contract_time", "")),
        ("Fecha de Inicio del Contrato:", datos.get("start_date", "")),
        ("Fecha de Finalización del Contrato:", datos.get("end_date", "")),
        ("Póliza de Cumplimiento:", datos.get("warranties_cum", "")),
        ("Póliza de Anticipo:", datos.get("warranties_ant", "")),
        ("Póliza de Salarios y Prestaciones Sociales:", datos.get("warranties_amp_sal", "")),
        ("Póliza de Responsabilidad Civil Extracontractual:", datos.get("warranties_rce", "")),
        ("Póliza de Calidad y Correcto Funcionamiento:", datos.get("warranties_cal", "")),
        ("Otras Pólizas:", datos.get("warranties_other", "")),
        ("Valor del Anticipo:", advance_value_fmt),
        ("Oferta o Cotización:", datos.get("offer", "")),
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
        "Las partes identificadas en el presente contrato deciden libre y voluntariamente pactar y "
        "cumplir las siguientes cláusulas, las cuales se regirán por las normas civiles y comerciales "
        "colombianas."
    )
    draw_paragraph(c, cursor, intro_text, styles["intro"], doc_ref)

    # --- CLÁUSULAS DEL CONTRATO (flujo continuo, sin salto de página forzado) ---
    # No se fuerza un salto de página: las cláusulas fluyen de forma natural a
    # continuación de la portada y saltan de hoja solo cuando el contenido no cabe.
    cursor.y -= 4

    contract_object = datos.get('contract_object', '[Objeto no especificado]')
    project_name = datos.get('project_name', '[Proyecto no especificado]')
    project_city = datos.get('project_city', '[Ciudad no especificada]')
    contract_time = datos.get('contract_time', '[Duración no especificada]')
    contract_date = datos.get('contract_date', '[Fecha no especificada]')
    start_date = datos.get('start_date', '[Fecha de inicio no especificada]')
    end_date = datos.get('end_date', '[Fecha de finalización no especificada]')
    value = value_fmt or '[Valor no especificado]'
    payment_frequency = datos.get('payment_frequency', '[Frecuencia de pago no especificada]')
    advance_value = advance_value_fmt or '[Valor de anticipo no especificado]'
    warranties_cum = datos.get('warranties_cum', 'N/A')
    warranties_ant = datos.get('warranties_ant', 'N/A')
    warranties_amp_sal = datos.get('warranties_amp_sal', 'N/A')
    warranties_rce = datos.get('warranties_rce', 'N/A')
    warranties_cal = datos.get('warranties_cal', 'N/A')
    warranties_other = datos.get('warranties_other', 'N/A')
    offer = datos.get('offer', 'N/A')
    employer_address = datos.get('employer_address', '[Dirección Contratante no especificada]')
    contractor_address = datos.get('contractor_address', '[Dirección Contratista no especificada]')
    contractor_email = datos.get('contractor_email', '[Email Contratista no especificado]')

    clausulas = [
        (
            "PRIMERA. OBJETO DEL CONTRATO:",
            f"EL CONTRATISTA se obliga para con EL CONTRATANTE a ejecutar, de forma correcta y utilizando "
            f"toda su pericia, diligencia y mayor esfuerzo, la obra civil y demás actividades relacionadas "
            f"con el objeto contractual «{contract_object}», para el proyecto denominado «{project_name}», "
            f"ubicado en {project_city}.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Las actividades y costos extras o adicionales serán autorizados por "
            f"EL CONTRATANTE y se cobrarán conforme a los precios previamente pactados. En caso contrario, "
            f"EL CONTRATISTA no tendrá derecho a facturarlos ni reclamarlos.<br/><br/>"
            f"<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATISTA suministrará todos los materiales, herramientas y "
            f"elementos necesarios para la ejecución de este contrato.<br/><br/>",
        ),
        (
            "SEGUNDA. DURACIÓN DEL CONTRATO:",
            f"El plazo de ejecución del contrato es el establecido en la información general del presente "
            f"documento ({contract_time}), y se ejecutará entre la fecha de inicio pactada ({start_date}) y "
            f"la fecha de finalización pactada ({end_date}), contándose a partir de dicha fecha de inicio o "
            f"desde la orden de inicio emitida por escrito por EL CONTRATANTE a EL CONTRATISTA.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Durante este período, EL CONTRATISTA se obliga a la ejecución completa "
            f"del objeto del contrato a entera satisfacción de EL CONTRATANTE, pudiéndose prorrogar por mutuo "
            f"acuerdo por escrito entre las partes, detallando el motivo de dicha prórroga.<br/><br/>"
            f"<b>PARÁGRAFO SEGUNDO:</b> Podrá suspenderse temporalmente la ejecución del contrato por "
            f"circunstancias de fuerza mayor, caso fortuito, de acuerdo con lo estipulado por la ley en estas "
            f"materias, o por acuerdo de las partes; el tiempo de suspensión no se computará dentro del plazo "
            f"del contrato. Cuando la obra deba suspenderse, EL CONTRATANTE informará a EL CONTRATISTA por "
            f"escrito, indicando la fecha de inicio y de terminación de la suspensión. En caso de que deba "
            f"reiniciarse la labor antes de la fecha prevista de terminación de la suspensión, EL CONTRATANTE "
            f"deberá informarlo a EL CONTRATISTA por escrito con dos (2) días hábiles de anticipación. EL "
            f"CONTRATISTA se compromete a mantener vigentes las pólizas durante el tiempo que dure la "
            f"suspensión del contrato; de no hacerlo, incurrirá en incumplimiento grave.<br/><br/>"
            f"<b>PARÁGRAFO TERCERO:</b> Toda modificación en plazo, precio o demás condiciones deberá ser "
            f"informada por EL CONTRATISTA a la compañía de seguros, siendo este responsable de la vigencia y "
            f"actualización de las pólizas del contrato; de no hacerlo, incurrirá en incumplimiento "
            f"grave.<br/><br/>",
        ),
        (
            "TERCERA. VALOR Y FORMA DE PAGO:",
            f"El valor estimado del contrato corresponde a la suma de {value}, incluido el IVA y demás "
            f"impuestos que se causen para el desarrollo del presente contrato. La forma de pago se efectuará "
            f"de acuerdo con lo establecido en la información general del presente documento "
            f"({payment_frequency}), teniendo en cuenta las siguientes condiciones, según se presenten: "
            f"(i) en caso de haberse pactado anticipo por valor de {advance_value}, EL CONTRATANTE podrá "
            f"entregarlo a EL CONTRATISTA hasta el porcentaje pactado, previa presentación de las pólizas "
            f"exigidas en el contrato y visto bueno de EL CONTRATANTE; si en el presente contrato no se pactó "
            f"entrega de anticipo, este numeral no será aplicable. (ii) en caso de haberse pactado pago o "
            f"desembolsos periódicos, de forma quincenal, mensual u otra, EL CONTRATANTE podrá pagar a EL "
            f"CONTRATISTA previo visto bueno de la factura y presentación de las pólizas exigidas en el "
            f"contrato; si se hubiese pactado anticipo, EL CONTRATANTE lo amortizará sobre la factura de EL "
            f"CONTRATISTA, de forma completa o porcentual, hasta completar el cien por ciento (100%) del "
            f"anticipo, según lo decida EL CONTRATANTE; si en el presente contrato no se pactaron pagos o "
            f"desembolsos periódicos, este numeral no será aplicable. (iii) en caso de haberse pactado un único "
            f"pago o desembolso al finalizar la obra o contraentrega del trabajo realizado, EL CONTRATANTE "
            f"pagará a EL CONTRATISTA al finalizar la obra, previo visto bueno de EL CONTRATANTE y presentación "
            f"de las pólizas exigidas en el contrato; si se hubiese pactado anticipo, EL CONTRATANTE amortizará "
            f"el mismo sobre la factura de EL CONTRATISTA hasta completar el cien por ciento (100%) del "
            f"anticipo; si en el presente contrato no se pactó único pago o desembolso al finalizar la obra o "
            f"contraentrega del trabajo realizado, este numeral no será aplicable.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Para la emisión de los pagos anteriores, EL CONTRATISTA deberá aportar "
            f"las facturas o cuentas de cobro correspondientes al área contable de la compañía, de acuerdo con "
            f"las siguientes condiciones: 1. Identificar el número de contrato en la factura o cuenta de "
            f"cobro. 2. Indicar el concepto de la actividad realizada. 3. Indicar la fecha de la factura o "
            f"cuenta de cobro. 4. Cumplir con el artículo 621 del Código de Comercio y los artículos 617 y 618 "
            f"del Estatuto Tributario. 5. Contar con el visto bueno por escrito de EL CONTRATANTE. 6. Al "
            f"momento de presentar la factura o cuenta de cobro, el contrato deberá estar firmado, con las "
            f"pólizas emitidas correctamente (en caso de haberse requerido) y habiendo cumplido con las "
            f"exigencias documentales del contrato. 7. EL CONTRATISTA deberá anexar, junto con la factura o "
            f"cuenta de cobro, constancia de paz y salvo de sus trabajadores respecto al pago de salarios y "
            f"demás prestaciones sociales, incluyendo salud, pensión y ARL.<br/><br/>"
            f"<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATANTE, de acuerdo con el contrato y la ley, tiene la facultad "
            f"de rechazar o no aceptar la factura o cuenta de cobro cuando se presenten inconsistencias frente "
            f"a las condiciones exigidas, sin que ello genere para EL CONTRATISTA mayores intereses, valores o "
            f"conflictos.<br/><br/>"
            f"<b>PARÁGRAFO TERCERO:</b> Cuando la factura o cuenta de cobro cumpla con todos los requisitos "
            f"exigidos previamente, el contratante cancelará el valor al contratista máximo dentro de los 15 "
            f"días hábiles siguientes.<br/><br/>",
        ),
        (
            "CUARTA. OBLIGACIONES DEL CONTRATISTA:",
            "Serán obligaciones especiales de EL CONTRATISTA: 1. Ejecutar el objeto del presente contrato de "
            "acuerdo con su conocimiento, pericia, diligencia, idoneidad, eficacia, responsabilidad y los "
            "plazos previamente convenidos. 2. Ejecutar bajo su responsabilidad técnica y administrativa el "
            "objeto de este contrato. 3. Entregar la obra civil completamente ejecutada al finalizar el tiempo "
            "pactado. 4. Contratar por su cuenta el personal idóneo que se requiera, en número y condiciones "
            "que garanticen la oportuna y correcta ejecución de los trabajos. 5. Ejercer personalmente la "
            "vigilancia administrativa del servicio objeto del contrato, así como del personal empleado o "
            "subcontratado para la ejecución de los trabajos. 6. Mantener indemne a EL CONTRATANTE frente a "
            "cualquier reclamación que presente alguno de sus trabajadores, autorizando a EL CONTRATANTE a "
            "descontar de los saldos o valores retenidos cualquier pago que deba realizar por reclamaciones "
            "laborales de sus trabajadores. 7. Pagar por su cuenta todos los salarios, prestaciones sociales y "
            "aportes a Salud, Pensión, ARL, ICBF, SENA y Caja de Compensación Familiar, así como las "
            "indemnizaciones que se causen a favor de los trabajadores a su cargo. 8. Entregar a satisfacción "
            "de EL CONTRATANTE, cuando se soliciten, las pólizas exigidas en el contrato, las cuales deberán "
            "ser aceptadas por EL CONTRATANTE previo al inicio de la labor. 9. Responder ante terceros por los "
            "daños comprobados que ocasione el personal a su cargo. 10. Cumplir con todas las obligaciones de "
            "carácter tributario que se desprendan de la naturaleza del contrato. 11. Informar pronta y "
            "oportunamente a EL CONTRATANTE de cualquier hecho o circunstancia anormal que observe, con el fin "
            "de evitar perjuicios, para lo cual deberá presentar un informe detallado por escrito. 12. Entregar "
            "los manuales de funcionamiento y mantenimiento para el usuario de la propiedad, y las fichas "
            "técnicas de los elementos, partes y equipos que hagan parte de la obra civil ejecutada. 13. "
            "Otorgar garantía de calidad, idoneidad y buen funcionamiento de los bienes o productos utilizados "
            "en la obra, y garantía de estabilidad de la misma cuando corresponda conforme a la naturaleza del "
            "contrato, en los términos del artículo 2060 del Código Civil. 14. Invertir correctamente y "
            "garantizar el buen manejo del anticipo, cuando este se hubiere pactado. 15. Atender las "
            "reclamaciones que le formule EL CONTRATANTE en un término no mayor a dos (2) días hábiles "
            "respecto del presente contrato. 16. Cumplir con todas las obligaciones laborales y parafiscales "
            "de sus propios trabajadores. 17. Cumplir con toda la normatividad colombiana relacionada con la "
            "seguridad y salud en el trabajo, y atender los requerimientos y recomendaciones que le formule EL "
            "CONTRATANTE respecto a este tema. 18. Liquidar el contrato dentro del término debido. 19. Dar "
            "cumplimiento a todas las normas legales, convencionales y reglamentarias, teniendo en cuenta que "
            "sus relaciones laborales se rigen por lo dispuesto en el Código Sustantivo del Trabajo y demás "
            "disposiciones concordantes y complementarias, siendo a cargo exclusivo de EL CONTRATISTA todos los "
            "gastos, costos, salarios, prestaciones sociales e indemnizaciones derivados de la contratación del "
            "personal requerido para el objeto del presente contrato; para la totalidad de dicho personal, EL "
            "CONTRATISTA asumirá, para todo efecto legal, la calidad jurídica de empleador. 20. Cumplir con "
            "todas las obligaciones que se desprendan de la naturaleza del presente contrato, así como con "
            "las normas y disposiciones legales o reglamentarias vigentes respecto de la ejecución del "
            "proyecto. 21. Garantizar la calidad de la mano de obra contratada, haciéndose responsable de los "
            "daños que se presenten cuando su causa sea la deficiente ejecución de los procesos de instalación. "
            "22. Responder por su equipo y material en la obra; EL CONTRATISTA deberá contar con las pólizas "
            "necesarias para asegurarlos contra todo riesgo, por lo que EL CONTRATANTE no será responsable por "
            "las pérdidas o deterioros de dichos equipos y materiales, salvo dolo o culpa grave de EL "
            "CONTRATANTE. 23. Actuar siempre de buena fe. 24. Las demás obligaciones determinadas por la "
            "ley.<br/><br/>",
        ),
        (
            "QUINTA. OBLIGACIONES DEL CONTRATANTE:",
            "Son obligaciones especiales de EL CONTRATANTE: a) Suministrar oportunamente toda la información "
            "que EL CONTRATISTA requiera para el normal desarrollo de su trabajo. b) Definir y resolver los "
            "problemas que se presenten dentro de la obra en relación con el objeto del contrato. c) Cumplir "
            "con todas las obligaciones que le impone el presente contrato, en especial el pago oportuno de la "
            "obra ejecutada. d) Las demás obligaciones determinadas por la ley.<br/><br/>",
        ),
        (
            "SEXTA. RETENCIONES:",
            "EL CONTRATISTA autoriza a EL CONTRATANTE a retener el diez por ciento (10%) del valor del "
            "contrato, aplicado sobre las facturas o cuentas de cobro presentadas por EL CONTRATISTA. EL "
            "CONTRATANTE podrá disponer de lo retenido ante la ocurrencia de cualquiera de los siguientes "
            "eventos: 1. Cuando EL CONTRATISTA no cumpla con su objeto contractual y las condiciones del "
            "contrato, por hechos que le sean imputables. 2. Cuando EL CONTRATISTA o sus dependientes hayan "
            "causado un daño o perjuicio a EL CONTRATANTE por hechos imputables al contratista. 3. Cuando EL "
            "CONTRATISTA no haya suscrito las pólizas requeridas en el presente contrato. 4. Cuando la ley "
            "exija efectuar la retención.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> Las autorizaciones de retención se extenderán hasta por las sumas que EL "
            "CONTRATISTA llegare a adeudar a sus dependientes, el valor de las pólizas, el monto de los "
            "perjuicios graves causados, el valor de las herramientas, o el de la retención en la fuente, según "
            "el caso.<br/><br/>"
            "<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATANTE devolverá el dinero retenido a EL CONTRATISTA cuando el "
            "contrato termine, se reciba por escrito y a satisfacción de EL CONTRATANTE la labor ejecutada, y "
            "se haya liquidado sin inconveniente alguno. La devolución de lo retenido no causará "
            "intereses.<br/><br/>",
        ),
        (
            "SÉPTIMA. TERMINACIÓN DEL CONTRATO:",
            "El presente contrato terminará, además, por cualquiera de las siguientes causas: 1. Por las "
            "causales legales. 2. Por mutuo acuerdo de las partes, el cual deberá constar por escrito. 3. Por "
            "resolución o terminación, según el caso, sin perjuicio de la responsabilidad e indemnización de "
            "perjuicios a que haya lugar conforme a las reglas generales y especiales. 4. Por decisión "
            "unilateral de EL CONTRATANTE, previa notificación por escrito a EL CONTRATISTA con tres (3) días "
            "hábiles de anticipación, reconociendo lo realmente ejecutado hasta la fecha. 5. Por el vencimiento "
            "del plazo, es decir, la preclusión de la oportunidad expresa o tácita para su ejecución, a menos "
            "que las partes acuerden continuar con ella. 6. Por la inejecución, ejecución tardía o defectuosa, "
            "o por el incumplimiento por cualquiera de las partes de las obligaciones contraídas en el presente "
            "contrato, sin perjuicio de la responsabilidad e indemnización de perjuicios a que haya lugar. 7. "
            "Por la cesación de pagos, concurso de acreedores, insolvencia o embargos judiciales de cualquiera "
            "de las partes que afecten el cumplimiento de las obligaciones adquiridas en los términos del "
            "presente contrato. 8. Cuando EL CONTRATISTA sea incluido en listas restrictivas, tales como la "
            "lista OFAC (Specially Designated Nationals), la Lista Clinton, SARLAFT o de similar naturaleza. 9. "
            "Por la cesión del presente contrato que hiciere EL CONTRATISTA a cualquier otra persona sin "
            "autorización escrita de EL CONTRATANTE. 10. Cuando EL CONTRATISTA se rehúse a suscribir las "
            "garantías o pólizas exigidas. 11. Por fuerza mayor o caso fortuito que impida el cumplimiento del "
            "contrato. 12. Por la evasión, durante la ejecución del contrato, del pago total o parcial de los "
            "aportes a los sistemas de seguridad social en salud, pensiones y riesgos laborales. 13. Las demás "
            "que determine la ley.<br/><br/>",
        ),
        (
            "OCTAVA. SUPERVISIÓN DEL CONTRATO:",
            "EL CONTRATANTE, a través de sus representantes o delegados para el efecto, supervisará la "
            "ejecución del servicio contratado y podrá formular las observaciones del caso, con el fin de que "
            "sean analizadas conjuntamente con EL CONTRATISTA y este efectúe las modificaciones o correcciones "
            "a que haya lugar.<br/><br/>",
        ),
        (
            "NOVENA. CALIDAD Y ESTATUTO DEL CONSUMIDOR:",
            "EL CONTRATISTA se compromete, en virtud del presente contrato, a darle estricto cumplimiento con "
            "observancia de las disposiciones de la Ley 1480 de 2011 (Estatuto del Consumidor) a favor del "
            "consumidor final y/o de la propiedad horizontal, garantizando las condiciones de estabilidad, "
            "calidad e idoneidad del suministro, la instalación y los materiales que se adquieran para "
            "incorporarlos al proyecto; a contar con una política de garantías; y a asumir cualquier "
            "responsabilidad ante la autoridad competente como consecuencia de incumplimiento, requerimiento o "
            "reclamo.<br/><br/>",
        ),
        (
            "DÉCIMA. ENTREGA Y RECIBO DE LAS OBRAS:",
            "A más tardar cinco (5) días antes del vencimiento del plazo de ejecución estipulado en el "
            "presente contrato, EL CONTRATISTA deberá tener debidamente terminada y aprobada, a satisfacción de "
            "EL CONTRATANTE, la totalidad del objeto contratado, completamente lista para iniciar su servicio u "
            "operación, y libre de escombros, materiales sobrantes, formaletas y similares; en caso de "
            "incumplimiento, se ordenará a EL CONTRATISTA atender los daños y perjuicios que se generen. Los "
            "recibos parciales o pagos que EL CONTRATANTE realice sobre parte del objeto del presente contrato "
            "no implican su aceptación final, dado que la obligación de EL CONTRATISTA es entregar la obra en "
            "su totalidad. A pesar de la entrega, la responsabilidad de EL CONTRATISTA subsistirá por el tiempo "
            "que señale la cláusula sobre garantías y pólizas.<br/><br/>",
        ),
        (
            "DÉCIMA PRIMERA. DEVOLUCIONES:",
            "EL CONTRATANTE y/o la interventoría, cuando aplique, podrán rechazar los recibos parciales y "
            "final de la obra ejecutada y no autorizar el pago correspondiente si las obras no se ajustan a las "
            "especificaciones suministradas. En tales eventos, EL CONTRATISTA deberá efectuar las correcciones "
            "pertinentes dentro de los diez (10) días siguientes a la observación.<br/><br/>",
        ),
        (
            "DÉCIMA SEGUNDA. INDEPENDENCIA LABORAL:",
            "El presente contrato no genera dependencia laboral entre EL CONTRATISTA y EL CONTRATANTE, "
            "situación que exime a EL CONTRATANTE de toda responsabilidad presente y futura respecto al pago de "
            "salarios, prestaciones, indemnizaciones y demás conceptos que puedan derivar en una relación "
            "laboral entre EL CONTRATISTA y el personal que este contrate para realizar las obras. De "
            "presentarse alguna reclamación de carácter laboral, EL CONTRATISTA saldrá al saneamiento y "
            "responderá por la totalidad de la reclamación.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> EL CONTRATISTA se obliga a mantener a su personal debidamente afiliado a "
            "una E.P.S. y a un fondo de pensiones y cesantías. Será por su cuenta el cumplimiento de todas las "
            "obligaciones por concepto de salarios y prestaciones sociales, con fundamento en las normas "
            "legales vigentes, así como las prestaciones extralegales que tenga establecidas o establezca con "
            "sus trabajadores en pactos o convenciones colectivas.<br/><br/>"
            "<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATISTA suministrará a sus trabajadores los equipos de protección "
            "personal e implementos necesarios para la ejecución de las labores, y tomará las medidas para "
            "mantener en la obra la higiene y la seguridad en el trabajo, conforme a las normas legales que "
            "regulan la materia, incluyendo el orden y el aseo de los sitios de trabajo. De igual forma, deberá "
            "asegurar que sus trabajadores usen correctamente los elementos de protección personal y demás "
            "dispositivos para la prevención y el control de los riesgos laborales.<br/><br/>"
            "<b>PARÁGRAFO TERCERO:</b> EL CONTRATISTA tomará las precauciones necesarias para la seguridad del "
            "personal a su cargo o servicio y de los transeúntes, de acuerdo con la reglamentación vigente en "
            "el país. De encontrarse que no se da cumplimiento en la obra a lo aquí establecido y a las normas "
            "sobre seguridad y salud en el trabajo, se suspenderá la prestación del servicio.<br/><br/>"
            "<b>PARÁGRAFO CUARTO:</b> EL CONTRATANTE podrá impedir el acceso a la obra del personal de EL "
            "CONTRATISTA hasta tanto este último demuestre el cumplimiento de las obligaciones aquí previstas "
            "en materia de seguridad social, según los términos establecidos por la ley, sin que ello pueda ser "
            "utilizado por EL CONTRATISTA como justificación para ampliar el plazo del contrato, incumplirlo o "
            "reclamar perjuicios.<br/><br/>"
            "<b>PARÁGRAFO QUINTO:</b> No existe vínculo ni relación laboral alguna entre EL CONTRATISTA y EL "
            "CONTRATANTE; esta salvedad se extiende al personal o dependientes de EL CONTRATISTA que este "
            "utilice en la ejecución del objeto del presente contrato.<br/><br/>",
        ),
        (
            "DÉCIMA TERCERA. CONDICIONES:",
            "Las partes establecen expresamente que EL CONTRATANTE no reconocerá a EL CONTRATISTA recargos por "
            "horas extras, nocturnas, ni por trabajo en dominical o festivo, ni por alimentación de los "
            "trabajadores de EL CONTRATISTA, tanto en horarios extendidos como normales.<br/><br/>",
        ),
        (
            "DÉCIMA CUARTA. INDEMNIDAD:",
            "EL CONTRATISTA actuará por su propia cuenta, con absoluta autonomía e independencia, sin "
            "subordinación laboral respecto de EL CONTRATANTE; sus derechos se limitarán, de acuerdo con la "
            "naturaleza del contrato, a exigir el cumplimiento de las obligaciones pactadas y el pago de los "
            "honorarios estipulados, y sus obligaciones se circunscriben a la prestación del servicio para el "
            "cual fue contratado. En consecuencia, EL CONTRATISTA mantendrá indemne a EL CONTRATANTE frente a "
            "los requerimientos judiciales y extrajudiciales que invoquen los trabajadores y el personal a "
            "cargo de EL CONTRATISTA como resultado del incumplimiento de sus obligaciones. Cualquier costo en "
            "que incurra EL CONTRATANTE para la defensa de sus intereses, o suma que deba cancelar como "
            "consecuencia de las situaciones planteadas en este contrato o de cualquier otra derivada del "
            "incumplimiento de las obligaciones de EL CONTRATISTA, deberá ser reintegrado en su totalidad a EL "
            "CONTRATANTE, debidamente actualizado, sin requerimiento judicial o extrajudicial previo, a lo cual "
            "renuncia EL CONTRATISTA con la firma de este contrato.<br/><br/>",
        ),
        (
            "DÉCIMA QUINTA. CALIDAD DE LOS SERVICIOS:",
            "EL CONTRATISTA asume, frente a EL CONTRATANTE, toda responsabilidad por la calidad, cantidad y "
            "oportunidad de los trabajos ejecutados objeto del presente contrato, cuya calidad mínima será la "
            "establecida en el Estatuto del Consumidor para estos casos.<br/><br/>",
        ),
        (
            "DÉCIMA SEXTA. CESIÓN Y SUBCONTRATACIÓN:",
            "EL CONTRATISTA no podrá ceder la ejecución del objeto del presente contrato sin autorización "
            "previa y escrita de EL CONTRATANTE. El incumplimiento de esta obligación facultará a EL "
            "CONTRATANTE para dar por terminado el presente contrato, sin que ello genere indemnización alguna "
            "a favor de EL CONTRATISTA.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> EL CONTRATISTA solo podrá subcontratar aquello que no implique la "
            "ejecución de la totalidad del objeto del presente contrato. En caso de que EL CONTRATANTE "
            "permitiera por escrito la celebración de subcontratos, se entenderá que ninguno de los "
            "subcontratistas ni de su personal podrá considerarse como empleado de EL CONTRATANTE, ni tendrá "
            "vínculo o responsabilidad laboral alguna con este.<br/><br/>"
            "<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATISTA se obliga a exigir al subcontratista el cumplimiento de "
            "todas las obligaciones a su propio cargo, expresadas a lo largo de este contrato.<br/><br/>",
        ),
        (
            "DÉCIMA SÉPTIMA. INCUMPLIMIENTO DEL CONTRATO:",
            "Para efectos del presente contrato se tendrá el siguiente procedimiento para la declaratoria de "
            "incumplimientos: 1. Cuando se presenten retardos superiores a tres (3) días en el cumplimiento de "
            "entregas parciales, o incumplimientos sobre especificaciones técnicas o de calidad pactadas en el "
            "contrato, o de cualquier otra obligación establecida en él, EL CONTRATANTE requerirá a EL "
            "CONTRATISTA para que, dentro de los tres (3) días siguientes al recibo del requerimiento en la "
            "dirección suministrada en el contrato, proceda a cumplir con las obligaciones que le corresponden. "
            "2. Cuando no sea satisfecho el requerimiento del numeral anterior, o se presenten por segunda vez "
            "retardos o incumplimientos en las obligaciones y/o especificaciones del contrato por parte de EL "
            "CONTRATISTA, se configurará un incumplimiento grave que facultará a EL CONTRATANTE, previo aviso "
            "por escrito a EL CONTRATISTA, para nombrar un tercero que ejecute parcial o totalmente las "
            "obligaciones contraídas, cuyo costo será asumido por EL CONTRATISTA incumplido, siendo la "
            "aseguradora garante de dicho costo. 3. Una vez configurado el incumplimiento grave, EL CONTRATANTE "
            "estará facultado para declarar la terminación anticipada y unilateral del contrato, mediante "
            "escrito remitido al correo electrónico de EL CONTRATISTA o por otro medio, enviándole la "
            "liquidación unilateral correspondiente, sin que se genere indemnización alguna a favor de EL "
            "CONTRATISTA. 4. Durante la liquidación unilateral del contrato, EL CONTRATANTE podrá aplicar los "
            "descuentos, deudas, daños y compensaciones correspondientes sobre las sumas que adeude a EL "
            "CONTRATISTA.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> El incumplimiento del contrato, aunque no dé lugar a su terminación, "
            "obligará a EL CONTRATISTA, en todo caso, al resarcimiento de los perjuicios que se generen a EL "
            "CONTRATANTE, quien podrá hacer efectivas las garantías existentes. La efectividad de las garantías "
            "no impedirá ni limitará, de ningún modo, el derecho de EL CONTRATANTE a exigir el pago de los "
            "daños y perjuicios que se le causen y que excedan el importe de aquellas.<br/><br/>",
        ),
        (
            "DÉCIMA OCTAVA. MULTAS:",
            "EL CONTRATANTE aplicará multas diarias de hasta el uno por ciento (1%) del valor total del "
            "contrato, hasta llegar a un monto máximo del diez por ciento (10%) del valor del contrato, en los "
            "siguientes eventos: 1. Incumplimiento de las obligaciones estipuladas en el contrato o en sus "
            "anexos, y de las obligaciones laborales a su cargo, conforme a lo establecido en el numeral "
            "primero de la cláusula anterior. 2. Incumplimiento del término para liquidar el contrato, o por no "
            "allegar los documentos requeridos para tal fin. 3. Incumplimiento de las normas de seguridad y "
            "salud en el trabajo, riesgos laborales, salud ocupacional y normas medioambientales frente a sus "
            "trabajadores.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> Las multas se causarán sin que sea necesario requerir a EL CONTRATISTA "
            "para constituirlo en mora. Se aplicará una multa diaria hasta que EL CONTRATISTA cese la conducta "
            "que dio origen a la multa. EL CONTRATISTA acepta que EL CONTRATANTE descuente el valor de las "
            "multas de las sumas que le adeude en virtud del presente contrato o de cualquier otro suscrito "
            "entre las partes. El pago de las multas aquí pactadas no indemniza los perjuicios sufridos por EL "
            "CONTRATANTE, ni limita en nada sus posibilidades de reclamación por los daños padecidos.<br/><br/>",
        ),
        (
            "DÉCIMA NOVENA. GARANTÍA:",
            f"En caso de que en la información general del presente contrato se solicite a EL CONTRATISTA "
            f"constituir pólizas a favor de EL CONTRATANTE (Cumplimiento: {warranties_cum}; Anticipo: "
            f"{warranties_ant}; Salarios: {warranties_amp_sal}; RCE: {warranties_rce}; Calidad: "
            f"{warranties_cal}; Otras: {warranties_other}). La Garantía de Responsabilidad Civil deberá tener "
            f"subamparos como: RC cruzada, Patronal, Vehículos propios y no propios, Contratistas y "
            f"subcontratistas, Daño emergente y lucro cesante.<br/><br/>"
            f"EL CONTRATISTA se compromete a: 3. Para la emisión de las pólizas el CONTRATISTA, a través de la "
            f"agencia Seguros BLIN SEGUROS LTDA, expedirá las pólizas bajo la mitigación de riesgos del "
            f"CONTRATANTE de Grandes Beneficiarios; el CONTRATISTA hará entrega de los siguientes documentos "
            f"requeridos para la expedición de las pólizas dentro de los tres (3) días hábiles siguientes "
            f"contados a partir de la suscripción del contrato.<br/><br/>"
            f"<b>4. Documentos requeridos para la expedición de las pólizas:</b> EL CONTRATISTA hará entrega de "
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
            "VIGÉSIMA. CLÁUSULA PENAL:",
            "EL CONTRATISTA pagará a EL CONTRATANTE, sin necesidad de requerimiento previo, una vez se haya "
            "configurado un incumplimiento de las obligaciones contraídas en virtud del presente contrato, una "
            "suma equivalente al veinte por ciento (20%) del valor total del mismo. La presente cláusula penal "
            "no tiene el carácter de estimación anticipada de perjuicios, ni su pago extingue las obligaciones "
            "contraídas por EL CONTRATISTA en virtud del presente contrato. En consecuencia, la estipulación y "
            "el pago de la pena dejan a salvo el derecho de EL CONTRATANTE de exigir, acumulativamente con "
            "ella, el cumplimiento o la resolución del contrato, en ambos casos con indemnización de "
            "perjuicios.<br/><br/>",
        ),
        (
            "VIGÉSIMA PRIMERA. NOTIFICACIONES:",
            f"Tanto EL CONTRATANTE (Dirección: {employer_address}) como EL CONTRATISTA (Dirección: "
            f"{contractor_address}, Correo electrónico: {contractor_email}) serán notificados oficialmente en "
            f"los datos suministrados en la información general del presente contrato.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Será responsabilidad de cada parte notificar oportunamente a la otra "
            f"cualquier cambio de dirección.<br/><br/>",
        ),
        (
            "VIGÉSIMA SEGUNDA. CONFIDENCIALIDAD:",
            "EL CONTRATISTA, en virtud de la suscripción del presente contrato, se compromete a ejecutar las "
            "tareas asignadas de acuerdo con los más altos estándares de confidencialidad, competencia ética e "
            "integridad profesional. Asimismo, se compromete a no revelar directa ni indirectamente a ninguna "
            "persona, ni durante la vigencia del contrato ni después de su terminación, ninguna información que "
            "hubiera obtenido durante la ejecución de este y que no sea de dominio público, salvo con el "
            "permiso explícito y por escrito de EL CONTRATANTE. EL CONTRATISTA deberá tratar los detalles del "
            "contrato como privados y confidenciales, salvo en la medida en que le sea necesario para cumplir "
            "sus obligaciones contractuales o para cumplir con las leyes aplicables, y no deberá publicar ni "
            "permitir que se publique o divulgue ningún detalle de los trabajos, documento técnico o "
            "conocimiento del ramo, sin el previo consentimiento de EL CONTRATANTE.<br/><br/>",
        ),
        (
            "VIGÉSIMA TERCERA. PROPIEDAD INTELECTUAL:",
            "Los derechos patrimoniales de autor o de propiedad industrial que genere EL CONTRATISTA en "
            "virtud del presente contrato se ceden en su totalidad a EL CONTRATANTE, de conformidad con el "
            "artículo 20 de la Ley 23 de 1982 (modificado por el artículo 28 de la Ley 1450 de 2011) y el "
            "artículo 10 de la Decisión Andina 351 de 1993.<br/><br/>",
        ),
        (
            "VIGÉSIMA CUARTA. ACTA DE LIQUIDACIÓN:",
            "De común acuerdo entre las partes, y una vez terminada la totalidad de la obra o del servicio "
            "prestado, se suscribirá un acta de liquidación definitiva del contrato, que deberá contener como "
            "mínimo: 1. El valor inicial y final del contrato. 2. La descripción del servicio prestado. 3. La "
            "constancia de entrega de las obras o trabajos realizados. 4. Cuando aplique, la constancia de "
            "entrega de los manuales, instrucciones, mantenimiento y fichas técnicas de los elementos, partes o "
            "equipos que hagan parte del bien suministrado o del servicio prestado. 5. La relación de las "
            "garantías y/o pólizas otorgadas con ocasión del contrato, y la entrega de las pólizas "
            "poscontractuales, según aplique. 6. Cualquier otra circunstancia relevante para la terminación del "
            "contrato. 7. La certificación de la interventoría o supervisión respecto del cumplimiento, por "
            "parte de EL CONTRATISTA, de las obligaciones adquiridas en virtud del presente contrato. 8. La "
            "constancia de las multas y sanciones impuestas a EL CONTRATISTA. 9. El paz y salvo del almacén de "
            "la obra por concepto de materiales, herramientas y equipos, diligenciado mediante memorando.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> En caso de que EL CONTRATISTA no comparezca a la liquidación del "
            "contrato, o no desee suscribirla, EL CONTRATANTE estará facultado para liquidarla unilateralmente "
            "y comunicarla a EL CONTRATISTA a través de su correo electrónico o de otro medio de "
            "notificación.<br/><br/>",
        ),
        (
            "VIGÉSIMA QUINTA. ANEXOS:",
            f"Forman parte integral del presente contrato, como anexos, los siguientes documentos: 1. "
            f"Fotocopia de la cédula del representante legal de EL CONTRATISTA. 2. Fotocopia del certificado de "
            f"existencia y representación legal de EL CONTRATISTA. 3. Copia del RUT de EL CONTRATISTA. 4. "
            f"Propuesta económica o cotización ({offer}). 5. Las garantías y pólizas exigidas.<br/><br/>",
        ),
        (
            "VIGÉSIMA SEXTA. REFORMAS AL CONTRATO:",
            "Toda adición o modificación al presente contrato deberá hacerse por escrito y estar firmada por "
            "EL CONTRATISTA y EL CONTRATANTE, requisito sin el cual no producirá efecto alguno. La adición o "
            "modificación se agregará al contrato original y formará parte integral del mismo.<br/><br/>",
        ),
        (
            "VIGÉSIMA SÉPTIMA. NEGOCIOS LÍCITOS:",
            "Las partes y sus representantes legales dejan expresa constancia de que se dedican a negocios "
            "lícitos, y de que, a la fecha, ni sus nombres ni los de sus socios o administradores figuran en la "
            "lista de Nacionales Especialmente Designados (Lista OFAC), mejor conocida como la Lista Clinton, "
            "publicada por el Departamento de Estado de los Estados Unidos, comprometiéndose a mantener esta "
            "misma condición durante toda la vigencia del presente contrato y de sus prórrogas. Será causal de "
            "terminación inmediata de este contrato el hecho de que alguna de las partes, sus socios o "
            "representantes, dejen de cumplir con el compromiso aquí referido, en todo o en parte; la parte que "
            "incumpla lo establecido en esta cláusula no tendrá derecho a que se le reconozca indemnización "
            "alguna por la terminación del contrato. EL CONTRATISTA se obliga a responder frente a EL "
            "CONTRATANTE por todos los perjuicios que se llegaren a causar como consecuencia de esta "
            "afirmación.<br/><br/>"
            "<b>PARÁGRAFO PRIMERO:</b> Para todos los efectos, se entiende por «lavado de activos» el conjunto "
            "de procedimientos usados para cambiar la identidad de dinero obtenido ilegalmente, con el fin de "
            "aparentar que proviene de fuentes legítimas. Estos procedimientos incluyen disimular la "
            "procedencia y la propiedad real de los fondos.<br/><br/>",
        ),
        (
            "VIGÉSIMA OCTAVA. MÉRITO EJECUTIVO:",
            "El presente contrato prestará mérito ejecutivo para cualquiera de las partes, por contener "
            "obligaciones claras, expresas y exigibles, sin que sea necesario, para su exigibilidad, el "
            "requerimiento previo o la constitución en mora.<br/><br/>",
        ),
        (
            "VIGÉSIMA NOVENA. INVALIDEZ DE ACUERDOS ANTERIORES:",
            "Las partes manifiestan que no reconocerán validez a estipulaciones anteriores, verbales o "
            "escritas, relacionadas con el presente contrato, por cuanto en este se consigna el acuerdo "
            "completo y total entre ellas. En consecuencia, acuerdan dejar sin efecto cualquier otro contrato "
            "verbal o escrito celebrado con anterioridad entre EL CONTRATANTE y EL CONTRATISTA.<br/><br/>",
        ),
        (
            "TRIGÉSIMA. LEGISLACIÓN APLICABLE Y DOMICILIO:",
            "Este contrato se regirá e interpretará de conformidad con las leyes de la República de Colombia, "
            "y tendrá como domicilio contractual el municipio de Rionegro, Antioquia.<br/><br/>",
        ),
    ]

    for titulo, texto in clausulas:
        draw_clause(c, cursor, titulo, texto, styles, doc_ref)

    texto_final_constancia = (
        "Para constancia, se firma en el municipio de Rionegro, Antioquia, en dos (2) ejemplares del mismo "
        "tenor literal, destinados a las partes."
    )
    draw_paragraph(c, cursor, texto_final_constancia, styles["clause_body"], doc_ref)

    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 2.15 * inch,
                "role": "FIRMA DEL CONTRATANTE",
                "lines": [
                    datos.get("employer_name", ""),
                    f"Rep. Legal: {datos.get('legal_representative', '')}",
                    f"C.C. No.: {datos.get('legal_representative_id', '')}",
                ],
            },
            {
                "x_center": page_width - 2.15 * inch,
                "role": "FIRMA DEL CONTRATISTA",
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
    print(f"PDF de Contrato de Obra generado exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo = {
        "contract_number": "OC-2024-001", "contract_date": "17/05/2024",
        "employer_name": "INGETECH S.A.S.", "employer_nit": "900.123.456-7",
        "legal_representative": "Carlos Pérez", "legal_representative_id": "12345678",
        "employer_address": "Calle Falsa 123, Medellín",
        "contractor_name": "Construcciones ABC Ltda.", "contractor_id": "800.789.012-3",
        "legal_representative_contractor": "Ana López", "legal_representative_contractor_id": "87654321",
        "contractor_address": "Carrera Real 45, Rionegro", "contractor_phone": "3001234567",
        "contractor_email": "contacto@construabc.com",
        "contract_object": "Construcción de bodega de almacenamiento de 500 m2 según planos y especificaciones técnicas.",
        "project_name": "Bodega Principal INGETECH", "project_city": "Rionegro, Antioquia",
        "value": "250000000",
        "payment_frequency": "Anticipo del 30% y pagos mensuales contra actas de avance.",
        "contract_time": "Noventa (90) días calendario.",
        "start_date": "01/06/2024",
        "end_date": "30/08/2024",
        "warranties_cum": "Póliza de Cumplimiento por el 20% del valor del contrato, vigencia igual al plazo del contrato y 6 meses más.",
        "warranties_ant": "Póliza de Buen Manejo y Correcta Inversión del Anticipo por el 100% del valor del anticipo.",
        "warranties_amp_sal": "Póliza de Pago de Salarios y Prestaciones Sociales por el 10% del valor del contrato.",
        "warranties_rce": "Póliza de Responsabilidad Civil Extracontractual por $500.000.000.",
        "warranties_cal": "Póliza de Calidad del Servicio por el 20% del valor del contrato, vigencia 2 años.",
        "warranties_other": "No aplica.",
        "advance_value": "75000000",
        "offer": "Propuesta No. 125-2024 del 10/05/2024.",
        "special_observations": "El contratista deberá seguir los lineamientos de seguridad industrial de INGETECH.",
    }
    generar_pdf_obra(datos_ejemplo)
