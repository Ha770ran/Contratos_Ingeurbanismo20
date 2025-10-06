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

def generar_pdf_prestacion(datos):
    """
    Genera un archivo PDF para un Contrato de Prestación de Servicios Profesionales.

    Args:
        datos (dict): Un diccionario que contiene las variables del contrato.
    """
    # Define el directorio de salida para los PDFs
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    # Define el nombre del archivo PDF
    nombre_archivo = f"Contrato_Prestacion_Servicios_{datos.get('contract_number', 'SNC')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    # Crea el objeto canvas
    c = canvas.Canvas(filepath, pagesize=letter)
    
    page_number = 1

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---
    title = "CONTRATO DE PRESTACIÓN DE SERVICIOS PROFESIONALES"
    c.setFont("Helvetica-Bold", 14) # Ajuste de tamaño para título largo
    title_y = 750
    c.drawCentredString(letter[0] / 2.0, title_y, title.upper())

    table_start_y = title_y - 30

    styles = getSampleStyleSheet()
    cell_style_value = ParagraphStyle('CellValue', parent=styles['BodyText'], wordWrap='CJK', fontSize=9, leading=11)
    cell_style_label = ParagraphStyle('CellLabel', parent=styles['BodyText'], fontSize=9, leading=11, fontName='Helvetica-Bold')

    # Mapeo de las variables del documento a las claves del diccionario 'datos'
    data_for_table = [
        [Paragraph("Número de Contrato:", cell_style_label), Paragraph(datos.get("contract_number", ""), cell_style_value)],
        [Paragraph("Fecha de la firma contrato:", cell_style_label), Paragraph(datos.get("signature_date", ""), cell_style_value)],
        [Paragraph("Nombre del Contratante:", cell_style_label), Paragraph(datos.get("employer_name", ""), cell_style_value)],
        [Paragraph("Nit del Contratante:", cell_style_label), Paragraph(datos.get("employer_nit", ""), cell_style_value)],
        [Paragraph("Representante legal del Contratante:", cell_style_label), Paragraph(datos.get("legal_representative", ""), cell_style_value)],
        [Paragraph("Número cédula del contratante:", cell_style_label), Paragraph(datos.get("legal_representative_id", ""), cell_style_value)],
        [Paragraph("Dirección del Contratante:", cell_style_label), Paragraph(datos.get("employer_address", ""), cell_style_value)],
        [Paragraph("Correo electrónico del Contratante:", cell_style_label), Paragraph(datos.get("employer_email", ""), cell_style_value)],
        [Paragraph("Nombre del Contratista:", cell_style_label), Paragraph(datos.get("contractor_name", ""), cell_style_value)],
        [Paragraph("Nit/C.C. del Contratista:", cell_style_label), Paragraph(datos.get("contractor_id", ""), cell_style_value)],
        [Paragraph("Representante legal del contratista:", cell_style_label), Paragraph(datos.get("legal_representative_contractor", ""), cell_style_value)],
        [Paragraph("Número de cédula del contratista:", cell_style_label), Paragraph(datos.get("legal_representative_contractor_id", ""), cell_style_value)],
        [Paragraph("Dirección del Contratista:", cell_style_label), Paragraph(datos.get("contractor_address", ""), cell_style_value)],
        [Paragraph("Teléfono del Contratista:", cell_style_label), Paragraph(datos.get("contractor_phone", ""), cell_style_value)],
        [Paragraph("Correo electrónico del Contratista:", cell_style_label), Paragraph(datos.get("contractor_email", ""), cell_style_value)],
        [Paragraph("Objeto del Contrato:", cell_style_label), Paragraph(datos.get("contract_object", ""), cell_style_value)],
        [Paragraph("Nombre del Proyecto:", cell_style_label), Paragraph(datos.get("project_name", ""), cell_style_value)],
        [Paragraph("Ciudad del proyecto:", cell_style_label), Paragraph(datos.get("project_city", ""), cell_style_value)],
        [Paragraph("Valor del contrato:", cell_style_label), Paragraph(datos.get("value", ""), cell_style_value)],
        [Paragraph("Forma de pago:", cell_style_label), Paragraph(datos.get("payment_frequency", ""), cell_style_value)],
        [Paragraph("Duración del Contrato:", cell_style_label), Paragraph(datos.get("contract_time", ""), cell_style_value)],
        [Paragraph("Valor del Anticipo:", cell_style_label), Paragraph(datos.get("advance_value", ""), cell_style_value)],
        [Paragraph("Fecha de inicio del contrato:", cell_style_label), Paragraph(datos.get("start_date", ""), cell_style_value)],
        [Paragraph("Póliza de Cumplimiento:", cell_style_label), Paragraph(datos.get("warranties_cum", ""), cell_style_value)],
        [Paragraph("Póliza de Calidad:", cell_style_label), Paragraph(datos.get("warranties_cal", ""), cell_style_value)],
        [Paragraph("Póliza de Anticipo:", cell_style_label), Paragraph(datos.get("warranties_ant", ""), cell_style_value)],
        [Paragraph("Oferta:", cell_style_label), Paragraph(datos.get("offer", ""), cell_style_value)],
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
        "El presente contrato de prestación de servicios profesionales, el cual se regirá por las cláusulas consignadas en el presente documento, "
        "y en lo no previsto en ellas por la ley colombiana, se celebra entre las partes que se identifican a continuación:"
    )
    paragraph_intro = Paragraph(intro_text, clausula_style)
    w_intro, h_intro = paragraph_intro.wrapOn(c, letter[0] - 2 * inch, letter[1])
    current_y_position = paragraph_y_position - h_intro
    paragraph_intro.drawOn(c, 1 * inch, current_y_position)

    partes_text = (
        f"<b>I. PARTES</b><br/><b>EL CONTRATANTE:</b> {datos.get('employer_name', '')} identificado con NIT: {datos.get('employer_nit', '')} "
        f"representada legalmente por {datos.get('legal_representative', '')} mayor de edad e identificado con cédula de ciudadanía N° {datos.get('legal_representative_id', '')} "
        f"y con domicilio principal en la ciudad de Rionegro. Y por la otra parte, <b>EL CONTRATISTA:</b> {datos.get('contractor_name', '')} "
        f"identificado con NIT/C.C. {datos.get('contractor_id', '')}, con domicilio principal en {datos.get('project_city', '')}. "
        "Las partes han decidido celebrar el presente contrato de prestación de servicios."
    )
    paragraph_partes = Paragraph(partes_text, clausula_style)
    w_partes, h_partes = paragraph_partes.wrapOn(c, letter[0] - 2 * inch, letter[1])
    current_y_position -= h_partes + 10
    paragraph_partes.drawOn(c, 1 * inch, current_y_position)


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

    # --- CLÁUSULAS DEL CONTRATO DE PRESTACIÓN DE SERVICIOS ---

    clausulas = [
        ("PRIMERA. - OBJETO.", f"EL CONTRATISTA se obliga para con EL CONTRATANTE a prestar los servicios profesionales de {datos.get('contract_object', '[Objeto no especificado]')}. PARÁGRAFO: Las actividades y costos extras o adicionales serán autorizadas por el CONTRATANTE y serán cobradas conforme los precios pactados previamente. En caso contrario el CONTRATISTA no tendrá derecho a facturarlas o reclamarlas."),
        ("SEGUNDA. – DURACIÓN.", f"El plazo de ejecución del contrato es el establecido en la información general del presente documento ({datos.get('contract_time', '[Duración no especificada]')}), dando inicio en la fecha establecida ({datos.get('start_date', '[Fecha de inicio no especificada]')}) o mediante orden de inicio emitida por escrito por el contratante al contratista. PARÁGRAFO PRIMERO: En este período el CONTRATISTA se obliga a la ejecución completa del objeto del contrato a entera satisfacción de EL CONTRATANTE, pudiéndose prorrogar por mutuo acuerdo por escrito entre las partes, detallando el motivo de dicha prórroga."),
        ("TERCERA. - VALOR Y FORMA DE PAGO.", f"El valor de los honorarios que EL CONTRATANTE pagará a EL CONTRATISTA por la prestación de sus servicios será de {datos.get('value', '[Valor no especificado]')}. La forma de pago será: {datos.get('payment_frequency', '[Forma de pago no especificada]')}. PARÁGRAFO PRIMERO: Para efectos de pago, EL CONTRATISTA deberá presentar factura o cuenta de cobro que cumpla con los requisitos legales. PARÁGRAFO SEGUNDO: El CONTRATANTE podrá rechazar facturas o cuentas de cobro que no cumplan con los requisitos, sin que esto genere mora o intereses."),
        ("CUARTA. - OBLIGACIONES DEL CONTRATISTA.", "Además de las inherentes a la naturaleza del contrato, serán obligaciones especiales del CONTRATISTA: 1. Ejecutar el objeto contractual con la pericia, diligencia, idoneidad y calidad requeridas, en los plazos convenidos. 2. Afiliarse y mantenerse al día en los pagos al Sistema de Seguridad Social Integral (salud, pensión y ARL) como trabajador independiente. 3. Mantener indemne al CONTRATANTE por reclamaciones de terceros derivadas de su actuación. 4. Constituir y mantener vigentes las pólizas de garantía exigidas. 5. Guardar confidencialidad sobre la información del CONTRATANTE. 6. Actuar siempre de buena fe."),
        ("QUINTA. - OBLIGACIONES DEL CONTRATANTE.", "Serán obligaciones especiales del CONTRATANTE: a) Pagar el valor del contrato en la forma y plazos convenidos. b) Suministrar la información y documentación necesaria que requiera EL CONTRATISTA para la ejecución del contrato. c) Realizar la supervisión y dar el visto bueno a los trabajos, o manifestar sus observaciones de manera oportuna. d) Cumplir con las demás obligaciones que se deriven de la naturaleza del contrato."),
        ("SEXTA. - SUPERVISIÓN.", "EL CONTRATANTE, o quien éste designe, supervisará la ejecución de los servicios contratados, y podrá en cualquier momento formular las observaciones que estime necesarias, para ser analizadas con EL CONTRATISTA y efectuar por parte de éste las modificaciones o correcciones a que hubiere lugar."),
        ("SÉPTIMA. - INDEPENDENCIA Y AUTONOMÍA DEL CONTRATISTA.", "El presente contrato es de prestación de servicios profesionales y, en consecuencia, no genera relación laboral alguna ni prestaciones sociales entre las partes ni con los dependientes que cada una de ellas utilice para la ejecución del contrato. EL CONTRATISTA actuará por su propia cuenta, con autonomía y sin que exista subordinación o dependencia con EL CONTRATANTE."),
        ("OCTAVA. - EXCLUSIÓN DE LA RELACIÓN LABORAL.", "Queda claramente entendido que no existirá relación laboral alguna entre EL CONTRATANTE y EL CONTRATISTA, o el personal que éste utilice en la ejecución del objeto del presente contrato. En consecuencia, EL CONTRATANTE no asumirá ninguna de las obligaciones que, de acuerdo con la ley, corresponden a un empleador."),
        ("NOVENA. - GASTOS.", "Serán de cargo de EL CONTRATISTA todos los gastos, impuestos, tasas y contribuciones que se ocasionen por la celebración, ejecución y terminación del presente contrato, así como los aportes a la seguridad social en salud, pensión y riesgos laborales, que correspondan como trabajador independiente."),
        ("DÉCIMA. - INDEMNIDAD.", "EL CONTRATISTA mantendrá indemne al CONTRATANTE frente a cualquier reclamación, demanda, sanción o costo derivado del incumplimiento de sus obligaciones contractuales, legales, o por daños causados a terceros durante la ejecución del contrato."),
        ("DÉCIMA PRIMERA. - CESIÓN.", "EL CONTRATISTA no podrá ceder total o parcialmente este contrato sin la autorización previa y escrita de EL CONTRATANTE."),
        ("DÉCIMA SEGUNDA. - MODIFICACIONES AL CONTRATO.", "Cualquier modificación a las condiciones pactadas en el presente contrato deberá constar por escrito y estar firmada por ambas partes."),
        ("DÉCIMA TERCERA. - GARANTÍAS.", f"Si se exigieron pólizas, EL CONTRATISTA se obliga a constituir y mantener vigentes las siguientes garantías: Cumplimiento: {datos.get('warranties_cum', 'No aplica')}, Calidad: {datos.get('warranties_cal', 'No aplica')}, Anticipo: {datos.get('warranties_ant', 'No aplica')}. Dichas pólizas deberán ser aprobadas por EL CONTRATANTE."),
        ("DÉCIMA CUARTA. - TERMINACIÓN DEL CONTRATO.", "El presente contrato podrá darse por terminado por las siguientes causas: a) Por vencimiento del término de duración. b) Por mutuo acuerdo entre las partes. c) Por incumplimiento de las obligaciones de una de las partes, lo que facultará a la parte cumplida para darlo por terminado unilateralmente. d) Por las demás causales establecidas en la ley."),
        ("DÉCIMA QUINTA. - NOTIFICACIONES.", f"Toda notificación se dirigirá a las siguientes direcciones: EL CONTRATANTE: {datos.get('employer_address', '')}, email: {datos.get('employer_email', '')}. EL CONTRATISTA: {datos.get('contractor_address', '')}, email: {datos.get('contractor_email', '')}. Cualquier cambio deberá ser notificado por escrito."),
        ("DÉCIMA SEXTA. – CONFIDENCIALIDAD.", "EL CONTRATISTA se obliga a mantener bajo estricta reserva y confidencialidad toda la información que le sea suministrada por EL CONTRATANTE, y a no revelarla a terceros sin su consentimiento expreso y por escrito."),
        ("DÉCIMA SÉPTIMA. - PROPIEDAD INTELECTUAL.", "La titularidad de los derechos patrimoniales sobre cualquier obra o creación que surja de la ejecución de este contrato, pertenecerá en su totalidad al CONTRATANTE."),
        ("VIGÉSIMA QUINTA. - RESOLUCIÓN DE CONFLICTOS.", "Toda controversia o diferencia relativa a este contrato se resolverá por arreglo directo entre las partes. Si no es posible, se acudirá a un Tribunal de Arbitramento del Centro de Arbitraje y Conciliación de la Cámara de Comercio de Oriente Antioqueño, que decidirá en derecho.")
    ]
    
    for titulo, texto in clausulas:
        draw_paragraph_with_pagination(c, titulo.upper(), clausula_title_style)
        draw_paragraph_with_pagination(c, texto, clausula_style)


    # --- TEXTO FINAL Y FIRMAS ---
    texto_final_constancia = (
        "En constancia, se firma por las partes contratantes en dos (2) ejemplares del mismo tenor y valor, uno para cada una de ellas:"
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

    # Contratante
    c.drawString(1.5 * inch, firma_y_start, "_________________________________________")
    c.drawString(1.5 * inch, firma_y_start - 0.25 * inch, "POR EL CONTRATANTE")
    c.drawString(1.5 * inch, firma_y_start - 0.5 * inch, f"{datos.get('employer_name', '')}")

    # Contratista
    c.drawString(5 * inch, firma_y_start, "_________________________________________")
    c.drawString(5 * inch, firma_y_start - 0.25 * inch, "POR EL CONTRATISTA")
    c.drawString(5 * inch, firma_y_start - 0.5 * inch, f"{datos.get('contractor_name', '')}")

    add_page_number(c, page_number)
    
    # Añadir copyright al final de la página
    c.setFont("Helvetica-Bold", 8)
    c.drawRightString(letter[0] - 0.5 * inch, 0.5 * inch, "© HEBITECH copyright. All rights reserved")
    
    c.save()
    print(f"📄 PDF de Prestación de Servicios generado exitosamente en: {filepath}")

# Ejemplo de uso:
if __name__ == '__main__':
    datos_ejemplo_prestacion = {
        "contract_number": "PS-2025-015",
        "signature_date": "26/05/2025",
        "employer_name": "INGEURBANISMO S.A.S.",
        "employer_nit": "900.474.198-8",
        "legal_representative": "ELIANA MARIA ARBELAEZ ALZATE",
        "legal_representative_id": "1.038.407.657",
        "employer_address": "Carrera 51 # 49-21 Oficina 301, Rionegro",
        "employer_email": "juridico@ingeurbanismo.com",
        "contractor_name": "Juan David Pérez",
        "contractor_id": "1.123.456.789",
        "legal_representative_contractor": "No aplica",
        "legal_representative_contractor_id": "No aplica",
        "contractor_address": "Calle 10 # 43A-30, Medellín",
        "contractor_phone": "3101234567",
        "contractor_email": "juan.perez@consultor.com",
        "project_name": "Asesoría Estructural Proyecto Torres del Río",
        "project_city": "Rionegro, Antioquia",
        "value": "VEINTE MILLONES DE PESOS M/CTE ($20,000,000)",
        "payment_frequency": "Pagos mensuales de $5,000,000 contra entrega de informe de avance.",
        "advance_value": "No aplica",
        "contract_time": "Cuatro (4) meses",
        "start_date": "01/06/2025",
        "warranties_cum": "Póliza de cumplimiento por el 20% del valor del contrato.",
        "warranties_cal": "No aplica",
        "warranties_ant": "No aplica",
        "offer": "Propuesta de Servicios Profesionales del 15/05/2025",
        "special_observations": "El contratista deberá asistir a una reunión de seguimiento semanal."
    }
    generar_pdf_prestacion(datos_ejemplo_prestacion)
