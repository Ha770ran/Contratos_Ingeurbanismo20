# Importaciones necesarias de ReportLab y otras utilidades
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
import os
from datetime import datetime

def generar_pdf_obra(datos):
    """
    Genera un archivo PDF para un contrato de obra civil.

    Args:
        datos (dict): Un diccionario que contiene las 30 variables del contrato.
    """
    # Define el directorio de salida para los PDFs
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True) # Crea el directorio si no existe

    # Define el nombre del archivo PDF
    nombre_archivo = f"Contrato_Obra_{datos.get('contract_number', 'SNC')}.pdf" # SNC = Sin Número de Contrato
    filepath = os.path.join(output_dir, nombre_archivo)

    # Crea el objeto canvas para dibujar el PDF
    c = canvas.Canvas(filepath, pagesize=letter)
    
    # Inicializa el número de página
    page_number = 1

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---

    # Título centrado
    title = "CONTRATO OBRA CIVIL"
    c.setFont("Helvetica-Bold", 16)
    title_y = 750  # Posición Y del título (desde abajo)
    c.drawCentredString(letter[0] / 2.0, title_y, title.upper())

    # Espacio entre el título y la tabla
    space_between_title_and_table = 10
    table_start_y = title_y - space_between_title_and_table - 20 # Ajuste para el alto del título

    # Obtener estilos de párrafo
    styles = getSampleStyleSheet()
    
    # Estilo para el cuerpo del texto en la tabla (celdas de valor)
    # Asegura que el texto se ajuste dentro de las celdas si es largo
    cell_style_value = ParagraphStyle(
        'CellValue',
        parent=styles['BodyText'],
        wordWrap='CJK', # Permite el ajuste de línea para texto largo
        fontSize=9,
        leading=11
    )
    # Estilo para las etiquetas en la tabla (celdas de etiqueta)
    cell_style_label = ParagraphStyle(
        'CellLabel',
        parent=styles['BodyText'],
        fontSize=9,
        leading=11,
        fontName='Helvetica-Bold'
    )

    # Datos del contrato extraídos del diccionario 'datos'
    # Se usan valores por defecto "" si la clave no existe
    data_for_table = [
        [Paragraph("Número de Contrato:", cell_style_label), Paragraph(datos.get("contract_number", ""), cell_style_value)],
        [Paragraph("Fecha del Contrato:", cell_style_label), Paragraph(datos.get("contract_date", ""), cell_style_value)],
        [Paragraph("Nombre del Contratante:", cell_style_label), Paragraph(datos.get("employer_name", ""), cell_style_value)],
        [Paragraph("Contratante NIT:", cell_style_label), Paragraph(datos.get("employer_nit", ""), cell_style_value)],
        [Paragraph("Nombre Rep. Legal Contratante:", cell_style_label), Paragraph(datos.get("legal_representative", ""), cell_style_value)],
        [Paragraph("Rep. Legal Contratante No. C.C.:", cell_style_label), Paragraph(datos.get("legal_representative_id", ""), cell_style_value)],
        [Paragraph("Dirección del Contratante:", cell_style_label), Paragraph(datos.get("employer_address", ""), cell_style_value)],
        [Paragraph("Nombre del Contratista:", cell_style_label), Paragraph(datos.get("contractor_name", ""), cell_style_value)],
        [Paragraph("NIT del Contratista:", cell_style_label), Paragraph(datos.get("contractor_id", ""), cell_style_value)],
        [Paragraph("Rep. Legal del Contratista:", cell_style_label), Paragraph(datos.get("legal_representative_contractor", ""), cell_style_value)],
        [Paragraph("Rep. Legal Contratista No. C.C.:", cell_style_label), Paragraph(datos.get("legal_representative_contractor_id", ""), cell_style_value)],
        [Paragraph("Dirección del Contratista:", cell_style_label), Paragraph(datos.get("contractor_address", ""), cell_style_value)],
        [Paragraph("Teléfono del Contratista:", cell_style_label), Paragraph(datos.get("contractor_phone", ""), cell_style_value)],
        [Paragraph("Email del Contratista:", cell_style_label), Paragraph(datos.get("contractor_email", ""), cell_style_value)],
        [Paragraph("Objeto del Contrato:", cell_style_label), Paragraph(datos.get("contract_object", ""), cell_style_value)],
        [Paragraph("Nombre del Proyecto:", cell_style_label), Paragraph(datos.get("project_name", ""), cell_style_value)],
        [Paragraph("Ciudad del Proyecto:", cell_style_label), Paragraph(datos.get("project_city", ""), cell_style_value)],
        [Paragraph("Valor del Contrato:", cell_style_label), Paragraph(datos.get("value", ""), cell_style_value)],
        [Paragraph("Frecuencia de Pago:", cell_style_label), Paragraph(datos.get("payment_frequency", ""), cell_style_value)],
        [Paragraph("Duración del Contrato:", cell_style_label), Paragraph(datos.get("contract_time", ""), cell_style_value)],
        [Paragraph("Póliza Cumplimiento:", cell_style_label), Paragraph(datos.get("warranties_cum", ""), cell_style_value)],
        [Paragraph("Póliza Anticipo:", cell_style_label), Paragraph(datos.get("warranties_ant", ""), cell_style_value)],
        [Paragraph("Amparo, salario y prest. soc.:", cell_style_label), Paragraph(datos.get("warranties_amp_sal", ""), cell_style_value)],
        [Paragraph("Póliza RCE:", cell_style_label), Paragraph(datos.get("warranties_rce", ""), cell_style_value)],
        [Paragraph("Póliza calidad y correcto fun.:", cell_style_label), Paragraph(datos.get("warranties_cal", ""), cell_style_value)],
        [Paragraph("Otra Póliza:", cell_style_label), Paragraph(datos.get("warranties_other", ""), cell_style_value)],
        [Paragraph("Valor del Anticipo:", cell_style_label), Paragraph(datos.get("advance_value", ""), cell_style_value)],
        [Paragraph("Oferta:", cell_style_label), Paragraph(datos.get("offer", ""), cell_style_value)],
        [Paragraph("Observaciones Especiales:", cell_style_label), Paragraph(datos.get("special_observations", ""), cell_style_value)],
    ]

    # Crear la tabla con los datos
    table = Table(data_for_table, colWidths=[2.6 * inch, 4.4 * inch]) # Ancho de columnas ajustado

    # Estilo de la tabla
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#4A90E2")), # Azul corporativo para encabezado de tabla (si lo hubiera)
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke), # No aplica directamente a Paragraphs
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'), # Solo para la primera columna (etiquetas)
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F5F5F5")), # Fondo gris claro para filas
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        # Alternar color de fondo para filas (efecto "cebra")
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.HexColor("#FFFFFF"), colors.HexColor("#F0F0F0")])
    ])
    table.setStyle(style)

    # Calcular ancho y alto de la tabla
    table_width, table_height = table.wrapOn(c, letter[0] - 2 * inch, letter[1]) # Ajustar al ancho disponible

    # Calcular posición X, Y para centrar la tabla
    x_position = (letter[0] - table_width) / 2
    y_position = table_start_y - table_height

    # Dibujar la tabla en el PDF
    table.drawOn(c, x_position, y_position)

    # --- PÁRRAFO INTRODUCTORIO DESPUÉS DE LA TABLA ---
    paragraph_y_position = y_position - 25 # Espacio después de la tabla

    # Estilo para párrafos de cláusulas (justificado)
    clausula_style = ParagraphStyle(
        'Clausula',
        parent=styles['BodyText'],
        alignment=TA_JUSTIFY,
        fontSize=9,
        leading=11, # Interlineado
        spaceBefore=5,
        spaceAfter=5,
        leftIndent=0, # Sin sangría izquierda adicional para el párrafo completo
        rightIndent=0
    )
    
    # Estilo para títulos de cláusulas (Negrita)
    clausula_title_style = ParagraphStyle(
        'ClausulaTitle',
        parent=clausula_style,
        fontName='Helvetica-Bold',
        spaceBefore=10, # Más espacio antes del título de una cláusula
        fontSize=10,
    )
    
    # Texto del párrafo introductorio
    intro_text = (
        "Las partes identificadas en el presente contrato deciden libre y voluntariamente pactar" ""
        "y cumplir las siguientes cláusulas que se regirán por las normas civiles y comerciales colombianas."
    )
    paragraph_intro = Paragraph(intro_text, clausula_style)
    
    # Dibujar el párrafo introductorio
    # Usar wrap para manejar el alto y luego dibujar
    w_intro, h_intro = paragraph_intro.wrapOn(c, letter[0] - 2 * inch, letter[1]) # Ancho disponible (márgenes de 1 pulgada)
    current_y_position = paragraph_y_position - h_intro
    paragraph_intro.drawOn(c, 1 * inch, current_y_position)


    # Función para añadir número de página
    def add_page_number(canvas_obj, pg_num):
        canvas_obj.setFont("Helvetica", 9)
        canvas_obj.drawRightString(letter[0] - 0.75 * inch, 0.75 * inch, f"Página {pg_num}")

    add_page_number(c, page_number)
    c.showPage()
    page_number += 1
    current_y_position = letter[1] - 1 * inch # Reiniciar Y para nueva página (margen superior de 1 pulgada)

    # --- FUNCIÓN AUXILIAR PARA AÑADIR PÁRRAFOS Y MANEJAR SALTOS DE PÁGINA ---
    def draw_paragraph_with_pagination(canvas, text, style, y_start, pg_num_ref):
        nonlocal current_y_position # Permite modificar la variable externa
        nonlocal page_number
        
        p = Paragraph(text, style)
        p_width, p_height = p.wrapOn(canvas, letter[0] - 2 * inch, letter[1]) # Ancho disponible

        if current_y_position - p_height < 1 * inch: # Si no cabe (margen inferior de 1 pulgada)
            add_page_number(canvas, page_number)
            canvas.showPage()
            page_number += 1
            current_y_position = letter[1] - 1 * inch # Reiniciar Y para nueva página
        
        current_y_position -= p_height
        p.drawOn(canvas, 1 * inch, current_y_position)
        return current_y_position


    # --- CLÁUSULAS DEL CONTRATO (TEXTO LARGO) ---
    # Los textos de las cláusulas se toman de tu app7.py
    # Se usarán las variables de 'datos' donde sea necesario dentro de las cláusulas.

    # CLÁUSULA PRIMERA
    clausula_1_titulo = "PRIMERA. OBJETO DEL CONTRATO:"
    clausula_1_texto = (
        f"EL CONTRATISTA se obliga para con EL CONTRATANTE a desarrollar "
        f"de forma correcta, utilizando toda su pericia, siendo diligente y entregando su mayor esfuerzo "
        f"para ejecutar la obra civil y demás actividades relacionadas con el objeto contractual '{datos.get('contract_object', '[Objeto no especificado]')}' para el "
        f"proyecto denominado '{datos.get('project_name', '[Proyecto no especificado]')}' ubicado en '{datos.get('project_city', '[Ciudad no especificada]')}'.<br/><br/>"
        f"<b>PARÁGRAFO PRIMERO:</b> Las actividades y costos extras o adicionales serán autorizadas por el "
        f"CONTRATANTE y serán cobradas conforme los precios pactados previamente. En caso contrario el "
        f"CONTRATISTA no tendrá derecho a facturarlas o reclamarlas.<br/><br/>"
        f"<b>PARÁGRAFO SEGUNDO:</b> El CONTRATISTA suministrará todos los materiales, herramientas y elementos "
        f"necesarios para la ejecución de este contrato.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_1_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_1_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA SEGUNDA
    clausula_2_titulo = "SEGUNDA. DURACIÓN DEL CONTRATO:"
    clausula_2_texto = (
        f"El plazo de ejecución del contrato es el establecido en la información "
        f"general del presente documento ({datos.get('contract_time', '[Duración no especificada]')}), dando inicio en la fecha establecida ({datos.get('contract_date', '[Fecha no especificada]')}) o mediante orden de inicio emitida por "
        f"escrito por el contratante al contratista.<br/><br/>"
        f"<b>PARÁGRAFO PRIMERO:</b> En este período el CONTRATISTA se obliga a la ejecución completa del objeto del "
        f"contrato a entera satisfacción de EL CONTRATANTE, pudiéndose prorrogar por mutuo acuerdo por escrito entre "
        f"las partes, detallando el motivo de dicha prorroga.<br/><br/>"
        f"<b>PARÁGRAFO SEGUNDO:</b> Podrá suspenderse temporalmente la ejecución del contrato por circunstancias de "
        f"fuerza mayor, caso fortuito de acuerdo a lo estipulado por la ley en estas materias, o por acuerdo de las partes; "
        f"el tiempo de suspensión no se computará en el plazo del contrato. Cuando la obra deba suspenderse, se informará "
        f"por parte del contratante al contratista por escrito, indicando la fecha de inicio y su terminación. En caso que "
        f"se deba reiniciar labores antes de la fecha de terminación de la suspensión, el contratante debe informarle al "
        f"contratista por escrito con 2 días hábiles de anticipación. El CONTRATISTA se compromete a mantener vigentes las "
        f"pólizas durante el tiempo que dure la suspensión del contrato, de no hacerlo, incurre en incumplimiento grave.<br/><br/>"
        f"<b>PARÁGRAFO TERCERO:</b> Toda modificación en plazo, precio o demás cambios debe ser informada por el CONTRATISTA "
        f"a la compañía de seguros, respondiendo por las vigencias y actualización de las pólizas del contrato, de no hacerlo, "
        f"incurre en incumplimiento grave.<br/><br/>"

    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_2_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_2_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA TERCERA
    clausula_3_titulo = "TERCERA. VALOR Y FORMA DE PAGO:"
    clausula_3_texto = (
        f"El valor estimado del contrato corresponde a la suma de {datos.get('value', '[Valor no especificado]')}, incluido IVA y demás impuestos que se causen para el desarrollo del presente contrato. La "
        f"forma de pago será efectuada de acuerdo con lo establecido en la información general del presente documento ({datos.get('payment_frequency', '[Frecuencia de pago no especificada]')}), donde se tendrán "
        f"en cuenta las siguientes condiciones que se presenten. 1): En caso que se halle pactado anticipo por valor de {datos.get('advance_value', '[Valor de anticipo no especificado]')}, el contratante podrá entregar "
        f"el mismo al contratista máximo hasta el valor del porcentaje pactado, previa presentación de las polizas exigidas en el contrato "
        f"y visto bueno del contratante. En caso que en el presente contrato no se pacte entrega de anticipo mencionado en el informe "
        f"general del presente documento, no se aplicara este numeral. 2): En caso que se halle pactado pago o desembolsos periódicos, de "
        f"forma quincenal o mensual u otro tiempo, el contratante podrá pagar al contratista previo visto bueno de la factura y presentación "
        f"de polizas exigidas en el contrato. En caso que en el presente contrato se presentara anticipo, el contratante amortizara el "
        f"anticipo sobre la factura del contratista de forma completa o porcentualmente hasta completar el 100% del anticipo, según decida "
        f"el contratante. En caso que en el presente contrato no se pacte pagos o desembolsos periódicos mencionado en el informe general "
        f"del presente documento, no se aplicará este numeral. 3): En caso que se halle pactado un único pago o desembolso al finalizar la "
        f"obra o contraentrega del trabajo realizado, el contratante pagara al contratista al finalizar la obra previo bueno del "
        f"contratante y presentación de pólizas exigidas en el contrato. En caso que en el presente contrato se presentará anticipo, el "
        f"contratante amortizará el anticipo sobre la factura del contratista de forma completa hasta completar el 100% del anticipo. "
        f"En caso que en el presente contrato no se pacte único pago o desembolso al finalizar la obra o contraentrega al trabajo "
        f"realizado mencionado en el informe general del presente documento, no se aplicará este numeral.<br/><br/>"
        f"<b>PARÁGRAFO PRIMERO:</b> Para emitir los pagos anteriores, el contratista debe aportar las facturas o cuentas de cobro de dichas "
        f"actividades y valores al área contable de la compañía, de acuerdo con las siguientes condiciones: 1.: Identificar el número de "
        f"contrato en la factura o cuenta de cobro. 2.: Concepto de la actividad realizada. 3.: Fecha de la factura o cuenta de cobro."
        f"4.: Cumplir con los artículos 621 del Código de Comercio y los artículos 617, 618 del Estatuto Tributario. 5.: La factura o cuenta "
        f"de cobro debe contar con visto bueno por escrito del contratante. 6.: Al momento de presentar la factura o cuenta de cobro, el "
        f"contrato debe estar firmado, con pólizas emitidas de forma correcta, en caso de haberse requerido, y habiendo cumplido las "
        f"exigencias de documentación del contrato. 7.: El contratista debe anexar junto a la factura o cuenta de cobro copia constancia "
        f"de paz y salvo de sus trabajadores respecto al pago de salarios y demás prestaciones sociales, incluyendo, salud, pensión y arl.<br/><br/>"
        f"<b>PARÁGRAFO SEGUNDO:</b> El contratante de acuerdo al contrato y los términos de ley tiene la facultad de rechazar o no aceptar "
        f"la factura o cuenta de cobro, cuando se presenten inconsistencias a las condiciones exigidas, sin que ello represente sobre el "
        f"contratista mayores intereses, valores o conflictos.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_3_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_3_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA CUARTA
    clausula_4_titulo = "CUARTA. OBLIGACIONES DEL CONTRATISTA:"
    clausula_4_texto = (
        "Serán obligaciones especiales a cargo del contratista: 1. Ejecutar el objeto del presente "
        "contrato de acuerdo con su conocimiento, pericia, diligencia, idoneidad, eficacia, responsabilidad y plazos previamente convenidos. "
        "2. Ejecutar bajo su responsabilidad técnica y administrativa el objeto de este contrato. 3. La entrega de la obra civil "
        "completamente ejecutada cuando finalice el tiempo pactado. 4. Contratar por su cuenta el personal idóneo que se requiera, en número y condiciones que garanticen la oportuna "
        "y correcta ejecución de los trabajos. 5.: Ejercer personalmente la vigilancia administrativa "
        "del servicio objeto del contrato, así como del personal empleado o subcontratado para la ejecución de los trabajos objeto del "
        "presente contrato. 6.: El CONTRATISTA mantendrá indemne al CONTRATANTE de cualquier reclamación que presente un trabajador suyo, y "
        "autoriza al CONTRATANTE a descontar de los saldos o de sus valores retenidos, cualquier pago que deba hacer en consideración a las "
        "reclamaciones laborales que hagan sus trabajadores. 7.: Pagar a su costa todos los salarios, prestaciones sociales, aportes al ISS, "
        "ICBF, SENA, Caja de Compensación Familiar, FIC, indemnizaciones que se causen a favor de los trabajadores a su cargo. 8.: En caso que "
        "se soliciten, entregar a satisfacción del CONTRATANTE las pólizas exigidas en el contrato, las que deben ser aceptadas por el "
        "CONTRATANTE previo inicio de la labor. 9.: A responder ante terceros por los daños comprobados que ocasione el personal a su cargo."
        "10.: A cumplir con todas las obligaciones de carácter tributario que se desprenden de la naturaleza del contrato. 11.: A informar "
        "pronta y oportunamente a EL CONTRATANTE de cualquier hecho o circunstancia anormal que observe, con el fin de evitar perjuicios, para"
        "lo cual deberá presentar un informe detallado por escrito. 12.: Entregar los manuales de funcionamiento o mantenimiento para el usuario "
        "de la propiedad, fichas técnicas de los elementos, partes, equipos que hacen parte del desarrollo de la obra civil ejecutada. "
        "13.: Otorgar garantía de calidad, idoneidad y buen funcionamiento de los bienes o productos utilizados en la obra y garantía de "
        "estabilidad de la misma, si corresponde conforme a la naturaleza del contrato, en los términos indicados y prescritos en el artículo"
        "2060 del Código Civil. 14.: En caso que se presente, invertir correctamente y/o garantizar el buen manejo del anticipo. 15. A atender "
        "las reclamaciones que le haga EL CONTRATANTE en un termino mayor de 2 dias habiles respecto al presente contrato 16.: A cumplir con "
        "todas las obligaciones laborales, y parafiscales de sus propios trabajadores."
        "17.: En cumplir con toda la normatividad colombiana relacionada con la seguridad y salud en el trabajo, y en atender los requerimientos "
        "y recomendaciones que le brinde el contratante respecto a este tema. 18.: A liquidar el Contrato en el tiempo debido. 19.: Dar "
        "cumplimiento a todas las normas legales, convencionales y reglamentarias, teniendo en cuenta que sus relaciones laborales se rigen por "
        "lo dispuesto en el código sustantivo de trabajo y en las demás disposiciones concordantes y complementarias, siendo a cargo exclusivo "
        "del CONTRATISTA todos los gastos, costos, salarios, prestaciones sociales, indemnización derivados de la contratación de personal "
        "requerido para el objeto del presente contrato. Para la totalidad del personal idóneo requerido, el CONTRATISTA debe asumir, para todo "
        "efecto legal la calidad jurídica de patrono o empleador de dicho personal. 20.: Cumplir con todas las obligaciones que se desprenden de "
        "la naturaleza del presente contrato, así como todas las normas y disposiciones de las leyes o reglamentos vigentes, respecto de la "
        "ejecución del proyecto. 21.: Garantizar la calidad de la mano de obra contratada, haciéndose responsable de los daños que se presenten, "
        "en todos aquellos casos en que la causa de los deterioros se determine como consecuencia de mala elaboración de los procesos de "
        "instalación. 22.: El CONTRATISTA será responsable de su equipo y material que tenga en la obra; el CONTRATISTA debe tener las pólizas "
        "necesarias para asegurar contra todo riesgo, por lo tanto, el CONTRATANTE no será responsable por las pérdidas o deterioros de los "
        "equipos y materiales del contratante, salvo dolo o culpa grave del contratante. 23. Actuar siempre en buena fe. 24. Las demás "
        "obligaciones determinadas por la ley.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_4_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_4_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA QUINTA
    clausula_5_titulo = "QUINTA. OBLIGACIONES DEL CONTRATANTE:"
    clausula_5_texto = (
        "Son obligaciones especiales del CONTRATANTE:"
        " a): Suministrar a tiempo toda la información que EL CONTRATISTA requiera para el normal desarrollo de su trabajo. b): Definir y resolver todos "
        "los problemas que se presenten dentro de la obra en relación al objeto del contrato. c): Cumplir con todas las obligaciones que le impone el "
        "presente contrato, en especial atender el pago oportuno por concepto de obra ejecutada. d): Las demás obligaciones determinadas por la ley.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_5_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_5_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA SEXTA
    clausula_6_titulo = "SEXTA. RETENCIONES:"
    clausula_6_texto = (
        "El CONTRATISTA autoriza al CONTRATANTE a retener el 10% del valor del contrato que será aplicado en las facturas "
        "o cuentas de cobro presentadas por el CONTRATISTA. El CONTRATANTE podrá disponer del retenido por la ocurrencia de uno de los siguientes "
        "eventos: 1) Cuando EL CONTRATISTA no cumpla con su objeto contractual y condiciones del contrato, por hechos imputables al contratista. "
        "2) Cuando EL CONTRATISTA o sus dependientes hayan causado un daño o perjuicio al CONTRATANTE por hechos imputable al contratista. 3) Cuando "
        "EL CONTRATISTA no haya suscrito las pólizas requeridas en el presente contrato. 4). Cuando por Ley deba hacerse Retención.<br/><br/>"
        "<b>PARÁGRAFO PRIMERO:</b> Igualmente las autorizaciones de retención serán hasta por las sumas que llegue a adeudar EL CONTRATISTA a sus dependientes, "
        "cuantía de las pólizas, monto de los perjuicios graves causados, valor de las herramientas o retención en la fuente según el caso.<br/><br/>"
        "<b>PARÁGRAFO SEGUNDO:</b> El contratante devolverá el dinero retenido al contratista cuando, el contrato termine, se reciba a satisfacción del "
        "contratante por escrito la labor ejecutada y se haya liquidado sin problema alguno. La devolución del retenido no causa intereses.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_6_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_6_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA SÉPTIMA
    clausula_7_titulo = "SÉPTIMA. TERMINACIÓN DEL CONTRATO:"
    clausula_7_texto = (
        "El presente contrato terminará, además, por cualquiera de las siguientes causas:<br/>"
        "1.: Por las causales legales.<br/>"
        "2.: Por mutuo acuerdo de las partes, el cual deberá constar por escrito.<br/>"
        "3.: Por resolución o terminación, según el caso, sin perjuicio de la responsabilidad e indemnización de perjuicios a que haya lugar, según "
        "las reglas generales y las especiales.<br/>"
        "4.: Por decisión unilateral del contratante, previa notificación al contratista por escrito con 3 días hábiles de anticipación, donde se "
        "pagará lo realmente ejecutado hasta la fecha.<br/>"
        "5.: Por el vencimiento del plazo, que es la preclusión de la oportunidad expresa o tácita para su respectiva ejecución a menos que las "
        "partes acuerden continuar con la ejecución.<br/>"
        "6.: Por la inejecución, ejecución tardía, defectuosa o por el incumplimiento por cualquiera de las partes de las obligaciones contraídas "
        "en el presente contrato, sin perjuicio de la responsabilidad e indemnización de perjuicios a que haya lugar, según las reglas generales y "
        "las especiales.<br/>"
        "7.: Por la cesación de pagos, concurso de acreedores, insolvencia o embargos judiciales de cualquiera de las partes que afecten el cumplimiento "
        "de las obligaciones adquiridas en los términos del presente contrato, sin perjuicio de la responsabilidad e indemnización de perjuicios a que "
        "haya lugar, según las reglas generales y las especiales.<br/>"
        "8.: Cuando el CONTRATISTA, sea incluido en listas restrictivas, tales como lista OFAC, lista Clinton, SANGRILAFT o de similar naturaleza.<br/>"
        "9.: Por la cesión del presente contrato que hiciere EL CONTRATISTA a cualquier otra persona sin la autorización escrita de EL CONTRATANTE.<br/>"
        "10.: Cuando EL CONTRATISTA rehúse a suscribir las garantías o polizas exigidas.<br/>"
        "11.: Por fuerza mayor o caso fortuito que impida el cumplimiento del contrato.<br/>"
        "12.: Por la evasión por parte de EL CONTRATISTA, durante la ejecución del contrato, del pago total o parcial de los aportes a los Sistemas "
        "de Seguridad Social en Salud, Pensiones y FIC.<br/>"
        "13.: Las demás que determine la Ley.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_7_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_7_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA OCTAVA
    clausula_8_titulo = "OCTAVA. SUPERVISIÓN DEL CONTRATO:"
    clausula_8_texto = (
        "EL CONTRATANTE, sus representantes o delegados para el efecto, supervisarán la ejecución del servicio "
        "encargado, y podrá formular las observaciones del caso con el fin de ser analizadas conjuntamente con EL CONTRATISTA y efectuar por parte de "
        "éste las modificaciones o correcciones a que hubiera lugar.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_8_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_8_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA NOVENA
    clausula_9_titulo = "NOVENA. CALIDAD Y ESTATUTO DEL CONSUMIDOR:"
    clausula_9_texto = (
        "El CONTRATISTA se compromete, en virtud del presente contrato, a dar cumplimiento al presente "
        "contrato con estricta observancia de las disposiciones de la ley 1480 de 2011 – Estatuto del Consumidor a favor del consumidor final y/o "
        "propiedad horizontal, a garantizar las condiciones de estabilidad, calidad e idoneidad del suministro e instalación y los materiales que se "
        "adquieran para incorporarlos en el proyecto, contar con una política de garantías y asumir cualquier responsabilidad ante la autoridad competente, "
        "como consecuencia de incumplimiento, requerimiento o reclamo.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_9_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_9_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA
    clausula_10_titulo = "DÉCIMA. ENTREGA Y RECIBO DE LAS OBRAS:"
    clausula_10_texto = (
        "A más tardar los últimos cinco día del plazo de ejecución estipulado en el presente contrato, EL "
        "CONTRATISTA deberá tener debidamente terminada y aprobada a satisfacción de EL CONTRATANTE, la totalidad del objeto contratado, completamente "
        "listo para iniciar su servicio u operación, limpia de escombros, materiales sobrantes, formaletas, etc.; en caso que no se cumpla, se ordenara "
        "al contratista atender los daños y perjuicios que se generen. Los recibos parciales o pagos que EL CONTRATANTE haga de parte del objeto del "
        "presente contrato, no implican aceptación final por parte de ella de la obra contratada, ya que la obligación de EL CONTRATISTA es la de entregar "
        "dicha obra en su totalidad. A pesar de la entrega, la responsabilidad de EL CONTRATISTA subsistirá por el tiempo que señala la cláusula sobre "
        "garantías y pólizas.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_10_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_10_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA PRIMERA
    clausula_11_titulo = "DÉCIMA PRIMERA. DEVOLUCIONES:"
    clausula_11_texto = (
        "El CONTRATANTE y/o la interventoría, en el caso que aplique, podrán rechazar los recibos parciales y final "
        "de la obra ejecutada y no autorizar el correspondiente pago, si las obras no se ajustan a las especificaciones suministradas. En tales eventos, "
        "deberá el CONTRATISTA efectuar las correcciones pertinentes, dentro de los diez (10) días siguientes a la observación.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_11_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_11_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA SEGUNDA
    clausula_12_titulo = "DÉCIMA SEGUNDA. INDEPENDENCIA LABORAL:"
    clausula_12_texto = (
        "El presente contrato no genera dependencia laboral entre EL CONTRATISTA y EL CONTRATANTE, "
        "situación que exime a EL CONTRATANTE de cualquier responsabilidad presente y futura con relación al pago de salarios, prestaciones, "
        "indemnizaciones y demás que puedan generar relación laboral entre EL CONTRATISTA y el personal que él contrate para realizar todas las obras. "
        "De presentarse alguna reclamación de carácter laboral, EL CONTRATISTA saldrá al saneamiento y responderá por la totalidad de la reclamación.<br/><br/>"
        "<b>PARÁGRAFO PRIMERO:</b> EL CONTRATISTA se obliga a tener a su personal debidamente afiliado a alguna E.P.S., y fondo de pensiones y cesantías. "
        "Será por su cuenta el cumplimiento de todas las obligaciones por concepto de salarios y prestaciones sociales con fundamento en las normas legales "
        "vigentes, así como las prestaciones extra legales que tenga establecidas o establezca con sus trabajadores en pactos o convenciones colectivas.<br/><br/>"
        "<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATISTA suministrará a sus trabajadores los equipos de protección personal e implementos necesarios para la ejecución "
        "de las labores y tomará las medidas para mantener en la obra la higiene y la seguridad en el trabajo, de conformidad a las normas legales que regulan "
        "la materia, incluyendo el orden y el aseo de los sitios de trabajo. De igual forma debe asegurar que sus trabajadores usen correctamente los elementos "
        "de protección personal y demás dispositivos para la prevención y control de los riesgos laborales.<br/><br/>"
        "<b>PARÁGRAFO TERCERO:</b> EL CONTRATISTA tomará las precauciones necesarias para la seguridad del personal a su cargo o servicio y los transeúntes, de "
        "acuerdo con las reglamentaciones vigentes en el país. De encontrar que no se da cumplimiento en la obra a lo aquí establecido y a las normas sobre la "
        "seguridad y la salud en el trabajo y demás normas relacionadas, se suspenderá la prestación del servicio.<br/><br/>"
        "<b>PARÁGRAFO CUARTO:</b> EL CONTRATANTE podrá impedir el acceso a la obra del personal de EL CONTRATISTA en un momento dado hasta tanto este último haya "
        "demostrado el cumplimiento de las obligaciones aquí previstas en materia de seguridad social, según los términos establecidos por la ley, sin que "
        "esto pueda ser utilizado por EL CONTRATISTA como justificación para ampliar el plazo del contrato o el incumplimiento del mismo, ni para reclamar "
        "perjuicios.<br/><br/>"
        "<b>PARÁGRAFO QUINTO:</b> No existe vínculo o relación laboral alguna entre EL CONTRATISTA y EL CONTRATANTE, esta salvedad se extiende al personal o "
        "dependientes de EL CONTRATISTA que utilice en la ejecución del objeto del presente contrato.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_12_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_12_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA TERCERA
    clausula_13_titulo = "DÉCIMA TERCERA. CONDICIONES:"
    clausula_13_texto = (
        "Expresamente las partes establecen que no se reconocerá por parte de EL CONTRATANTE al CONTRATISTA recargos por horas extras, "
        "nocturnas o trabajo en dominical o festivo, ni por alimentación de los trabajadores de EL CONTRATISTA, tanto en horarios extendidos o normales.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_13_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_13_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA CUARTA
    clausula_14_titulo = "DÉCIMA CUARTA. INDEMNIDAD:"
    clausula_14_texto = (
        "EL CONTRATISTA actuará por su propia cuenta, con absoluta autonomía e independencia, y no estará sometido a "
        "subordinación laboral con EL CONTRATANTE y sus derechos se limitarán, de acuerdo con la naturaleza del contrato, a exigir el cumplimiento de las "
        "obligaciones en el contrato y al pago de los honorarios estipulados, de igual forma sus obligaciones se circunscriben a la prestación del servicio "
        "para el cual fue contratado. En consecuencia, EL CONTRATISTA mantendrá indemne al CONTRATANTE de los requerimientos judiciales y extrajudiciales que "
        "invoquen los trabajadores y el personal a cargo del CONTRATISTA como resultado del incumplimiento de sus obligaciones. Cualquier costo en que incurra "
        "EL CONTRATANTE para la defensa de sus intereses o suma que deba cancelar como consecuencia de las situaciones planteadas en este contrato o por "
        "cualquier otra derivada del incumplimiento de las obligaciones del CONTRATISTA, deberá ser reintegrado en su totalidad al CONTRATANTE debidamente "
        "actualizado, sin requerimiento judicial o extrajudicial al cual renuncia EL CONTRATISTA con la firma de este contrato.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_14_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_14_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA QUINTA
    clausula_15_titulo = "DÉCIMA QUINTA. CALIDAD DE LOS SERVICIOS:"
    clausula_15_texto = (
        "EL CONTRATISTA asume toda responsabilidad ante el CONTRATANTE por la calidad, cantidad y oportunidad de"
        "los trabajos ejecutados objeto del presente Contrato, cuya calidad mínimo será la establecida en el Estatuto del Consumidor para estos casos.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_15_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_15_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA SEXTA
    clausula_16_titulo = "DÉCIMA SEXTA. CESIÓN Y SUBCONTRATACIÓN:"
    clausula_16_texto = (
        "EL CONTRATISTA no podrá ceder la ejecución del objeto del presente contrato sin autorización previa y escrita "
        "del CONTRATANTE. El incumplimiento de esta obligación facultará al CONTRATANTE para dar por terminado el presente contrato, sin que por este hecho se genere "
        "alguna indemnización por parte del CONTRATANTE a favor del CONTRATISTA.<br/><br/>"
        "<b>PARÁGRAFO PRIMERO:</b> El CONTRATISTA sólo podrá subcontratar todo aquello que no implique la ejecución de todo el objeto del presente contrato. En caso "
        "que el CONTRATANTE permitiera por escrito celebrar subcontratos, quedará entendido que ninguno de los subcontratistas ni del personal empleado por éstos "
        "podrá considerarse como empleados de EL CONTRATANTE y no tendrá nexos ni responsabilidad laboral alguna con ellos.<br/><br/>"
        "<b>PARÁGRAFO SEGUNDO:</b> El CONTRATISTA se obliga a exigirle al subcontratista el cumplimiento de todas las mismas obligaciones a cargo del CONTRATISTA "
        "expresadas a lo largo de todo este contrato y lo que haga parte del mismo.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_16_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_16_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA SÉPTIMA
    clausula_17_titulo = "DÉCIMA SÉPTIMA. INCUMPLIMIENTO DEL CONTRATO:"
    clausula_17_texto = (
        "Para efectos del presente contrato se tendrá el siguiente procedimiento para la declaratoria de "
        "incumplimientos: 1. Cuando se presenten retardos superiores a tres días (3) en el cumplimiento de entregas parciales, o se presenten incumplimientos "
        "sobre especificaciones técnicas o de calidad pactadas en el contrato, o incumplimientos en cualquier otra obligación establecida en el mismo, el "
        "CONTRATANTE procederá a requerirlo para que dentro de los tres (3) días siguientes al recibo del requerimiento a la dirección suministrada en el contrato, "
        "proceda a cumplir con las obligaciones que le corresponden. 2. Cuando no sea satisfecho el requerimiento del numeral anterior o se presenten por segunda vez "
        "retardos o incumplimientos en las obligaciones y/o especificaciones del contrato por parte del CONTRATISTA, se configurará un incumplimiento grave del contrato "
        "que facultará al CONTRATANTE, una vez se informe por escrito al CONTRATISTA, a nombrar un tercero que ejecute parcial o totalmente las obligaciones contraídas, "
        "cuyo costo será asumido por el CONTRATISTA incumplido, y la aseguradora será garante. 3. Una vez configurado el incumplimiento grave, el CONTRATANTE estará "
        "facultado para declarar la terminación anticipada y unilateral mediante escrito remitido al correo electrónico del CONTRATISTA o por otro medio, enviándole la "
        "liquidación unilateral del mismo y sin que se genere indemnización de ningún tipo a favor del CONTRATISTA. 4. Durante la liquidación unilateral del contrato por "
        "parte del CONTRATANTE, este último, podrá aplicar los descuentos, deudas, daños y compensaciones correspondientes de las sumas que adeude al CONTRATISTA.<br/><br/>"
        "<b>PARÁGRAFO PRIMERO:</b> El incumplimiento del contrato, aunque no dé lugar a la terminación, obligará al CONTRATISTA, en todo caso, al resarcimiento de los "
        "perjuicios que generen al CONTRATANTE, quien podrá hacer efectivas las garantías existentes. La efectividad de las garantías no impedirá ni limitará, de ningún "
        "modo, el derecho del CONTRATANTE a exigir el pago de los daños y perjuicios que se le causen y excedan de los importes de aquellas.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_17_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_17_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA OCTAVA
    clausula_18_titulo = "DÉCIMA OCTAVA. MULTAS:"
    clausula_18_texto = (
        "El CONTRATANTE, aplicará multas diarias hasta del uno por ciento (1%) del valor total del contrato hasta llegar a un monto máximo "
        "del diez 10% del valor del contrato, en los siguientes eventos: 1. Incumplimiento de las obligaciones estipuladas en el contrato o en sus anexos y de las "
        "obligaciones laborales a su cargo, conforme lo establece el numeral primero de la cláusula anterior. 2. Incumplimiento en el término para liquidar el contrato o "
        "por no allegar los documentos requeridos para tal fin. 3. El incumplimiento de las normas de seguridad y salud en el trabajo, riesgos laborales, salud ocupacional "
        "y normas medioambientales frente a sus trabajadores.<br/><br/>"
        "<b>PARÁGRAFO PRIMERO:</b> Las multas se causarán sin que sea necesario reconvenirlo para constituirlo en mora. Se aplicará una multa diaria hasta que el CONTRATISTA "
        "cese la conducta que dio origen a la multa. El CONTRATISTA acepta que el CONTRATANTE descuente el valor de las multas consagradas en la presente cláusula de las "
        "sumas que le adeude al CONTRATISTA, en virtud del presente contrato o de cualquier otro que se haya suscrito entre las partes. El pago de las multas aquí pactadas "
        "no indemniza los perjuicios sufridos por EL CONTRATANTE ni limita en nada las posibilidades de reclamación de esta última por los daños padecidos.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_18_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_18_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA DÉCIMA NOVENA
    clausula_19_titulo = "DÉCIMA NOVENA. GARANTÍA:"
    clausula_19_texto = (
        f"En caso que en el informe general del presente contrato, se solicite al CONTRATISTA constituir pólizas a favor del CONTRATANTE (Cumplimiento: {datos.get('warranties_cum', 'N/A')}, Anticipo: {datos.get('warranties_ant', 'N/A')}, Salarios: {datos.get('warranties_amp_sal', 'N/A')}, RCE: {datos.get('warranties_rce', 'N/A')}, Calidad: {datos.get('warranties_cal', 'N/A')}, Otras: {datos.get('warranties_other', 'N/A')}), el "
        "CONTRATISTA se compromete a: 1. Constituir las pólizas exigidas en la información general del presente contrato con una compañía de seguros legalmente autorizada para "
        "funcionar en Colombia bajo la matriz de Grandes Beneficiarios y aceptada por EL CONTRATANTE con su respectivo recibo de paz y salvo, las pólizas se deberán diligenciarse "
        "y emitirse con la Agencia Blin Seguros Ltda. 2. Para la Garantía de Responsabilidad Civil deberá tener subamparos como: RC cruzada, Patronal, Vehículos propios y no "
        "propios, Contratistas y subcontratistas, Daño emergente y lucro cesante. 3. Para la emisión de las pólizas, el CONTRATISTA deberá diligenciar las pólizas a través de la "
        "agencia Seguros BLIN SEGUROS LTDA, y expedirá las mismas bajo la mitigación de riesgos del CONTRATANTE de Grandes Beneficiarios. 4. Para la emisión de las pólizas, el "
        "CONTRATISTA deberá diligenciar las pólizas a través de la agencia Seguros BLIN SEGUROS LTDA , y expedirá las mismas bajo la mitigación de riesgos del CONTRATANTE de "
        "Grandes Beneficiarios.<br/><br/>"
        "<b>5. Documentos requeridos para la expedición de las pólizas:</b> El CONTRATISTA hará entrega de los siguientes documentos requeridos para la expedición de las pólizas "
        "dentro de los tres (3) días hábiles siguientes contados a partir de la suscripción del contrato: <b>Persona Jurídica:</b>- Formulario de conocimiento del cliente "
        "(Formulario Sarlaft) - Estados financieros actualizados de los dos últimos años contables. - Certificado de cámara de comercio (con vigencia no mayor a 30 días)."
        "- Rut.- Documento de identidad del representante legal. - Record de obras (cuando sea necesario). <b>Persona Natural:</b>- Formulario de conocimiento del cliente "
        "(Formulario Sarlaft). - Declaración de renta del año anterior.- Certificado de cámara de comercio (con vigencia no mayor a 30 días). - Rut - Documento de identidad. "
        "- Record de obras.<br/>"
        "La persona de contacto es: <b>Ansorena Orjuela Arango:</b> gerenciagenerales@blinseguros.com, Celular: 3108918342, y <b>Claudia Mejía:</b> "
        "gerenciaadministrativa@blinseguros.com, Celular: 301 589 2626.<br/><br/><b>PARÁGRAFO PRIMERO:</b> Las anteriores garantías están sujetas a la aprobación del CONTRATANTE y se "
        "solicitará a la compañía de seguros respectiva que los plazos de vigencia se desplacen, para su inicio, desde la fecha de recibo a satisfacción o desde la culminación "
        "de los trabajos según lo exigido en esta cláusula.<br/><br/>"
        "<b>PARÁGRAFO SEGUNDO:</b> Será responsabilidad del CONTRATISTA el ampliar y ajustar las garantías en caso de alguna modificación al contrato y dar el aviso respectivo a la "
        "correspondiente compañía de seguros.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_19_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_19_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA
    clausula_20_titulo = "VIGÉSIMA. CLÁUSULA PENAL:"
    clausula_20_texto = (
        "El CONTRATISTA pagará al CONTRATANTE, sin necesidad de previo requerimiento, una vez se haya configurado un incumplimiento de las "
        "obligaciones contraídas en virtud del presente contrato, una suma equivalente al veinte por ciento (20%) del valor total del mismo. La presente cláusula penal no tiene el "
        "carácter de estimación anticipada de perjuicios, ni su pago extinguirá las obligaciones contraídas por el CONTRATISTA en virtud del presente contrato. En consecuencia, la "
        "estipulación y el pago de la pena dejan a salvo el derecho del CONTRATANTE de exigir acumulativamente con ella el cumplimiento o la resolución del contrato, en ambos casos "
        "con indemnización de perjuicios.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_20_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_20_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA PRIMERA
    clausula_21_titulo = "VIGÉSIMA PRIMERA. NOTIFICACIONES:"
    clausula_21_texto = (
        f"Tanto el contratante (Dirección: {datos.get('employer_address', '[Dirección Contratante no especificada]')}) como el contratista (Dirección: {datos.get('contractor_address', '[Dirección Contratista no especificada]')}, Email: {datos.get('contractor_email', '[Email Contratista no especificado]')}) serán notificados oficialmente en los datos suministrados en el informe general del "
        "presente contrato.<br/><br/>"
        "<b>PARÁGRAFO PRIMERO:</b> Será responsabilidad de las partes cualquier cambio de dirección que no sea oportunamente notificado al otro contratante.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_21_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_21_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA SEGUNDA
    clausula_22_titulo = "VIGÉSIMA SEGUNDA. CONFIDENCIALIDAD:"
    clausula_22_texto = (
        "EL CONTRATISTA, en virtud de la suscripción del presente contrato, se compromete a llevar a cabo las tareas asignadas de acuerdo "
        "con los más altos estándares de confidencialidad y competencia ética e integridad profesional. EL CONTRATISTA también se compromete a no revelar directa o indirectamente a "
        "ninguna persona, ni durante la vigencia del contrato, ni después de su terminación, ninguna información que hubiera obtenido durante la ejecución del mismo y que no sea de "
        "dominio público, excepto con el permiso explícito y por escrito del CONTRATANTE. EL CONTRATISTA deberá tratar los detalles del contrato como privados y confidenciales, "
        "excepto en la medida que le sea necesario para cumplir sus obligaciones contractuales o para cumplir con las leyes aplicables. EL CONTRATISTA no deberá publicar, ni permitir "
        "que se publique, ni divulgue ningún detalle de los trabajos, documento técnico, conocimiento del ramo, ni ningún otro detalle sin antes contar con el previo consentimiento "
        "del CONTRATANTE.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_22_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_22_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA TERCERA
    clausula_23_titulo = "VIGÉSIMA TERCERA. PROPIEDAD INTELECTUAL:"
    clausula_23_texto = (
        "Los derechos patrimoniales de autor o propiedad industrial que realice el CONTRATISTA en virtud del presente contrato, se "
        "ceden en su totalidad al CONTRATANTE, de conformidad con los artículos 20 de la Ley 23 de 1982, modificado por ley 1450 de 2011 en su artículo 28 y el artículo 10 de la "
        "Decisión Andina 351 de 1993.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_23_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_23_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA CUARTA
    clausula_24_titulo = "VIGÉSIMA CUARTA. ACTA DE LIQUIDACIÓN:"
    clausula_24_texto = (
        "De común acuerdo entre las partes y al momento de terminarse la totalidad de la obra o del servicio prestado, se suscribirá "
        "un acta de liquidación definitiva del contrato, la cual deberá contener la siguiente información:<br/>"
        "1. Valor inicial y final del contrato.<br/>"
        "2. Dar cuenta del servicio prestado.<br/>"
        "3. Constancia de entrega de las obras o trabajos realizados.<br/>"
        "4. Cuando sea aplicable al objeto del contrato, constancia de entrega de los manuales, instrucciones, mantenimiento y fichas técnicas de los elementos, partes o "
        "equipos que hacen parte del bien suministrado o el servicio prestado.<br/>"
        "5. Relación de las garantías y/o pólizas otorgadas con objeto del contrato, y entrega de pólizas poscontractuales (según aplique).<br/>"
        "6. Cualquier otra circunstancia relacionada con la ejecución del contrato que sea relevante para su terminación.<br/>"
        "7. Certificación de la interventoría o supervisión respecto del cumplimiento por parte del CONTRATISTA de las obligaciones adquiridas en virtud del presente contrato.<br/>"
        "8. Constancia de las multas y sanciones que se hayan impuesto al CONTRATISTA.<br/>"
        "9. Paz y salvo del almacén de la obra por concepto de materiales, herramientas y equipos. (Diligenciado en un memorando).<br/><br/>"
        "<b>PARÁGRAFO PRIMERO:</b> En el evento en que el CONTRATISTA no comparezca a la liquidación del contrato, o no desee firmarla, el CONTRATANTE estará facultado para "
        "liquidarla unilateralmente y se compartirá al contratista a su correo electrónico u otro medio de notificación.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_24_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_24_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA QUINTA
    clausula_25_titulo = "VIGÉSIMA QUINTA. ANEXOS:"
    clausula_25_texto = (
        "Forman parte integral del presente contrato como ANEXOS los siguientes documentos:<br/>"
        "1. Fotocopia de la cédula del Representante Legal de EL CONTRATISTA.<br/>"
        "2. Fotocopia del Certificado de Existencia y Representación Legal de EL CONTRATISTA.<br/>"
        "3. Copia de RUT de EL CONTRATISTA.<br/>"
        f"4. Propuesta económica o cotización ({datos.get('offer', 'N/A')}).<br/>"
        "5. Las garantías y pólizas exigidas.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_25_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_25_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA SEXTA
    clausula_26_titulo = "VIGÉSIMA SEXTA. REFORMAS AL CONTRATO:"
    clausula_26_texto = (
        "Toda adición o modificación al presente contrato deberá hacerse por escrito, firmado por EL CONTRATISTA y EL CONTRATANTE, "
        "requisito sin el cual no producirá ningún efecto. La adición o modificación se agregará al contrato original y formará parte integral del mismo.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_26_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_26_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA SÉPTIMA
    clausula_27_titulo = "VIGÉSIMA SÉPTIMA. NEGOCIOS LÍCITOS:"
    clausula_27_texto = (
        "Las partes y sus representantes legales dejan expresa constancia que se dedican a negocios lícitos, y que, a la fecha, ni sus nombres ni el de "
        "ninguno de sus socios o administradores, figuran en la Orden Ejecutiva No. 12.978, SDNT, mejor conocida como la Lista Clinton, publicada por el Departamento de Estado de"
        "los Estados Unidos, comprometiéndose las partes a mantener esta misma condición durante toda la vigencia del presente contrato y de sus prórrogas. Será causal de "
        "terminación inmediata de este contrato el hecho que alguna de las partes, sus socios o representantes, dejen de cumplir con el compromiso aquí referido, en todo o en "
        "parte. La parte que incumpla lo establecido en esta cláusula no tendrá derecho a que se le reconozca indemnización alguna por la terminación del contrato. EL CONTRATISTA"
        "se obliga a responder frente al CONTRATANTE por todos los perjuicios que se llegaren a causar como consecuencia de esta afirmación.<br/><br/>"
        "<b>PARÁGRAFO PRIMERO:</b> Para todos los efectos, el “lavado de dinero” es el conjunto de procedimientos usados para cambiar la identidad del dinero obtenido "
        "ilegalmente, a fin de aparentar haber sido obtenido de fuentes legítimas. Estos procedimientos incluyen disimular la procedencia y propiedad verdadera de los fondos.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_27_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_27_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA OCTAVA
    clausula_28_titulo = "VIGÉSIMA OCTAVA. MÉRITO EJECUTIVO:"
    clausula_28_texto = (
        "El presente contrato prestará mérito ejecutivo para cualquiera de las partes, por contener obligaciones claras, expresas y "
        "exigibles, sin que sea necesario para su exigibilidad el requerimiento previo o constitución en mora.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_28_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_28_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA VIGÉSIMA NOVENA
    clausula_29_titulo = "VIGÉSIMA NOVENA. INVALIDEZ DE ACUERDOS ANTERIORES:"
    clausula_29_texto = (
        "Las partes manifiestan que no reconocerán validez a estipulaciones anteriores, verbales o escritas, relacionadas "
        "con el presente contrato, por cuanto aquí se consigna el acuerdo completo y total. De ahí que acuerdan dejar sin efecto alguno cualquier otro contrato verbal o escrito, "
        "celebrado con anterioridad entre EL CONTRATANTE y EL CONTRATISTA.<br/><br/>"
    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_29_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_29_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA TRIGÉSIMA
    clausula_30_titulo = "TRIGÉSIMA. LEGISLACIÓN APLICABLE Y DOMICILIO:"
    clausula_30_texto = (
        "Este contrato se regirá y será interpretado de conformidad con las leyes de la República de Colombia, y tendrá como "
        "domicilio contractual el municipio de Rionegro.<br/><br/>"

    )
    current_y_position = draw_paragraph_with_pagination(c, clausula_30_titulo, clausula_title_style, current_y_position, page_number)
    current_y_position = draw_paragraph_with_pagination(c, clausula_30_texto, clausula_style, current_y_position, page_number)

    # --- TEXTO FINAL Y FIRMAS ---
    texto_final_constancia = (
        "Para constancia, se firma en el municipio de Rionegro - Antioquia, en dos ejemplares del mismo tenor literal, destinados para las partes."
    )
    current_y_position = draw_paragraph_with_pagination(c, texto_final_constancia, clausula_style, current_y_position, page_number)
    
    # Espacio antes de las firmas
    current_y_position -= 0.5 * inch 

    # Verificar si hay espacio suficiente para las firmas, sino nueva página
    signature_section_height = 2 * inch # Altura estimada para la sección de firmas
    if current_y_position < signature_section_height + 1*inch: # + Margen inferior
        add_page_number(c, page_number)
        c.showPage()
        page_number += 1
        current_y_position = letter[1] - 1 * inch # Reiniciar Y

    # Líneas de firma
    c.setFont("Helvetica", 9)
    firma_y_start = current_y_position - 0.5 * inch

    # Contratante
    c.drawString(1.5 * inch, firma_y_start, "_________________________________________")
    c.drawString(1.5 * inch, firma_y_start - 0.25 * inch, "FIRMA DEL CONTRATANTE")
    c.drawString(1.5 * inch, firma_y_start - 0.5 * inch, f"{datos.get('employer_name', '')}")
    c.drawString(1.5 * inch, firma_y_start - 0.75 * inch, f"Rep. Legal: {datos.get('legal_representative', '')}")
    c.drawString(1.5 * inch, firma_y_start - 1.0 * inch, f"C.C. No.: {datos.get('legal_representative_id', '')}")


    # Contratista
    c.drawString(5 * inch, firma_y_start, "_________________________________________")
    c.drawString(5 * inch, firma_y_start - 0.25 * inch, "FIRMA DEL CONTRATISTA")
    c.drawString(5 * inch, firma_y_start - 0.5 * inch, f"{datos.get('contractor_name', '')}")
    c.drawString(5 * inch, firma_y_start - 0.75 * inch, f"Rep. Legal: {datos.get('legal_representative_contractor', '')}")
    c.drawString(5 * inch, firma_y_start - 1.0 * inch, f"C.C. No.: {datos.get('legal_representative_contractor_id', '')}")


    # Añadir número de página final
    add_page_number(c, page_number)
    
    # Añadir copyright al final de la página
    c.setFont("Helvetica-Bold", 8)
    c.drawRightString(letter[0] - 0.5 * inch, 0.5 * inch, "© HEBITECH copyright. All rights reserved")

    # Guardar el PDF
    c.save()
    print(f"📄 PDF generado exitosamente en: {filepath}")

# Ejemplo de uso (puedes comentar esto si lo llamas desde app.py)
if __name__ == '__main__':
    # Datos de ejemplo para probar la generación del PDF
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
        "value": "Doscientos Cincuenta Millones de Pesos M/CTE ($250.000.000)",
        "payment_frequency": "Anticipo del 30% y pagos mensuales contra actas de avance.",
        "contract_time": "Noventa (90) días calendario.",
        "warranties_cum": "Póliza de Cumplimiento por el 20% del valor del contrato, vigencia igual al plazo del contrato y 6 meses más.",
        "warranties_ant": "Póliza de Buen Manejo y Correcta Inversión del Anticipo por el 100% del valor del anticipo.",
        "warranties_amp_sal": "Póliza de Pago de Salarios y Prestaciones Sociales por el 10% del valor del contrato.",
        "warranties_rce": "Póliza de Responsabilidad Civil Extracontractual por $500.000.000.",
        "warranties_cal": "Póliza de Calidad del Servicio por el 20% del valor del contrato, vigencia 2 años.",
        "warranties_other": "No aplica.",
        "advance_value": "Setenta y Cinco Millones de Pesos M/CTE ($75.000.000)",
        "offer": "Propuesta No. 125-2024 del 10/05/2024.",
        "special_observations": "El contratista deberá seguir los lineamientos de seguridad industrial de INGETECH."
    }
    generar_pdf_obra(datos_ejemplo)

