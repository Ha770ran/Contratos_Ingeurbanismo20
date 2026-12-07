# pdf_generators/otrosi_pdf.py
"""Generador del Otrosí a un contrato existente, en PDF (ReportLab)."""

import os

import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from pdf_generators.pdf_theme import (
    PageCursor,
    usar_paleta_default,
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


def generar_pdf_otrosi(datos):
    """
    Genera el PDF de un Otrosí a un contrato existente.

    Args:
        datos (dict): Variables del Otrosí recolectadas desde el formulario web.
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    numero_contrato = datos.get("contract_number", "")
    # Número consecutivo del Otrosí (1, 2, 3, ...). Si no se indica, se omite del nombre.
    otrosi_num = str(datos.get("otrosi_num", "") or "").strip()
    sufijo = f"_{otrosi_num}" if otrosi_num else ""
    nombre_archivo = f"Otrosi_{numero_contrato or 'SNC'}{sufijo}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    usar_paleta_default()  # el Otrosí no lleva marca: siempre paleta por defecto
    styles = get_styles()
    # Título/referencia con el número de Otrosí cuando está disponible.
    etiqueta_otrosi = f"Otrosí No. {otrosi_num}" if otrosi_num else "Otrosí"
    doc_ref = f"{etiqueta_otrosi} al Contrato No. {numero_contrato or 'S/N'}"

    contrato_original = obtener_datos_contrato_original(numero_contrato)

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES DEL CONTRATO ORIGINAL ---
    draw_document_header(c, cursor, f"{etiqueta_otrosi} al Contrato No. {numero_contrato or 'S/N'}")

    data_for_table = [
        ("Número de Contrato:", numero_contrato),
        ("Nombre del Contratante:", contrato_original.get("employer_name", "")),
        ("NIT del Contratante:", contrato_original.get("employer_nit", "")),
        ("Nombre del Contratista:", contrato_original.get("contractor_name", "")),
        ("NIT/C.C. del Contratista:", contrato_original.get("contractor_id", "")),
        ("Objeto del Contrato Original:", contrato_original.get("contract_object", "")),
        ("Nombre del Proyecto:", contrato_original.get("project_name", "")),
        ("Ciudad del Proyecto:", contrato_original.get("project_city", "")),
        ("Valor del Contrato Original:", contrato_original.get("value", "")),
        ("Plazo Original:", contrato_original.get("contract_time", "")),
        ("Valor del Anticipo:", contrato_original.get("advance_value", "")),
        ("Póliza de Cumplimiento:", contrato_original.get("warranties_cum", "")),
        ("Póliza de Anticipo:", contrato_original.get("warranties_ant", "")),
        ("Póliza de Calidad:", contrato_original.get("warranties_cal", "")),
        ("Póliza RCE:", contrato_original.get("warranties_rce", "")),
        ("Póliza de Salarios:", contrato_original.get("warranties_amp_sal", "")),
        ("Otras Pólizas:", contrato_original.get("warranties_other", "")),
    ]
    tabla = variable_table(data_for_table, col_widths=[2.6 * inch, 4.4 * inch])
    draw_table_flowing(c, cursor, tabla, doc_ref)

    intro_text = (
        "El presente Otrosí se celebra entre las partes que se identifican en la tabla anterior, con el fin "
        "de modificar y/o adicionar las siguientes cláusulas al contrato original."
    )
    draw_paragraph(c, cursor, intro_text, styles["intro"], doc_ref)

    # --- PÁGINA 2: CLÁUSULAS DEL OTROSÍ ---
    new_page(c, cursor, doc_ref)

    contract_object = datos.get("contract_object", "[Objeto del Otrosí no especificado]")
    value = datos.get("value", "[Valor del Otrosí no especificado]")
    contract_time = datos.get("contract_time", "[Duración del Otrosí no especificada]")
    special_observations = datos.get("special_observations", "")

    # ¿Se adiciona valor al Otrosí? Define la redacción de la cláusula SEGUNDA.
    adiciona_valor = str(datos.get("adiciona_valor", "si")).strip().lower()
    if adiciona_valor == "no":
        texto_valor = (
            "No se adicionó valor a este otrosí. En consecuencia, el valor del contrato original se "
            "mantiene sin modificación alguna con ocasión del presente Otrosí."
        )
    else:
        # Formatea el número plano a "$ 5.000.000 (CINCO MILLONES DE PESOS M/CTE)".
        # Si ya viniera formateado o no fuese numérico, formatear_moneda lo deja igual.
        value_fmt = formatear_moneda(value)
        texto_valor = (
            f"En relación con el valor del presente Otrosí, este corresponde a: {value_fmt}. El presente valor se "
            f"adiciona al valor inicialmente pactado en el contrato original."
        )

    clausulas = [
        (
            "PRIMERA. OBJETO DEL OTROSÍ:",
            f"En relación con el objeto del contrato original, este queda así: {contract_object}. Todas las "
            f"demás condiciones del contrato original se mantienen vigentes.",
        ),
        (
            "SEGUNDA. VALOR DEL OTROSÍ:",
            texto_valor,
        ),
        (
            "TERCERA. DURACIÓN DEL OTROSÍ:",
            f"En relación con el plazo de ejecución del contrato, este queda en: {contract_time}. El presente "
            f"plazo se adiciona al plazo inicialmente pactado en el contrato original.",
        ),
    ]

    if special_observations:
        clausulas.append(
            (
                "CUARTA. OBSERVACIONES ESPECIALES:",
                f"Respecto a las siguientes observaciones especiales: {special_observations}. En caso de "
                f"presentarse nuevas observaciones especiales, estas complementan las del contrato original.",
            )
        )

    clausulas.append(
        (
            "QUINTA. VIGENCIA:",
            "El presente Otrosí forma parte integral del contrato original y tendrá la misma validez. En todo "
            "lo no previsto en este Otrosí, se aplicarán las cláusulas del contrato original.",
        )
    )
    clausulas.append(
        (
            "SEXTA. RECONOCIMIENTO DEL DIRECTOR DE OBRA:",
            "El Director de Obra de EL CONTRATANTE reconoce e informa que, a la fecha, EL CONTRATISTA no "
            "presenta reclamaciones, quejas, demandas o siniestros relacionados con el desarrollo del "
            "contrato, ni novedad alguna que afecte las garantías constituidas.",
        )
    )
    clausulas.append(
        (
            "SÉPTIMA. MANIFESTACIÓN DEL CONTRATISTA:",
            "EL CONTRATISTA manifiesta que, a la fecha, no tiene reclamación, queja, demanda ni novedad alguna "
            "contra EL CONTRATANTE, y reconoce que todas las obligaciones de este han sido cumplidas a su "
            "entera satisfacción.",
        )
    )

    for titulo, texto in clausulas:
        draw_clause(c, cursor, titulo, texto, styles, doc_ref)

    # --- FIRMAS (Contratante, Contratista y Director de Obra) ---
    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 1.9 * inch,
                "role": "FIRMA DEL CONTRATANTE",
                "lines": [
                    contrato_original.get("employer_name", ""),
                    f"Rep. Legal: {contrato_original.get('legal_representative', '')}",
                    f"C.C. No.: {contrato_original.get('legal_representative_id', '')}",
                ],
            },
            {
                "x_center": page_width - 1.9 * inch,
                "role": "FIRMA DEL CONTRATISTA",
                "lines": [
                    contrato_original.get("contractor_name", ""),
                    f"Rep. Legal: {contrato_original.get('legal_representative_contractor', '')}",
                    f"C.C. No.: {contrato_original.get('legal_representative_contractor_id', '')}",
                ],
            },
        ],
        doc_ref,
    )
    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": page_width / 2.0,
                "role": "FIRMA DEL DIRECTOR DE OBRA",
                "lines": [],
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"PDF del Otrosí generado exitosamente en: {filepath}")


def obtener_datos_contrato_original(numero_contrato):
    """
    Obtiene los datos del contrato original desde contracts.xlsx.

    Args:
        numero_contrato (str): Número del contrato a buscar.

    Returns:
        dict: Datos del contrato original (vacío si no se encuentra).
    """
    excel_file = "contracts.xlsx"
    try:
        if os.path.exists(excel_file):
            df = pd.read_excel(excel_file)
            df["contract_number"] = df["contract_number"].astype(str).str.strip()
            contrato = df[df["contract_number"] == str(numero_contrato).strip()]
            if not contrato.empty:
                datos_contrato = contrato.iloc[0].to_dict()
                for key, value in datos_contrato.items():
                    datos_contrato[key] = "" if pd.isna(value) else str(value)
                return datos_contrato
    except Exception as e:
        print(f"Error al leer el contrato original: {e}")

    return {}


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
    datos_ejemplo_otrosi = {
        "contract_number": "OC-2024-001",
        "contract_object": "Modificación del alcance para incluir la construcción de un muro perimetral adicional de 50 metros lineales.",
        "value": "Dos Millones de Pesos M/CTE ($2.000.000)",
        "contract_time": "Quince (15) días calendario adicionales.",
        "special_observations": "El muro debe construirse con materiales de primera calidad y seguir las especificaciones técnicas adjuntas.",
    }
    generar_pdf_otrosi(datos_ejemplo_otrosi)
