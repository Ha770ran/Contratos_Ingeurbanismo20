# Importaciones necesarias de ReportLab y otras utilidades
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
import os
from datetime import datetime

def generar_pdf_orden_servicio(datos):
    """
    Genera un archivo PDF para una Orden de Servicio.

    Args:
        datos (dict): Un diccionario que contiene las variables de la orden de servicio.
    """
    # Define el directorio de salida para los PDFs
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    # Define el nombre del archivo PDF
    nombre_archivo = f"Orden_Servicio_{datos.get('contractor_name', 'SNC').replace(' ', '_')}_{datos.get('signature_date', '')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    # Crea el objeto canvas
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter

    # --- TÍTULO ---
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2.0, height - 1 * inch, "ORDEN DE PRESTACIÓN DE SERVICIOS")

    # --- Estilos de Párrafo ---
    styles = getSampleStyleSheet()
    # Estilo para texto normal y justificado
    style_body = ParagraphStyle(
        'Body',
        parent=styles['BodyText'],
        alignment=TA_JUSTIFY,
        fontSize=10,
        leading=12
    )
    # Estilo para etiquetas en negrilla dentro de la tabla
    style_label = ParagraphStyle(
        'Label',
        parent=style_body,
        fontName='Helvetica-Bold'
    )
    # Estilo para títulos de sección (CONTRATANTE, CONTRATISTA, etc.)
    style_section_title = ParagraphStyle(
        'SectionTitle',
        parent=styles['h2'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        alignment=TA_LEFT
    )

    # --- Tablas de Datos ---
    # Tabla de CONTRATANTE
    data_contratante = [
        [Paragraph('FECHA DEL CONTRATO', style_label), Paragraph(datos.get('contract_date', ''), style_body)],
        [Paragraph('RAZÓN SOCIAL', style_label), Paragraph(datos.get('employer_name', ''), style_body)],
        [Paragraph('NIT', style_label), Paragraph(datos.get('employer_nit', ''), style_body)],
        [Paragraph('REPRESENTANTE LEGAL', style_label), Paragraph(datos.get('legal_representative', ''), style_body)],
        [Paragraph('CEDULA REPRESENTANTE LEGAL', style_label), Paragraph(datos.get('legal_representative_id', ''), style_body)],
        [Paragraph('DOMICILIO', style_label), Paragraph(datos.get('employer_address', ''), style_body)],
    ]
    table_contratante = Table(data_contratante, colWidths=[2.5 * inch, 4.5 * inch])
    table_contratante.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))

    # Tabla de CONTRATISTA
    data_contratista = [
        [Paragraph('RAZÓN SOCIAL', style_label), Paragraph(datos.get('contractor_name', ''), style_body)],
        [Paragraph('NIT', style_label), Paragraph(datos.get('contractor_id', ''), style_body)],
        [Paragraph('REPRESENTANTE LEGAL', style_label), Paragraph(datos.get('legal_representative_contractor', ''), style_body)],
        [Paragraph('CEDULA REPRESENTANTE LEGAL', style_label), Paragraph(datos.get('legal_representative_contractor_id', ''), style_body)],
        [Paragraph('DOMICILIO', style_label), Paragraph(datos.get('contractor_address', ''), style_body)],
        [Paragraph('TELEFONO', style_label), Paragraph(datos.get('contractor_phone', ''), style_body)],
        [Paragraph('EMAIL', style_label), Paragraph(datos.get('contractor_email', ''), style_body)],
    ]
    table_contratista = Table(data_contratista, colWidths=[2.5 * inch, 4.5 * inch])
    table_contratista.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    
    # Tabla de DATOS DEL CONTRATO
    data_contrato = [
        [Paragraph('OBJETO', style_label), Paragraph(datos.get('contract_object', ''), style_body)],
        [Paragraph('NOMBRE DEL PROYECTO', style_label), Paragraph(datos.get('project_name', ''), style_body)],
        [Paragraph('CIUDAD O LUGAR DEL PROYECTO', style_label), Paragraph(datos.get('project_city', ''), style_body)],
        [Paragraph('ALCANCE', style_label), Paragraph ("El Contratista realizara todas las actividades relacionadas con el objeto del contrato, de forma profesional, con la debida diligencia, etica, responsabilidad y empeño. Ademas se tendran en cuenta las actividades mencionadas en la preorden que hace parte del presente documento.", style_body)],
        [Paragraph('PLAZO', style_label), Paragraph(datos.get('contract_time', ''), style_body)],
        [Paragraph('VALOR', style_label), Paragraph(datos.get('value', ''), style_body)],
        [Paragraph('FORMA DE PAGO', style_label), Paragraph(datos.get('payment_frequency', ''), style_body)],
        [Paragraph('OFERTA O COTIZACIÒN', style_label), Paragraph(datos.get('offer', ''), style_body)],
        [Paragraph('OBSERVACIONES ESPECIALES', style_label), Paragraph(datos.get('special_observations', ''), style_body)],
        [Paragraph('ASUNCIÓN DE OBLIGACIONES LABORALES', style_label), Paragraph("El Contratista deja expresa constancia de que asumirá los costos laborales y de honorarios del personal que disponga para el cabal cumplimiento del contrato. De igual forma deja claro que no existe vínculo o relación laboral alguna entre EL CONTRATANTE y El CONTRATISTA.", style_body)],
        [Paragraph('SEGURIDAD SOCIAL', style_label), Paragraph("No existirá responsabilidad por parte del CONTRATANTE en materia de seguridad social o cubrimiento de riesgos por los servicios que presta El CONTRATISTA, así como por el pago de los aportes de salud, pensiones, riesgos profesionales, cajas de compensación, SENA e ICBF, que deberá realizar El CONTRATISTA de acuerdo a su actividad laboral.", style_body)],
        [Paragraph('CONTROVERSIAS', style_label), Paragraph("Cualquier controversia entre las partes, será resuelta mediante arreglo directo y en caso de persistir la diferencia por amigable composición y posteriormente se acudirá a la justicia ordinaria.", style_body)],
    ]
    table_contrato_datos = Table(data_contrato, colWidths=[2.5 * inch, 4.5 * inch])
    table_contrato_datos.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))

    # --- Dibujar las tablas y títulos en el PDF ---
    y_position = height - 1.5 * inch

    # Sección Contratante
    title_contratante = Paragraph("<b>DATOS DEL CONTRATANTE</b>", style_section_title)
    w, h = title_contratante.wrapOn(c, width - 2 * inch, height)
    title_contratante.drawOn(c, 0.75 * inch, y_position)
    y_position -= h + 5
    
    w, h = table_contratante.wrapOn(c, width - 2 * inch, height)
    table_contratante.drawOn(c, 0.75 * inch, y_position - h)
    y_position -= h + 20 # Espacio extra
    
    # Sección Contratista
    title_contratista = Paragraph("<b>DATOS DEL CONTRATISTA</b>", style_section_title)
    w, h = title_contratista.wrapOn(c, width - 2 * inch, height)
    title_contratista.drawOn(c, 0.75 * inch, y_position)
    y_position -= h + 5

    w, h = table_contratista.wrapOn(c, width - 2 * inch, height)
    table_contratista.drawOn(c, 0.75 * inch, y_position - h)
    y_position -= h + 20

    # Sección Datos del Contrato
    title_datos_contrato = Paragraph("<b>DATOS DEL CONTRATO</b>", style_section_title)
    w, h = title_datos_contrato.wrapOn(c, width - 2 * inch, height)
    title_datos_contrato.drawOn(c, 0.75 * inch, y_position)
    y_position -= h + 5

    w, h = table_contrato_datos.wrapOn(c, width - 2 * inch, height)
    if y_position - h < 1 * inch: # Si la tabla no cabe, nueva página
        c.showPage()
        y_position = height - 1 * inch
    
    table_contrato_datos.drawOn(c, 0.75 * inch, y_position - h)
    y_position -= h + 40 # Espacio para las firmas

    # --- FIRMAS ---
    if y_position < 3 * inch: # Si no hay espacio para las firmas, nueva página
        c.showPage()
        y_position = height - 1 * inch

    signature_text = (
        f"Se firma en Rionegro, Antioquia, a los {datetime.now().day} días del mes de {datetime.now().strftime('%B')} de {datetime.now().year}, "
        "en dos (2) copias originales y de idéntico valor probatorio."
    )
    p_signature_text = Paragraph(signature_text, style_body)
    w, h = p_signature_text.wrapOn(c, width - 2 * inch, height)
    p_signature_text.drawOn(c, 0.75 * inch, y_position)
    y_position -= h + 1.5 * inch # Más espacio para las líneas de firma

    c.setFont("Helvetica", 10)
    # Firma Contratante
    c.drawString(1 * inch, y_position, "___________________________________")
    c.drawString(1 * inch, y_position - 15, "CONTRATANTE")
    c.drawString(1 * inch, y_position - 30, datos.get('employer_name', ''))
    c.drawString(1 * inch, y_position - 45, f"NIT: {datos.get('employer_nit', '')}")

    # Firma Contratista
    c.drawString(5 * inch, y_position, "___________________________________")
    c.drawString(5 * inch, y_position - 15, "CONTRATISTA")
    c.drawString(5 * inch, y_position - 30, datos.get('contractor_name', ''))
    c.drawString(5 * inch, y_position - 45, f"NIT/C.C.: {datos.get('contractor_id', '')}")

    # Añadir copyright al final de la página
    c.setFont("Helvetica-Bold", 8)
    c.drawRightString(letter[0] - 0.5 * inch, 0.5 * inch, "© HEBITECH copyright. All rights reserved")

    # Guardar el PDF
    c.save()
    print(f"📄 Orden de Servicio generada exitosamente en: {filepath}")

