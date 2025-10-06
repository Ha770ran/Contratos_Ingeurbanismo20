# Importaciones necesarias de ReportLab y otras utilidades
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
import os
import pandas as pd

def generar_pdf_otrosi(datos):
    """
    Genera un archivo PDF para un Otrosí de contrato.

    Args:
        datos (dict): Un diccionario que contiene las variables del Otrosí.
    """
    # Define el directorio de salida para los PDFs
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    # Define el nombre del archivo PDF
    nombre_archivo = f"Otrosi_{datos.get('contract_number', 'SNC')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    # Crea el objeto canvas para dibujar el PDF
    c = canvas.Canvas(filepath, pagesize=letter)
    
    # Inicializa el número de página
    page_number = 1

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---

    # Título centrado
    title = "OTROSÍ 1"
    c.setFont("Helvetica-Bold", 16)
    title_y = 750
    c.drawCentredString(letter[0] / 2.0, title_y, title.upper())

    # Espacio entre el título y la tabla
    space_between_title_and_table = 10
    table_start_y = title_y - space_between_title_and_table - 20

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
    
    # Estilo para las etiquetas en la tabla
    cell_style_label = ParagraphStyle(
        'CellLabel',
        parent=styles['BodyText'],
        fontSize=9,
        leading=11,
        fontName='Helvetica-Bold'
    )

    # Obtener datos del contrato original desde Excel
    contrato_original = obtener_datos_contrato_original(datos.get('contract_number', ''))
    
    # Datos para la tabla (primera página con 30 variables del contrato original)
    data_for_table = [
        [Paragraph("Número de Contrato:", cell_style_label), Paragraph(datos.get("contract_number", ""), cell_style_value)],
        [Paragraph("Nombre del Contratante:", cell_style_label), Paragraph(contrato_original.get("employer_name", ""), cell_style_value)],
        [Paragraph("NIT del Contratante:", cell_style_label), Paragraph(contrato_original.get("employer_nit", ""), cell_style_value)],
        [Paragraph("Nombre del Contratista:", cell_style_label), Paragraph(contrato_original.get("contractor_name", ""), cell_style_value)],
        [Paragraph("NIT/C.C. del Contratista:", cell_style_label), Paragraph(contrato_original.get("contractor_id", ""), cell_style_value)],
        [Paragraph("Objeto del Contrato Original:", cell_style_label), Paragraph(contrato_original.get("contract_object", ""), cell_style_value)],
        [Paragraph("Nombre del Proyecto:", cell_style_label), Paragraph(contrato_original.get("project_name", ""), cell_style_value)],
        [Paragraph("Ciudad del Proyecto:", cell_style_label), Paragraph(contrato_original.get("project_city", ""), cell_style_value)],
        [Paragraph("Valor del Contrato Original:", cell_style_label), Paragraph(contrato_original.get("value", ""), cell_style_value)],
        [Paragraph("Plazo Original:", cell_style_label), Paragraph(contrato_original.get("contract_time", ""), cell_style_value)],
        [Paragraph("Valor del Anticipo:", cell_style_label), Paragraph(contrato_original.get("advance_value", ""), cell_style_value)],
        [Paragraph("Póliza Cumplimiento:", cell_style_label), Paragraph(contrato_original.get("warranties_cum", ""), cell_style_value)],
        [Paragraph("Póliza Anticipo:", cell_style_label), Paragraph(contrato_original.get("warranties_ant", ""), cell_style_value)],
        [Paragraph("Póliza Calidad:", cell_style_label), Paragraph(contrato_original.get("warranties_cal", ""), cell_style_value)],
        [Paragraph("Póliza RCE:", cell_style_label), Paragraph(contrato_original.get("warranties_rce", ""), cell_style_value)],
        [Paragraph("Póliza Salarios:", cell_style_label), Paragraph(contrato_original.get("warranties_amp_sal", ""), cell_style_value)],
        [Paragraph("Otra Póliza:", cell_style_label), Paragraph(contrato_original.get("warranties_other", ""), cell_style_value)],
    ]

    # Crear la tabla con los datos
    table = Table(data_for_table, colWidths=[2.6 * inch, 4.4 * inch])

    # Estilo de la tabla
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#4A90E2")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F5F5F5")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.HexColor("#FFFFFF"), colors.HexColor("#F0F0F0")])
    ])
    table.setStyle(style)

    # Calcular ancho y alto de la tabla
    table_width, table_height = table.wrapOn(c, letter[0] - 2 * inch, letter[1])

    # Calcular posición X, Y para centrar la tabla
    x_position = (letter[0] - table_width) / 2
    y_position = table_start_y - table_height

    # Dibujar la tabla en el PDF
    table.drawOn(c, x_position, y_position)

    # --- PÁRRAFO INTRODUCTORIO DESPUÉS DE LA TABLA ---
    paragraph_y_position = y_position - 25

    # Estilos para párrafos
    clausula_style = ParagraphStyle(
        'Clausula',
        parent=styles['BodyText'],
        alignment=TA_JUSTIFY,
        fontSize=10,
        leading=12,
        spaceBefore=6,
        spaceAfter=6
    )

    clausula_title_style = ParagraphStyle(
        'ClausulaTitle',
        parent=clausula_style,
        fontName='Helvetica-Bold',
        spaceBefore=10,
        fontSize=10
    )

    intro_text = (
        "El presente OTROSÍ se celebra entre las partes que se identifican en la tabla anterior, "
        "con el fin de modificar y/o adicionar las siguientes cláusulas al contrato original:"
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

    # --- FUNCIÓN AUXILIAR PARA AÑADIR PÁRRAFOS Y MANEJAR SALTOS DE PÁGINA ---
    def draw_paragraph_with_pagination(canvas, text, style, y_start, pg_num_ref):
        nonlocal current_y_position
        nonlocal page_number
        
        p = Paragraph(text, style)
        p_width, p_height = p.wrapOn(canvas, letter[0] - 2 * inch, letter[1])

        if current_y_position - p_height < 1 * inch:
            add_page_number(canvas, page_number)
            canvas.showPage()
            page_number += 1
            current_y_position = letter[1] - 1 * inch
        
        current_y_position -= p_height
        p.drawOn(canvas, 1 * inch, current_y_position)
        return current_y_position

    # --- SEGUNDA PÁGINA: CLÁUSULAS DEL OTROSÍ ---

    # CLÁUSULA PRIMERA - OBJETO DEL OTROSÍ
    clausula_1_titulo = "PRIMERA. OBJETO DEL OTROSÍ:"
    clausula_1_texto = (
        f"Con relación el objeto del contrato original, el cual queda así: "
        f"{datos.get('contract_object', '[Objeto del Otrosí no especificado]')}. "
        f"Todas las demás condiciones del contrato original se mantienen vigentes."
    )
    draw_paragraph_with_pagination(c, clausula_1_titulo, clausula_title_style, current_y_position, page_number)
    draw_paragraph_with_pagination(c, clausula_1_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA SEGUNDA - VALOR DEL OTROSÍ
    clausula_2_titulo = "SEGUNDA. VALOR DEL OTROSÍ:"
    clausula_2_texto = (
        f"Con  relación  al valor del presente Otrosi, es de: "
        f"{datos.get('value', '[Valor del Otrosí no especificado]')}. "
        f"Este valor se suma al valor original del contrato."
    )
    draw_paragraph_with_pagination(c, clausula_2_titulo, clausula_title_style, current_y_position, page_number)
    draw_paragraph_with_pagination(c, clausula_2_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA TERCERA - DURACIÓN DEL OTROSÍ
    clausula_3_titulo = "TERCERA. DURACIÓN DEL OTROSÍ:"
    clausula_3_texto = (
        f"Con  relación  al plazo de ejecución del contrato, el cual queda en: "
        f"{datos.get('contract_time', '[Duración del Otrosí no especificada]')}. "
        f"Este plazo se suma al plazo original del contrato."
    )
    draw_paragraph_with_pagination(c, clausula_3_titulo, clausula_title_style, current_y_position, page_number)
    draw_paragraph_with_pagination(c, clausula_3_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA CUARTA - OBSERVACIONES ESPECIALES
    if datos.get('special_observations'):
        clausula_4_titulo = "CUARTA. OBSERVACIONES ESPECIALES:"
        clausula_4_texto = (
            f"Respecto a las siguientes observaciones especiales: "
            f"{datos.get('special_observations', '')}. "
            f"En caso de presentarse nuevas observaciones especiales estas complementan las del contrato original."
        )
        draw_paragraph_with_pagination(c, clausula_4_titulo, clausula_title_style, current_y_position, page_number)
        draw_paragraph_with_pagination(c, clausula_4_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA FINAL - VIGENCIA
    clausula_final_titulo = "QUINTA. VIGENCIA:"
    clausula_final_texto = (
        "El presente Otrosí forma parte integral del contrato original y tendrá la misma validez. "
        "En todo lo no previsto en este Otrosí, se aplicarán las cláusulas del contrato original."
    )
    draw_paragraph_with_pagination(c, clausula_final_titulo, clausula_title_style, current_y_position, page_number)
    draw_paragraph_with_pagination(c, clausula_final_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA SEXTA - RECONOCIMIENTO DEL DIRECTOR DE OBRA
    clausula_6_titulo = "SEXTA. RECONOCIMIENTO DEL DIRECTOR DE OBRA:"
    clausula_6_texto = (
        "El Director de obra del CONTRATANTE reconoce e informa que el CONTRATISTA a la fecha NO presenta reclamaciones, "
        "quejas, reclamos, demandas o siniestro respecto al desarrollo del contrato, o cualquier novedad que afecten las garantías."
    )
    draw_paragraph_with_pagination(c, clausula_6_titulo, clausula_title_style, current_y_position, page_number)
    draw_paragraph_with_pagination(c, clausula_6_texto, clausula_style, current_y_position, page_number)

    # CLÁUSULA SÉPTIMA - MANIFESTACIÓN DEL CONTRATISTA
    clausula_7_titulo = "SÉPTIMA. MANIFESTACIÓN DEL CONTRATISTA:"
    clausula_7_texto = (
        "El CONTRATISTA manifiesta a la fecha, que no tiene reclamación, queja, demanda, problema o novedad alguna contra el "
        "CONTRATANTE, y reconoce que todas las obligaciones del CONTRATANTE han sido cumplidas a satisfacción del CONTRATISTA."
    )
    draw_paragraph_with_pagination(c, clausula_7_titulo, clausula_title_style, current_y_position, page_number)
    draw_paragraph_with_pagination(c, clausula_7_texto, clausula_style, current_y_position, page_number)

    # --- FIRMAS ---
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
    c.drawString(1 * inch, firma_y_start, "_________________________________________")
    c.drawString(1 * inch, firma_y_start - 0.25 * inch, "FIRMA DEL CONTRATANTE")
    c.drawString(1 * inch, firma_y_start - 0.5 * inch, f"{contrato_original.get('employer_name', '')}")
    c.drawString(1 * inch, firma_y_start - 0.75 * inch, f"Rep. Legal: {contrato_original.get('legal_representative', '')}")
    c.drawString(1 * inch, firma_y_start - 1.0 * inch, f"C.C. No.: {contrato_original.get('legal_representative_id', '')}")

    # Contratista
    c.drawString(5 * inch, firma_y_start, "_________________________________________")
    c.drawString(5 * inch, firma_y_start - 0.25 * inch, "FIRMA DEL CONTRATISTA")
    c.drawString(5 * inch, firma_y_start - 0.5 * inch, f"{contrato_original.get('contractor_name', '')}")
    c.drawString(5 * inch, firma_y_start - 0.75 * inch, f"Rep. Legal: {contrato_original.get('legal_representative_contractor', '')}")
    c.drawString(5 * inch, firma_y_start - 1.0 * inch, f"C.C. No.: {contrato_original.get('legal_representative_contractor_id', '')}")

    # Director de Obra (tercera firma)
    director_y_start = firma_y_start - 1.75 * inch
    if director_y_start < 1.5 * inch:
        add_page_number(c, page_number)
        c.showPage()
        page_number += 1
        director_y_start = letter[1] - 2.0 * inch
        c.setFont("Helvetica", 10)
    c.drawString(3 * inch, director_y_start, "_________________________________________")
    c.drawString(3 * inch, director_y_start - 0.25 * inch, "FIRMA DIRECTOR DE OBRA")

    # Añadir número de página final
    add_page_number(c, page_number)
    
    # Añadir copyright al final de la página
    c.setFont("Helvetica-Bold", 8)
    c.drawRightString(letter[0] - 0.5 * inch, 0.5 * inch, "© HEBITECH copyright. All rights reserved")

    # Guardar el PDF
    c.save()
    print(f"📄 PDF del Otrosí generado exitosamente en: {filepath}")

def obtener_datos_contrato_original(numero_contrato):
    """
    Obtiene los datos del contrato original desde el archivo Excel.
    
    Args:
        numero_contrato (str): Número del contrato a buscar.
    
    Returns:
        dict: Diccionario con los datos del contrato original.
    """
    excel_file = "contracts.xlsx"
    try:
        if os.path.exists(excel_file):
            df = pd.read_excel(excel_file)
            # Buscar el contrato por número
            contrato = df[df['contract_number'] == numero_contrato]
            if not contrato.empty:
                # Convertir todos los valores a string para evitar errores de tipo
                datos_contrato = contrato.iloc[0].to_dict()
                # Limpiar valores NaN y convertir a string
                for key, value in datos_contrato.items():
                    if pd.isna(value):
                        datos_contrato[key] = ""
                    else:
                        datos_contrato[key] = str(value)
                return datos_contrato
    except Exception as e:
        print(f"Error al leer el contrato original: {e}")
    
    # Retornar diccionario vacío si no se encuentra el contrato
    return {}

# Ejemplo de uso:
if __name__ == '__main__':
    datos_ejemplo_otrosi = {
        "contract_number": "OC-2024-001",
        "contract_object": "Modificación del alcance para incluir la construcción de un muro perimetral adicional de 50 metros lineales.",
        "value": "Dos Millones de Pesos M/CTE ($2.000.000)",
        "contract_time": "Quince (15) días calendario adicionales.",
        "special_observations": "El muro debe construirse con materiales de primera calidad y seguir las especificaciones técnicas adjuntas."
    }
    generar_pdf_otrosi(datos_ejemplo_otrosi)