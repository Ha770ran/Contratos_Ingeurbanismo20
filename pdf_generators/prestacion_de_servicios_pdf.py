# pdf_generators/prestacion_de_servicios_pdf.py
"""Generador del Contrato de Prestación de Servicios Profesionales en PDF (ReportLab)."""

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


# ---------------------------------------------------------------------------
# Cláusula Décima Tercera (Garantías): textos jurídicos estándar de la minuta.
# Cada línea de cobertura usa el valor diligenciado por el usuario en el bloque
# "Pólizas y Garantías"; si el campo viene vacío, se cae a estos textos estándar
# para que la cláusula quede SIEMPRE jurídicamente completa.
# ---------------------------------------------------------------------------
_POLIZA_DEF_CUMPLIMIENTO = "Si, por el 20% valor del contrato, por el termino de duración del contrato."
_POLIZA_DEF_ANTICIPO = "Si por el 100% valor del anticipo, por el termino de duración del contrato"
_POLIZA_DEF_SALARIOS = (
    "Si, por el 10% valor del contrato por el termino de duración del contrato y 3 años "
    "más desde finalizado el contrato."
)
_POLIZA_DEF_RCE = (
    "Si por el 20% valor del contrato por el tiempo del contrato y 2 meses mas finalizado "
    "el contrato"
)
_POLIZA_DEF_CALIDAD = (
    "Si, por el 20% valor del contrato por el tiempo de 2 años contados desde finalizado "
    "el contrato"
)
# Texto FIJO de la cobertura "Otras": beneficiario (ROMBO ESCARLATA SAS) y agencia
# (Blin Seguros Ltda.). Es contenido obligatorio: siempre debe aparecer.
_POLIZA_OTRAS_FIJO = (
    "EL CONTRATISTA constituirá a favor de ROMBO ESCARLATA SAS las siguientes pólizas con una "
    "compañía de seguros legalmente autorizada para funcionar en Colombia bajo la matriz de "
    "Grandes beneficiarios y aceptada por EL CONTRATANTE con su respectivo recibo de paz y "
    "salvo, las pólizas se deberán emitir con la Agencia Blin Seguros Ltda."
)
# Valores que, escritos en "Otras Pólizas", se consideran "sin diligenciar".
_OTRAS_SIN_VALOR = {"", "nan", "none", "no aplica", "n/a", "na"}


def _texto_poliza(valor, por_defecto):
    """Devuelve el texto de una cobertura: el valor diligenciado por el usuario si lo
    hay, o el texto jurídico estándar ('por_defecto') cuando el campo viene vacío.

    Evita 'None'/'nan' en el PDF (seguridad frente a None/KeyError en ReportLab).
    """
    s = ("" if valor is None else str(valor)).strip()
    return s if s and s.lower() not in ("nan", "none") else por_defecto