# Ejemplo de uso (puedes comentar esto si lo llamas desde app.py)
if __name__ == '__main__':
    # Datos de ejemplo para probar la generación del PDF
    datos_ejemplo_orden = {
        'employer_name': 'CONJUNTO HABITACIONAL LOTUS CASAS PROPIEDAD HORIZONTAL',
        'legal_representative': 'WBEIMAR AURELIO GUZMÁN VALENCIA',
        'employer_nit': '901.195.881',
        'employer_address': 'Calle 42A #7985, Rionegro, Antioquia',
        'contractor_name': 'ALCORES DEL RIO PH',
        'legal_representative_contractor': 'WBEIMAR GUZMAN VALENCIA',
        'contractor_id': '901709804-8',
        'contractor_address': 'Rionegro, Antioquia',
        'signature_date': datetime.now().strftime('%d/%m/%Y'),
        'contract_object': 'Prestación de servicio para asesoría y elaboración de documento anexo al reglamento de propiedad horizontal respecto al manual de convivencia, manual mantenimiento fachadas, modificaciones al régimen sancionatorio del reglamento y otras consideraciones informadas por el Contratante. El Contratista también participara en la reunión de asamblea general ordinaria de propietarios que celebre el contratante en la fecha que estipule y actuara como vocero consejero del conjunto residencial',
        'scope': 'El contratista velará por la fuerza vinculante del documento anexo al reglamento de propiedad horizontal y la obligatoriedad del mismo, siempre y cuando sea previamente aprobado por la asamblea general de propietarios.',
        'contract_time': 'Dos (2) meses',
        'value': 'UN MILLÓN DOSCIENTOS MIL PESOS M/CTE ($1.200.000)',
        'payment_frequency': 'Anticipo del 50% ($600.000) a la firma. Saldo del 50% ($600.000) a los 5 días de presentado el servicio a satisfacción.',
    }
    generar_pdf_orden_servicio(datos_ejemplo_orden)
