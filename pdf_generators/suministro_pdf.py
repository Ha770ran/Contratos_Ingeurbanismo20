# Importaciones necesarias de ReportLab y otras utilidades
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
import os
from datetime import datetime

def generar_pdf_suministro(datos):
    """
    Genera un archivo PDF para un contrato de suministro e instalación.

    Args:
        datos (dict): Un diccionario que contiene las variables del contrato.
    """
    # Define el directorio de salida para los PDFs
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True) # Crea el directorio si no existe

    # Define el nombre del archivo PDF
    nombre_archivo = f"Contrato_Suministro_{datos.get('contract_number', 'SNS')}.pdf" # SNS = Sin Número de Suministro
    filepath = os.path.join(output_dir, nombre_archivo)

    # Crea el objeto canvas para dibujar el PDF
    c = canvas.Canvas(filepath, pagesize=letter)
    
    # Inicializa el número de página
    page_number = 1

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---

    # Título centrado
    title = "CONTRATO DE SUMINISTRO E INSTALACIÓN"
    c.setFont("Helvetica-Bold", 16)
    title_y = 750  # Posición Y del título (desde abajo)
    c.drawCentredString(letter[0] / 2.0, title_y, title.upper())

    # Espacio entre el título y la tabla
    space_between_title_and_table = 10
    table_start_y = title_y - space_between_title_and_table - 20 # Ajuste para el alto del título

    # Obtener estilos de párrafo
    styles = getSampleStyleSheet()
    
    # Estilo para el cuerpo del texto en la tabla (celdas de valor)
    cell_style_value = ParagraphStyle(
        'CellValue',
        parent=styles['BodyText'],
        wordWrap='CJK', 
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
        [Paragraph("Nombre del Proyecto/Lugar Entrega:", cell_style_label), Paragraph(datos.get("project_name", ""), cell_style_value)], # Adaptado para suministro
        [Paragraph("Ciudad del Proyecto/Entrega:", cell_style_label), Paragraph(datos.get("project_city", ""), cell_style_value)], # Adaptado para suministro
        [Paragraph("Valor del Contrato:", cell_style_label), Paragraph(datos.get("value", ""), cell_style_value)],
        [Paragraph("Forma de Pago:", cell_style_label), Paragraph(datos.get("payment_frequency", ""), cell_style_value)], # Adaptado
        [Paragraph("Plazo de Entrega/Ejecución:", cell_style_label), Paragraph(datos.get("contract_time", ""), cell_style_value)], # Adaptado
        [Paragraph("Póliza Cumplimiento:", cell_style_label), Paragraph(datos.get("warranties_cum", ""), cell_style_value)],
        [Paragraph("Póliza Anticipo:", cell_style_label), Paragraph(datos.get("warranties_ant", ""), cell_style_value)],
        [Paragraph("Póliza Calidad Bien/Servicio:", cell_style_label), Paragraph(datos.get("warranties_cal", ""), cell_style_value)], # Adaptado
        [Paragraph("Póliza RCE (si aplica):", cell_style_label), Paragraph(datos.get("warranties_rce", ""), cell_style_value)],
        [Paragraph("Póliza Salarios (si aplica inst.):", cell_style_label), Paragraph(datos.get("warranties_amp_sal", ""), cell_style_value)],
        [Paragraph("Otra Póliza:", cell_style_label), Paragraph(datos.get("warranties_other", ""), cell_style_value)],
        [Paragraph("Valor del Anticipo (si aplica):", cell_style_label), Paragraph(datos.get("advance_value", ""), cell_style_value)],
        [Paragraph("Oferta/Cotización No.:", cell_style_label), Paragraph(datos.get("offer", ""), cell_style_value)], # Adaptado
        [Paragraph("Observaciones Especiales:", cell_style_label), Paragraph(datos.get("special_observations", ""), cell_style_value)],
    ]

    table = Table(data_for_table, colWidths=[2.6 * inch, 4.4 * inch])
    style = TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.HexColor("#FFFFFF"), colors.HexColor("#F0F0F0")])
    ])
    table.setStyle(style)

    table_width, table_height = table.wrapOn(c, letter[0] - 2 * inch, letter[1])
    x_position = (letter[0] - table_width) / 2
    y_position = table_start_y - table_height
    table.drawOn(c, x_position, y_position)

    paragraph_y_position = y_position - 25
    clausula_style = ParagraphStyle(
        'Clausula', parent=styles['BodyText'], alignment=TA_JUSTIFY,
        fontSize=10, leading=12, spaceBefore=6, spaceAfter=6
    )
    clausula_title_style = ParagraphStyle(
        'ClausulaTitle', parent=clausula_style, fontName='Helvetica-Bold',
        spaceBefore=10, fontSize=10
    )
    
    intro_text = (
        "Las partes identificadas en el presente contrato de suministro e instalación deciden libre y voluntariamente pactar y cumplir "
        "las cláusulas contractuales siguientes que se regirán por las normas civiles y comerciales colombianas."
    )
    paragraph_intro = Paragraph(intro_text, clausula_style)
    w_intro, h_intro = paragraph_intro.wrapOn(c, letter[0] - 2 * inch, letter[1])
    current_y_position = paragraph_y_position - h_intro
    paragraph_intro.drawOn(c, 1 * inch, current_y_position)

    def add_page_number(canvas_obj, pg_num):
        canvas_obj.setFont("Helvetica", 9)
        canvas_obj.drawRightString(letter[0] - 0.75 * inch, 0.75 * inch, f"Página {pg_num}")

    add_page_number(c, page_number)
    c.showPage()
    page_number += 1
    current_y_position = letter[1] - 1 * inch 

    def draw_paragraph_with_pagination(canvas, text, style):
        nonlocal current_y_position, page_number
        p = Paragraph(text, style)
        p_width, p_height = p.wrapOn(canvas, letter[0] - 2 * inch, letter[1])
        if current_y_position - p_height < 1 * inch:
            add_page_number(canvas, page_number)
            canvas.showPage()
            page_number += 1
            current_y_position = letter[1] - 1 * inch
        current_y_position -= p_height
        p.drawOn(canvas, 1 * inch, current_y_position)
        # No es necesario devolver current_y_position si se modifica nonlocal

    # --- CLÁUSULAS DEL CONTRATO DE SUMINISTRO E INSTALACIÓN ---
    # Adaptar las cláusulas de app-sum.py aquí

    clausula_1_titulo = "PRIMERA. OBJETO DEL CONTRATO:"
    clausula_1_texto = (
        f"EL CONTRATISTA se obliga para con EL CONTRATANTE a realizar el suministro e instalación del objeto contratado, "
        f"de acuerdo con las especificaciones descritas en la pre-orden generada por la dirección de obra y en el lugar pactado por las partes "
        f"EL CONTRATISTA ejecutará de forma correcta, utilizando toda su pericia, siendo diligente y entregando su mayor esfuerzo para desarrollar el objeto pactado y demás  "
        f"actividades relacionadas con el contrato.<br/><br/>"
        f"<b>PARÁGRAFO PRIMERO:</b> Las actividades y costos extras o adicionales serán autorizadas por EL CONTRATANTE y serán cobradas conforme los precios pactados previamente. "
        f"En caso contrario EL CONTRATISTA no tendrá derecho a facturarlas o reclamarlas.<br/><br/>"
        f"<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATISTA suministrará todos los materiales, equipos, herramientas y elementos necesarios para la completa ejecución de este contrato, "
        f"salvo que expresamente se pacte lo contrario."
    )
    draw_paragraph_with_pagination(c, clausula_1_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_1_texto, clausula_style)

    clausula_2_titulo = "SEGUNDA. PLAZO DE ENTREGA Y/O EJECUCIÓN:"
    clausula_2_texto = (
        f"El plazo de entrega y/o ejecución del contrato es determinado por las partes en el cuadro general del presente contrato contados a partir de la fecha de inicio establecida "
        f"o contabilizados desde la orden de inicio emitida por escrito por EL CONTRATANTE al CONTRATISTA.<br/><br/>"
        f"<b>PARÁGRAFO PRIMERO:</b> En este período EL CONTRATISTA se obliga a la ejecución completa del objeto del contrato a entera satisfacción de EL CONTRATANTE, "
        f"pudiéndose prorrogar por mutuo acuerdo por escrito entre las partes, detallando el motivo de dicha prórroga.<br/><br/>"
        f"<b>PARÁGRAFO SEGUNDO:</b> Podrá suspenderse temporalmente la ejecución del contrato por circunstancias de fuerza mayor, caso fortuito o por acuerdo de las partes. "
        f"El tiempo de suspensión no se computará en el plazo del contrato. La suspensión se formalizará por escrito. EL CONTRATISTA se compromete a mantener vigentes "
        f"las pólizas durante el tiempo que dure la suspensión del contrato, de no hacerlo, incurre en incumplimiento grave.<br/><br/>"
        f"<b>PARÁGRAFO TERCERO:</b> Toda modificación en plazo, precio o demás cambios debe ser informada por EL CONTRATISTA a la compañía de seguros, respondiendo por las "
        f"vigencias y actualización de las pólizas del contrato."
    )
    draw_paragraph_with_pagination(c, clausula_2_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_2_texto, clausula_style)

    clausula_3_titulo = "TERCERA. VALOR Y FORMA DE PAGO:"
    clausula_3_texto = (
        f"El valor del presente contrato es la suma estipulada y pactada por las partes en el cuadro general del contrato, incluido IVA y demás impuestos aplicables. "
        f"La forma de pago será la determinada por las partes en el cuadro general.<br/><br/>"
        f"<b>ANTICIPO:</b> Si se pactó un anticipo por valor de {datos.get('advance_value', 'No aplica')}, EL CONTRATANTE lo entregará al CONTRATISTA previa constitución y aprobación de la póliza de buen manejo y correcta inversión del anticipo. "
        f"Dicho anticipo se amortizará en los pagos subsiguientes en la proporción que acuerden las partes o en su totalidad en el primer pago posterior a su entrega.<br/><br/>"
        f"<b>PARÁGRAFO PRIMERO:</b> Para efectos de pago, EL CONTRATISTA deberá presentar factura o cuenta de cobro que cumpla con los requisitos legales, acompañada de los soportes "
        f"que acrediten la entrega de los bienes y/o la ejecución de los servicios a satisfacción de EL CONTRATANTE, y la vigencia de las pólizas si fueren exigidas. "
        f"Las facturas deben identificar el número de contrato y contar con el visto bueno de EL CONTRATANTE.<br/><br/>"
        f"<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATANTE podrá rechazar facturas o cuentas de cobro que no cumplan con los requisitos, sin que esto genere mora o intereses."
    )
    draw_paragraph_with_pagination(c, clausula_3_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_3_texto, clausula_style)

    clausula_4_titulo = "CUARTA. OBLIGACIONES DEL CONTRATISTA:"
    clausula_4_texto = (
        "Además de las inherentes a la naturaleza del contrato, serán obligaciones especiales del CONTRATISTA: "
        "1. Ejecutar el objeto contractual con la pericia, diligencia, idoneidad y calidad requeridas, en los plazos convenidos. "
        "2. Suministrar bienes y/o servicios que cumplan con las especificaciones técnicas ofrecidas y/o pactadas. "
        "3. Realizar la instalación (si aplica) de acuerdo con las normas técnicas, planos y diseños aprobados, utilizando personal calificado. "
        "4. Obtener por su cuenta las licencias, permisos o autorizaciones que se requieran para la ejecución del contrato, si aplica. "
        "5. Contratar y pagar al personal necesario para la ejecución del contrato, cumpliendo con todas sus obligaciones laborales y de seguridad social. "
        "6. Mantener indemne al CONTRATANTE por reclamaciones de sus trabajadores o de terceros derivadas de su actuación. "
        "7. Constituir y mantener vigentes las pólizas de garantía exigidas. "
        "8. Responder por la calidad de los bienes suministrados y/o servicios prestados, y por los vicios ocultos de los mismos. "
        "9. Entregar manuales de operación, mantenimiento, fichas técnicas y certificados de calidad de los bienes, si aplica. "
        "10. Cumplir con la normatividad de seguridad y salud en el trabajo durante la ejecución de las labores de instalación. "
        "11. Informar oportunamente al CONTRATANTE sobre cualquier circunstancia que pueda afectar la ejecución del contrato. "
        "12. Liquidar el contrato una vez cumplido su objeto. "
        "13. Actuar siempre de buena fe."
    )
    draw_paragraph_with_pagination(c, clausula_4_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_4_texto, clausula_style)

    clausula_5_titulo = "QUINTA. OBLIGACIONES DEL CONTRATANTE:"
    clausula_5_texto = (
        "Serán obligaciones especiales del CONTRATANTE: "
        "a) Pagar el valor del contrato en la forma y plazos convenidos. "
        "b) Suministrar la información y documentación necesaria que requiera EL CONTRATISTA para la ejecución del contrato. "
        "c) Facilitar el acceso a las instalaciones o lugares donde se deba realizar el suministro o la instalación, si aplica. "
        "d) Realizar la supervisión y dar el visto bueno a los trabajos o entregas, o manifestar sus observaciones de manera oportuna. "
        "e) Cumplir con las demás obligaciones que se deriven de la naturaleza del contrato."
    )
    draw_paragraph_with_pagination(c, clausula_5_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_5_texto, clausula_style)

    clausula_6_titulo = "SEXTA. RETENCIONES Y GARANTÍAS DE PAGO:"
    clausula_6_texto = (
        "EL CONTRATANTE podrá efectuar las retenciones de ley (Retefuente, ReteICA, ReteIVA, etc.) a que haya lugar sobre los pagos. "
        "Si se pacta una retención en garantía, esta será del [PORCENTAJE]% del valor de cada pago y será devuelta al CONTRATISTA una vez "
        "se haya liquidado el contrato a satisfacción y cumplido el objeto del mismo, sin que genere intereses."
    )
    draw_paragraph_with_pagination(c, clausula_6_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_6_texto, clausula_style)

    clausula_7_titulo = "SÉPTIMA. TERMINACIÓN DEL CONTRATO:"
    clausula_7_texto = (
        "El presente contrato terminará por: "
        "1. Vencimiento del plazo pactado. "
        "2. Cumplimiento total del objeto contractual. "
        "3. Mutuo acuerdo entre las partes, constando por escrito. "
        "4. Incumplimiento grave de las obligaciones por alguna de las partes que faculte a la otra para darlo por terminado unilateralmente, previa comunicación escrita. "
        "5. Decisión unilateral del CONTRATANTE, con notificación escrita al CONTRATISTA con al menos [NÚMERO] días de antelación, reconociendo los trabajos ejecutados y/o bienes entregados a satisfacción. "
        "6. Fuerza mayor o caso fortuito que imposibilite de forma definitiva la continuación del contrato. "
        "7. Por las demás causales legales."
    )
    draw_paragraph_with_pagination(c, clausula_7_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_7_texto, clausula_style)

    clausula_8_titulo = "OCTAVA. SUPERVISIÓN:"
    clausula_8_texto = (
        "EL CONTRATANTE ejercerá la supervisión del contrato a través de la persona o dependencia que designe, quien podrá formular observaciones "
        "y solicitar correcciones para asegurar el cumplimiento del objeto contractual."
    )
    draw_paragraph_with_pagination(c, clausula_8_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_8_texto, clausula_style)

    clausula_9_titulo = "NOVENA. CALIDAD Y GARANTÍA DE LOS BIENES Y SERVICIOS:"
    clausula_9_texto = (
        f"EL CONTRATISTA garantiza que los bienes suministrados son nuevos, de primera calidad, libres de defectos de fabricación y cumplen con las especificaciones "
        f"ofrecidas. La garantía mínima será de {datos.get('warranties_cal', '[Tiempo de garantía no especificado, usualmente 1 año]')}, contada a partir de la entrega y recibo a satisfacción. "
        f"En caso de instalación, se garantiza la correcta ejecución de los trabajos. EL CONTRATISTA se obliga a reparar o reemplazar a su costo cualquier bien defectuoso "
        f"o corregir cualquier servicio deficiente cubierto por la garantía, dentro de un plazo razonable."
    )
    draw_paragraph_with_pagination(c, clausula_9_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_9_texto, clausula_style)

    clausula_10_titulo = "DÉCIMA. ENTREGA Y RECIBO:"
    clausula_10_texto = (
        "La entrega de los bienes y/o la finalización de la instalación se formalizará mediante acta de entrega y recibo a satisfacción suscrita por ambas partes. "
        "EL CONTRATANTE dispondrá de un plazo razonable para verificar la conformidad de lo entregado antes de firmar el recibo. Los recibos parciales no implican "
        "aceptación final."
    )
    draw_paragraph_with_pagination(c, clausula_10_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_10_texto, clausula_style)

    clausula_11_titulo = "DÉCIMA PRIMERA. DEVOLUCIONES O RECHAZOS:"
    clausula_11_texto = (
        "EL CONTRATANTE podrá rechazar los bienes o servicios que no cumplan con las especificaciones o presenten defectos. En tal caso, EL CONTRATISTA deberá "
        "retirarlos y/o corregirlos a su costo dentro del plazo que se le indique, sin perjuicio de las demás acciones a que haya lugar."
    )
    draw_paragraph_with_pagination(c, clausula_11_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_11_texto, clausula_style)

    clausula_12_titulo = "DÉCIMA SEGUNDA. INDEPENDENCIA LABORAL (SI APLICA INSTALACIÓN):"
    clausula_12_texto = (
        "Si el contrato incluye instalación, se reitera que no existirá vínculo laboral entre EL CONTRATANTE y el personal del CONTRATISTA. "
        "Este último es el único empleador y responsable de todas las obligaciones laborales y de seguridad social de sus trabajadores."
    )
    draw_paragraph_with_pagination(c, clausula_12_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_12_texto, clausula_style)

    clausula_13_titulo = "DÉCIMA TERCERA. INDEMNIDAD:"
    clausula_13_texto = (
        "EL CONTRATISTA mantendrá indemne al CONTRATANTE frente a cualquier reclamación, demanda, sanción o costo derivado del incumplimiento de sus obligaciones "
        "contractuales, legales, laborales (si aplica), o por daños causados a terceros durante la ejecución del contrato."
    )
    draw_paragraph_with_pagination(c, clausula_13_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_13_texto, clausula_style)

    clausula_14_titulo = "DÉCIMA CUARTA. CESIÓN Y SUBCONTRATACIÓN:"
    clausula_14_texto = (
        "EL CONTRATISTA no podrá ceder total o parcialmente este contrato sin la autorización previa y escrita de EL CONTRATANTE. Podrá subcontratar actividades "
        "específicas, pero seguirá siendo el único responsable ante EL CONTRATANTE por la totalidad del objeto contractual."
    )
    draw_paragraph_with_pagination(c, clausula_14_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_14_texto, clausula_style)

    clausula_15_titulo = "DÉCIMA QUINTA. INCUMPLIMIENTO Y MULTAS:"
    clausula_15_texto = (
        "En caso de incumplimiento de las obligaciones por parte del CONTRATISTA, EL CONTRATANTE podrá, previo requerimiento escrito, imponer multas diarias sucesivas "
        "equivalentes al [PORCENTAJE DE MULTA, ej: 0.5%] del valor total del contrato por cada día de retraso o incumplimiento, hasta un máximo del [PORCENTAJE MÁXIMO MULTA, ej: 10%] "
        "del valor del contrato, sin perjuicio de poder declarar la terminación del contrato y exigir el pago de la cláusula penal y/o la indemnización de perjuicios."
    )
    draw_paragraph_with_pagination(c, clausula_15_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_15_texto, clausula_style)

    clausula_16_titulo = "DÉCIMA SEXTA. PÓLIZAS DE GARANTÍA:" # Adaptada de la cláusula 19 de app-sum
    clausula_16_texto = (
        f"Si en la información general del contrato se exigieron pólizas (Cumplimiento: {datos.get('warranties_cum', 'No aplica')}, "
        f"Anticipo: {datos.get('warranties_ant', 'No aplica')}, Calidad del Bien/Servicio: {datos.get('warranties_cal', 'No aplica')}, "
        f"RCE: {datos.get('warranties_rce', 'No aplica')}, Salarios: {datos.get('warranties_amp_sal', 'No aplica')}), "
        f"EL CONTRATISTA se obliga a constituirlas a favor de EL CONTRATANTE con una compañía de seguros legalmente establecida en Colombia y con la aprobación de EL CONTRATANTE. "
        f"Las pólizas deberán mantenerse vigentes durante el plazo del contrato y las extensiones o vigencias poscontractuales que se requieran. "
        f"EL CONTRATISTA deberá entregar copia de las pólizas y sus recibos de pago. El contacto para pólizas, si es a través de la agencia sugerida, es: "
        f"<b>Ansorena Orjuela Arango:</b> gerenciagenerales@blinseguros.com, Cel: 3108918342, y <b>Claudia Mejía:</b> gerenciaadministrativa@blinseguros.com, Cel: 3015892626.<br/><br/>"
        f"<b>PARÁGRAFO:</b> EL CONTRATISTA es responsable de ampliar o ajustar las garantías en caso de modificaciones contractuales."
    )
    draw_paragraph_with_pagination(c, clausula_16_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_16_texto, clausula_style)
    
    clausula_17_titulo = "DÉCIMA SÉPTIMA. CLÁUSULA PENAL:" # Adaptada de la cláusula 20 de app-sum
    clausula_17_texto = (
        "En caso de incumplimiento grave de las obligaciones por parte del CONTRATISTA, este pagará al CONTRATANTE a título de pena una suma equivalente al "
        "[PORCENTAJE CLÁUSULA PENAL, ej: 20%] del valor total del contrato. El pago de la pena no extingue la obligación principal ni el derecho a reclamar "
        "indemnización por perjuicios mayores."
    )
    draw_paragraph_with_pagination(c, clausula_17_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_17_texto, clausula_style)

    clausula_18_titulo = "DÉCIMA OCTAVA. NOTIFICACIONES:" # Adaptada de la cláusula 21 de app-sum
    clausula_18_texto = (
        f"Toda notificación se dirigirá a las siguientes direcciones: EL CONTRATANTE: {datos.get('employer_address', '[Dirección Contratante]')}, "
        f"Email: [Email Contratante]. EL CONTRATISTA: {datos.get('contractor_address', '[Dirección Contratista]')}, "
        f"Email: {datos.get('contractor_email', '[Email Contratista]')}. Cualquier cambio deberá ser notificado por escrito."
    )
    draw_paragraph_with_pagination(c, clausula_18_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_18_texto, clausula_style)

    clausula_19_titulo = "DÉCIMA NOVENA. CONFIDENCIALIDAD:" # Adaptada de la cláusula 22 de app-sum
    clausula_19_texto = (
        "Las partes guardarán confidencialidad sobre la información técnica, comercial o de cualquier naturaleza que conozcan con ocasión de este contrato y que no sea de dominio público."
    )
    draw_paragraph_with_pagination(c, clausula_19_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_19_texto, clausula_style)

    clausula_20_titulo = "VIGÉSIMA. PROPIEDAD INTELECTUAL:" # Adaptada de la cláusula 23 de app-sum
    clausula_20_texto = (
        "Si de la ejecución del contrato resultaren obras protegidas por derechos de autor o propiedad industrial, los derechos patrimoniales sobre estas se cederán en su totalidad al CONTRATANTE."
    )
    draw_paragraph_with_pagination(c, clausula_20_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_20_texto, clausula_style)

    clausula_21_titulo = "VIGÉSIMA PRIMERA. ACTA DE LIQUIDACIÓN:" # Adaptada de la cláusula 24 de app-sum
    clausula_21_texto = (
        "Una vez terminado el contrato, las partes procederán a su liquidación de común acuerdo dentro de los [PLAZO LIQUIDACIÓN, ej: 30] días siguientes, "
        "dejando constancia de las obligaciones cumplidas, pendientes y los saldos a favor o en contra de cada una."
    )
    draw_paragraph_with_pagination(c, clausula_21_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_21_texto, clausula_style)

    clausula_22_titulo = "VIGÉSIMA SEGUNDA. ANEXOS:" # Adaptada de la cláusula 25 de app-sum
    clausula_22_texto = (
        f"Forman parte integral de este contrato: 1. La propuesta económica o cotización No. {datos.get('offer', '[N/A]')}. "
        "2. Fotocopia de cédula del Representante Legal del CONTRATISTA. 3. Certificado de Existencia y Representación Legal del CONTRATISTA. "
        "4. RUT del CONTRATISTA. 5. Pólizas de garantía (si aplican)."
    )
    draw_paragraph_with_pagination(c, clausula_22_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_22_texto, clausula_style)

    clausula_23_titulo = "VIGÉSIMA TERCERA. NEGOCIOS LÍCITOS Y PREVENCIÓN LA/FT:" # Adaptada de la cláusula 27 de app-sum
    clausula_23_texto = (
        "Las partes declaran que sus recursos provienen de actividades lícitas y no se encuentran en listas restrictivas (OFAC, ONU, etc.). "
        "Se comprometen a cumplir con la normatividad sobre prevención de lavado de activos y financiación del terrorismo."
    )
    draw_paragraph_with_pagination(c, clausula_23_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_23_texto, clausula_style)

    clausula_24_titulo = "VIGÉSIMA CUARTA. LEGISLACIÓN APLICABLE Y DOMICILIO:" # Adaptada de la cláusula 30 de app-sum
    clausula_24_texto = (
        "Este contrato se rige por las leyes de la República de Colombia. Para todos los efectos legales, el domicilio contractual es la ciudad de Rionegro, Antioquia."
    )
    draw_paragraph_with_pagination(c, clausula_24_titulo, clausula_title_style)
    draw_paragraph_with_pagination(c, clausula_24_texto, clausula_style)

    # --- TEXTO FINAL Y FIRMAS ---
    texto_final_constancia = (
        "Para constancia de lo anterior, se firma por las partes en dos (2) ejemplares del mismo tenor, en la ciudad de Rionegro, Antioquia, a la fecha indicada en el encabezado."
    )
    draw_paragraph_with_pagination(c, texto_final_constancia, clausula_style)
    
    current_y_position -= 0.5 * inch 
    signature_section_height = 2 * inch 
    if current_y_position < signature_section_height + 1*inch: 
        add_page_number(c, page_number)
        c.showPage()
        page_number += 1
        current_y_position = letter[1] - 1 * inch 

    c.setFont("Helvetica", 10)
    firma_y_start = current_y_position - 0.5 * inch

    c.drawString(1.5 * inch, firma_y_start, "_________________________________________")
    c.drawString(1.5 * inch, firma_y_start - 0.25 * inch, "EL CONTRATANTE")
    c.drawString(1.5 * inch, firma_y_start - 0.5 * inch, f"{datos.get('employer_name', '')}")
    c.drawString(1.5 * inch, firma_y_start - 0.75 * inch, f"Rep. Legal: {datos.get('legal_representative', '')}")
    c.drawString(1.5 * inch, firma_y_start - 1.0 * inch, f"C.C. No.: {datos.get('legal_representative_id', '')}")

    c.drawString(5 * inch, firma_y_start, "_________________________________________")
    c.drawString(5 * inch, firma_y_start - 0.25 * inch, "EL CONTRATISTA")
    c.drawString(5 * inch, firma_y_start - 0.5 * inch, f"{datos.get('contractor_name', '')}")
    c.drawString(5 * inch, firma_y_start - 0.75 * inch, f"Rep. Legal: {datos.get('legal_representative_contractor', '')}")
    c.drawString(5 * inch, firma_y_start - 1.0 * inch, f"C.C. No.: {datos.get('legal_representative_contractor_id', '')}")

    add_page_number(c, page_number)
    
    # Añadir copyright al final de la página
    c.setFont("Helvetica-Bold", 8)
    c.drawRightString(letter[0] - 0.5 * inch, 0.5 * inch, "© HEBITECH copyright. All rights reserved")
    
    c.save()
    print(f"📄 PDF de Suministro generado exitosamente en: {filepath}")

# Ejemplo de uso:
if __name__ == '__main__':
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
        "value": "Quince Millones de Pesos M/CTE ($15.000.000)",
        "payment_frequency": "50% anticipo, 50% contra entrega e instalación a satisfacción.",
        "contract_time": "Quince (15) días calendario.",
        "warranties_cum": "Póliza de Cumplimiento por el 20% del valor del contrato.",
        "warranties_ant": "Póliza de Buen Manejo del Anticipo por el 100% del anticipo.",
        "warranties_cal": "Garantía de los bienes por 1 año contra defectos de fábrica. Garantía de instalación por 6 meses.",
        "warranties_rce": "No aplica.", "warranties_amp_sal": "No aplica.", "warranties_other": "No aplica.",
        "advance_value": "Siete Millones Quinientos Mil Pesos M/CTE ($7.500.000)",
        "offer": "Cotización No. SUM-088-2024 del 15/05/2024.",
        "special_observations": "Las luminarias deben ser de mínimo 150W y las cámaras con visión nocturna."
    }
    generar_pdf_suministro(datos_ejemplo_suministro)