def generar_pdf_prestacion(datos):
    """
    Genera el PDF del Contrato de Prestación de Servicios Profesionales.

    Args:
        datos (dict): Variables del contrato recolectadas desde el formulario web.
    """
    output_dir = os.path.join(os.getcwd(), "pdfs")
    os.makedirs(output_dir, exist_ok=True)

    nombre_archivo = f"Contrato_Prestacion_Servicios_{datos.get('contract_number', 'SNC')}.pdf"
    filepath = os.path.join(output_dir, nombre_archivo)

    c = canvas.Canvas(filepath, pagesize=letter)
    page_width, page_height = letter
    cursor = PageCursor(page_width, page_height)
    # Paleta y logo según el contratante (grafito INGEURBANISMO / carmín ROMBO / azul por defecto).
    logo_marca = activar_paleta_por_contratante(datos.get("employer_name", ""))
    styles = get_styles()
    doc_ref = f"Contrato de Prestación de Servicios No. {datos.get('contract_number', 'S/N')}"

    # Montos formateados a moneda + letras (p. ej. "$ 20.000.000 (VEINTE MILLONES DE PESOS M/CTE)")
    value_fmt = formatear_moneda(datos.get("value", ""))
    advance_value_fmt = formatear_moneda(datos.get("advance_value", ""))

    # Tipo de persona del contratista: 'natural' ajusta la redacción (sin representante legal).
    es_natural = str(datos.get("contractor_person_type", "")).strip().lower() == "natural"

    # --- PÁGINA 1: TÍTULO Y TABLA DE VARIABLES ---
    draw_document_header(c, cursor, "Contrato de Prestación de Servicios Profesionales", doc_ref, logo_path=logo_marca)

    data_for_table = [
        ("Número de Contrato:", datos.get("contract_number", "")),
        ("Fecha de Firma del Contrato:", datos.get("signature_date", "")),
        ("Nombre del Contratante:", datos.get("employer_name", "")),
        ("NIT del Contratante:", datos.get("employer_nit", "")),
        ("Representante Legal del Contratante:", datos.get("legal_representative", "")),
        ("C.C. Representante Legal Contratante:", datos.get("legal_representative_id", "")),
        ("Dirección del Contratante:", datos.get("employer_address", "")),
        ("Correo Electrónico del Contratante:", datos.get("employer_email", "")),
        ("Nombre del Contratista:", datos.get("contractor_name", "")),
        ("NIT/C.C. del Contratista:", datos.get("contractor_id", "")),
        ("Representante Legal del Contratista:", datos.get("legal_representative_contractor", "")),
        ("C.C. Representante Legal Contratista:", datos.get("legal_representative_contractor_id", "")),
        ("Dirección del Contratista:", datos.get("contractor_address", "")),
        ("Teléfono del Contratista:", datos.get("contractor_phone", "")),
        ("Correo Electrónico del Contratista:", datos.get("contractor_email", "")),
        ("Objeto del Contrato:", datos.get("contract_object", "")),
        ("Nombre del Proyecto:", datos.get("project_name", "")),
        ("Ciudad del Proyecto:", datos.get("project_city", "")),
        ("Valor del Contrato:", value_fmt),
        ("Forma de Pago:", datos.get("payment_frequency", "")),
        ("Duración del Contrato:", datos.get("contract_time", "")),
        ("Fecha de Inicio del Contrato:", datos.get("start_date", "")),
        ("Fecha de Finalización del Contrato:", datos.get("end_date", "")),
        ("Valor del Anticipo:", advance_value_fmt),
        ("Póliza de Cumplimiento:", datos.get("warranties_cum", "")),
        ("Póliza de Calidad:", datos.get("warranties_cal", "")),
        ("Póliza de Anticipo:", datos.get("warranties_ant", "")),
        ("Póliza de Amparo de Salarios y Prestaciones Sociales:", datos.get("warranties_amp_sal", "")),
        ("Póliza de Responsabilidad Civil Extracontractual:", datos.get("warranties_rce", "")),
        ("Oferta:", datos.get("offer", "")),
        ("Observaciones Especiales:", datos.get("special_observations", "")),
    ]
    if es_natural:
        # Persona natural: sin representante legal; la identificación es la cédula del contratista.
        _sin_rep = {"Representante Legal del Contratista:", "C.C. Representante Legal Contratista:"}
        data_for_table = [
            ("C.C. del Contratista:" if lbl == "NIT/C.C. del Contratista:" else lbl, val)
            for (lbl, val) in data_for_table if lbl not in _sin_rep
        ]
    tabla = variable_table(data_for_table, col_widths=[2.6 * inch, 4.4 * inch])
    draw_table_flowing(c, cursor, tabla, doc_ref)

    intro_text = (
        "El presente contrato de prestación de servicios profesionales se regirá por las cláusulas "
        "consignadas en este documento y, en lo no previsto en ellas, por la ley colombiana, celebrándose "
        "entre las partes que se identifican a continuación."
    )
    draw_paragraph(c, cursor, intro_text, styles["intro"], doc_ref)

    employer_name = datos.get("employer_name", "")
    employer_nit = datos.get("employer_nit", "")
    legal_representative = datos.get("legal_representative", "")
    legal_representative_id = datos.get("legal_representative_id", "")
    contractor_name = datos.get("contractor_name", "")
    contractor_id = datos.get("contractor_id", "")
    project_city = datos.get("project_city", "")

    partes_text = (
        f"<b>I. PARTES</b><br/><b>EL CONTRATANTE:</b> {employer_name}, identificado con NIT "
        f"{employer_nit}, representado legalmente por {legal_representative}, mayor de edad e identificado "
        f"con cédula de ciudadanía No. {legal_representative_id}, con domicilio principal en el municipio de "
        f"Rionegro. Y, por la otra parte, <b>EL CONTRATISTA:</b> {contractor_name}, identificado con NIT/C.C. "
        f"{contractor_id}, con domicilio principal en {project_city}. Las partes han decidido celebrar el "
        f"presente contrato de prestación de servicios."
    )
    draw_paragraph(c, cursor, partes_text, styles["clause_body"], doc_ref)

    # --- CLÁUSULAS DEL CONTRATO (flujo continuo, sin salto de página forzado) ---
    # No se fuerza un salto de página: las cláusulas fluyen de forma natural a
    # continuación de la portada y saltan de hoja solo cuando el contenido no cabe.
    cursor.y -= 4

    contract_object = datos.get("contract_object", "[Objeto no especificado]")
    contract_time = datos.get("contract_time", "[Duración no especificada]")
    start_date = datos.get("start_date", "[Fecha de inicio no especificada]")
    end_date = datos.get("end_date", "[Fecha de finalización no especificada]")
    value = value_fmt or "[Valor no especificado]"
    payment_frequency = datos.get("payment_frequency", "[Forma de pago no especificada]")
    # Coberturas de la Cláusula Décima Tercera: valor diligenciado o texto estándar de la minuta.
    poliza_cumplimiento = _texto_poliza(datos.get("warranties_cum"), _POLIZA_DEF_CUMPLIMIENTO)
    poliza_anticipo = _texto_poliza(datos.get("warranties_ant"), _POLIZA_DEF_ANTICIPO)
    poliza_salarios = _texto_poliza(datos.get("warranties_amp_sal"), _POLIZA_DEF_SALARIOS)
    poliza_rce = _texto_poliza(datos.get("warranties_rce"), _POLIZA_DEF_RCE)
    poliza_calidad = _texto_poliza(datos.get("warranties_cal"), _POLIZA_DEF_CALIDAD)
    # "Otras": texto fijo (beneficiario + agencia); se anexa el detalle del usuario solo si aporta algo.
    _otras_extra = ("" if datos.get("warranties_other") is None else str(datos.get("warranties_other"))).strip()
    poliza_otras = _POLIZA_OTRAS_FIJO
    if _otras_extra and _otras_extra.lower() not in _OTRAS_SIN_VALOR:
        poliza_otras = f"{_POLIZA_OTRAS_FIJO} Adicionalmente: {_otras_extra}."
    employer_address = datos.get("employer_address", "")
    employer_email = datos.get("employer_email", "")
    contractor_address = datos.get("contractor_address", "")
    contractor_email = datos.get("contractor_email", "")

    clausulas = [
        (
            "PRIMERA. OBJETO.",
            f"EL CONTRATISTA se obliga para con EL CONTRATANTE a prestar los servicios profesionales de "
            f"{contract_object}.<br/><br/>"
            f"<b>PARÁGRAFO:</b> Las actividades y costos extras o adicionales serán autorizados por EL "
            f"CONTRATANTE y se cobrarán conforme a los precios previamente pactados. En caso contrario, EL "
            f"CONTRATISTA no tendrá derecho a facturarlos ni reclamarlos.",
        ),
        (
            "SEGUNDA. DURACIÓN.",
            f"El plazo de ejecución del contrato es el establecido en la información general del presente "
            f"documento ({contract_time}), y se ejecutará entre la fecha de inicio pactada ({start_date}) y la "
            f"fecha de finalización pactada ({end_date}), contándose a partir de dicha fecha de inicio o desde "
            f"la orden de inicio emitida por escrito por EL CONTRATANTE a EL CONTRATISTA.<br/><br/>"
            f"<b>PARÁGRAFO:</b> Durante este período, EL CONTRATISTA se obliga a la ejecución completa del "
            f"objeto del contrato a entera satisfacción de EL CONTRATANTE, pudiéndose prorrogar por mutuo "
            f"acuerdo por escrito entre las partes, detallando el motivo de dicha prórroga.",
        ),
        (
            "TERCERA. VALOR Y FORMA DE PAGO.",
            f"El valor de los honorarios que EL CONTRATANTE pagará a EL CONTRATISTA por la prestación de sus "
            f"servicios será de {value}. La forma de pago será: {payment_frequency}.<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Para efectos de pago, EL CONTRATISTA deberá presentar factura o "
            f"cuenta de cobro que cumpla con los requisitos legales.<br/><br/>"
            f"<b>PARÁGRAFO SEGUNDO:</b> EL CONTRATANTE podrá rechazar las facturas o cuentas de cobro que no "
            f"cumplan con dichos requisitos, sin que ello genere mora ni intereses.<br/><br/>"
            f"<b>PARÁGRAFO TERCERO:</b> Cuando la factura o cuenta de cobro cumpla con todos los requisitos "
            f"exigidos previamente, el contratante cancelará el valor al contratista máximo dentro de los 15 "
            f"días hábiles siguientes.",
        ),
        (
            "CUARTA. OBLIGACIONES DEL CONTRATISTA.",
            "Además de las inherentes a la naturaleza del contrato, serán obligaciones especiales de EL "
            "CONTRATISTA: 1. Ejecutar el objeto contractual con la pericia, diligencia, idoneidad y calidad "
            "requeridas, dentro de los plazos convenidos. 2. Afiliarse y mantenerse al día en los pagos al "
            "Sistema de Seguridad Social Integral (salud, pensión y ARL) como trabajador independiente. 3. "
            "Mantener indemne a EL CONTRATANTE frente a reclamaciones de terceros derivadas de su actuación. "
            "4. Constituir y mantener vigentes las pólizas de garantía exigidas. 5. Guardar confidencialidad "
            "sobre la información de EL CONTRATANTE. 6. Actuar siempre de buena fe.",
        ),
        (
            "QUINTA. OBLIGACIONES DEL CONTRATANTE.",
            "Serán obligaciones especiales de EL CONTRATANTE: a) Pagar el valor del contrato en la forma y "
            "plazos convenidos. b) Suministrar la información y documentación necesaria que requiera EL "
            "CONTRATISTA para la ejecución del contrato. c) Realizar la supervisión y dar el visto bueno a "
            "los trabajos, o manifestar sus observaciones de manera oportuna. d) Cumplir con las demás "
            "obligaciones que se deriven de la naturaleza del contrato.",
        ),
        (
            "SEXTA. SUPERVISIÓN.",
            "EL CONTRATANTE, o quien este designe, supervisará la ejecución de los servicios contratados y "
            "podrá, en cualquier momento, formular las observaciones que estime necesarias para ser "
            "analizadas con EL CONTRATISTA, quien efectuará las modificaciones o correcciones a que haya "
            "lugar.",
        ),
        (
            "SÉPTIMA. INDEPENDENCIA Y AUTONOMÍA DEL CONTRATISTA.",
            "El presente contrato es de prestación de servicios profesionales y, en consecuencia, no genera "
            "relación laboral ni prestaciones sociales entre las partes, ni con los dependientes que cada una "
            "de ellas utilice para su ejecución. EL CONTRATISTA actuará por su propia cuenta, con autonomía y "
            "sin subordinación ni dependencia respecto de EL CONTRATANTE.",
        ),
        (
            "OCTAVA. EXCLUSIÓN DE LA RELACIÓN LABORAL.",
            "Queda claramente entendido que no existirá relación laboral alguna entre EL CONTRATANTE y EL "
            "CONTRATISTA, ni con el personal que este utilice en la ejecución del objeto del presente "
            "contrato. En consecuencia, EL CONTRATANTE no asumirá ninguna de las obligaciones que, de acuerdo "
            "con la ley, correspondan a un empleador.",
        ),
        (
            "NOVENA. GASTOS.",
            "Serán de cargo de EL CONTRATISTA todos los gastos, impuestos, tasas y contribuciones que se "
            "ocasionen por la celebración, ejecución y terminación del presente contrato, así como los "
            "aportes a la seguridad social en salud, pensión y riesgos laborales que le correspondan como "
            "trabajador independiente.",
        ),
        (
            "DÉCIMA. INDEMNIDAD.",
            "EL CONTRATISTA mantendrá indemne a EL CONTRATANTE frente a cualquier reclamación, demanda, "
            "sanción o costo derivado del incumplimiento de sus obligaciones contractuales, legales, o por "
            "daños causados a terceros durante la ejecución del contrato.",
        ),
        (
            "DÉCIMA PRIMERA. CESIÓN.",
            "EL CONTRATISTA no podrá ceder total ni parcialmente este contrato sin la autorización previa y "
            "escrita de EL CONTRATANTE.",
        ),
        (
            "DÉCIMA SEGUNDA. MODIFICACIONES AL CONTRATO.",
            "Cualquier modificación a las condiciones pactadas en el presente contrato deberá constar por "
            "escrito y estar firmada por ambas partes.",
        ),
        (
            "DÉCIMA TERCERA. GARANTÍAS.",
            f"En caso de que en la información general del presente contrato se solicite a EL "
            f"CONTRATISTA constituir pólizas a favor de EL CONTRATANTE (Cumplimiento: "
            f"{poliza_cumplimiento}; Anticipo: {poliza_anticipo}; Salarios: {poliza_salarios}; "
            f"RCE: {poliza_rce}; Calidad: {poliza_calidad}; Otras: {poliza_otras}). La Garantía de "
            f"Responsabilidad Civil deberá tener subamparos como: RC cruzada, Patronal, Vehículos "
            f"propios y no propios, Contratistas y subcontratistas, Daño emergente y lucro "
            f"cesante.<br/><br/>"
            f"EL CONTRATISTA se compromete a:<br/>"
            f"1. Para la emisión de las pólizas el CONTRATISTA, a través de la agencia Seguros BLIN "
            f"SEGUROS LTDA, expedirá las pólizas bajo la mitigación de riesgos del CONTRATANTE de "
            f"Grandes Beneficiarios; el CONTRATISTA hará entrega de los siguientes documentos "
            f"requeridos para la expedición de las pólizas dentro de los tres (3) días hábiles "
            f"siguientes contados a partir de la suscripción del contrato.<br/>"
            f"2. Documentos requeridos para la expedición de las pólizas: EL CONTRATISTA hará "
            f"entrega de los siguientes documentos dentro de los tres (3) días hábiles siguientes a "
            f"la suscripción del contrato:<br/>"
            f"<b>Persona Jurídica:</b> Formulario de conocimiento del cliente (Formulario SARLAFT); "
            f"estados financieros actualizados de los dos (2) últimos años contables; certificado de "
            f"cámara de comercio con vigencia no mayor a treinta (30) días; RUT; documento de "
            f"identidad del representante legal; y récord de obras, cuando sea necesario.<br/>"
            f"<b>Persona Natural:</b> Formulario de conocimiento del cliente (Formulario SARLAFT); "
            f"declaración de renta del año anterior; certificado de cámara de comercio con vigencia "
            f"no mayor a treinta (30) días; RUT; documento de identidad; y récord de obras.<br/><br/>"
            f"La persona de contacto para la expedición de las pólizas es: Ansorena Orjuela Arango "
            f"(gerenciagenerales@blinseguros.com, celular 310 891 8342) y Claudia Mejía "
            f"(dirtecnico@blinseguros.com, celular 301 589 2626).<br/><br/>"
            f"<b>PARÁGRAFO PRIMERO:</b> Las anteriores garantías están sujetas a la aprobación de EL "
            f"CONTRATANTE, y se solicitará a la compañía de seguros respectiva que los plazos de "
            f"vigencia se desplacen para su inicio desde la fecha de recibo a satisfacción, o desde "
            f"la culminación de los trabajos, según lo exigido en esta cláusula.<br/><br/>"
            f"<b>PARÁGRAFO SEGUNDO:</b> Será responsabilidad de EL CONTRATISTA ampliar y ajustar las "
            f"garantías en caso de modificación al contrato, dando el aviso respectivo a la compañía "
            f"de seguros correspondiente.",
        ),
        (
            "DÉCIMA CUARTA. TERMINACIÓN DEL CONTRATO.",
            "El presente contrato podrá darse por terminado por las siguientes causas: a) Por vencimiento del "
            "término de duración. b) Por mutuo acuerdo entre las partes. c) Por incumplimiento de las "
            "obligaciones de una de las partes, lo que facultará a la parte cumplida para darlo por terminado "
            "unilateralmente. d) Por las demás causales establecidas en la ley.",
        ),
        (
            "DÉCIMA QUINTA. NOTIFICACIONES.",
            f"Toda notificación se dirigirá a las siguientes direcciones: EL CONTRATANTE: {employer_address}, "
            f"correo electrónico: {employer_email}. EL CONTRATISTA: {contractor_address}, correo electrónico: "
            f"{contractor_email}. Cualquier cambio deberá ser notificado por escrito.",
        ),
        (
            "DÉCIMA SEXTA. CONFIDENCIALIDAD.",
            "EL CONTRATISTA se obliga a mantener bajo estricta reserva y confidencialidad toda la información "
            "que le sea suministrada por EL CONTRATANTE, y a no revelarla a terceros sin su consentimiento "
            "expreso y por escrito.",
        ),
        (
            "DÉCIMA SÉPTIMA. PROPIEDAD INTELECTUAL.",
            "La titularidad de los derechos patrimoniales sobre cualquier obra o creación que surja de la "
            "ejecución de este contrato pertenecerá en su totalidad a EL CONTRATANTE.",
        ),
        (
            "DÉCIMA OCTAVA. RESOLUCIÓN DE CONFLICTOS.",
            "Toda controversia o diferencia relativa a este contrato se resolverá por arreglo directo entre "
            "las partes. De no ser posible, se acudirá a un Tribunal de Arbitramento del Centro de Arbitraje y "
            "Conciliación de la Cámara de Comercio de Oriente Antioqueño, que decidirá en derecho.",
        ),
    ]

    for titulo, texto in clausulas:
        draw_clause(c, cursor, titulo.upper(), texto, styles, doc_ref)

    texto_final_constancia = (
        "En constancia, se firma por las partes contratantes en dos (2) ejemplares del mismo tenor y valor, "
        "uno para cada una de ellas."
    )
    draw_paragraph(c, cursor, texto_final_constancia, styles["clause_body"], doc_ref)

    draw_signatures(
        c,
        cursor,
        [
            {
                "x_center": 2.15 * inch,
                "role": "POR EL CONTRATANTE",
                "lines": [datos.get("employer_name", "")],
            },
            {
                "x_center": page_width - 2.15 * inch,
                "role": "POR EL CONTRATISTA",
                "lines": [datos.get("contractor_name", "")],
            },
        ],
        doc_ref,
    )

    draw_footer(c, cursor, doc_ref)
    c.save()
    print(f"PDF de Prestación de Servicios generado exitosamente en: {filepath}")


# Ejemplo de uso (prueba manual del generador)
if __name__ == "__main__":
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
        "value": "20000000",
        "payment_frequency": "Pagos mensuales de $5.000.000 contra entrega de informe de avance.",
        "advance_value": "",
        "contract_time": "Cuatro (4) meses",
        "start_date": "01/06/2025",
        "end_date": "30/09/2025",
        "warranties_cum": "Póliza de cumplimiento por el 20% del valor del contrato.",
        "warranties_cal": "No aplica",
        "warranties_ant": "No aplica",
        "offer": "Propuesta de Servicios Profesionales del 15/05/2025",
        "special_observations": "El contratista deberá asistir a una reunión de seguimiento semanal.",
    }
    generar_pdf_prestacion(datos_ejemplo_prestacion)
