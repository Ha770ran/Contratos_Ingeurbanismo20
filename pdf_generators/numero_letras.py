# pdf_generators/numero_letras.py
"""Conversión de montos numéricos a letras en español (moneda colombiana).

Implementación autónoma (sin dependencias externas como num2words) para que
funcione de forma offline y determinista. Expone:

    - numero_a_letras(n): entero -> "quince millones"
    - formatear_moneda(valor): 15000000 -> "$ 15.000.000 (QUINCE MILLONES DE PESOS M/CTE)"

`formatear_moneda` es idempotente y seguro: si recibe un texto que no es un
monto numérico puro (p. ej. "Anticipo del 30%" o un valor ya formateado), lo
devuelve sin modificar.
"""

# 0..29 en palabra (incluye las formas contraídas del 16-29)
_UNIDADES = [
    "", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve",
    "diez", "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete",
    "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés",
    "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve",
]
_DECENAS = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
_CENTENAS = [
    "", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos",
    "seiscientos", "setecientos", "ochocientos", "novecientos",
]


def _apocope(texto):
    """Aplica la apócope de 'uno' -> 'un' / 'veintiuno' -> 'veintiún' al final del texto."""
    if texto.endswith("veintiuno"):
        return texto[:-len("veintiuno")] + "veintiún"
    if texto.endswith("uno"):
        return texto[:-3] + "un"
    return texto


def _centenas(n):
    """Convierte un número 0..999 a palabras."""
    if n == 0:
        return ""
    if n == 100:
        return "cien"
    partes = []
    c, resto = divmod(n, 100)
    if c:
        partes.append(_CENTENAS[c])
    if resto:
        if resto < 30:
            partes.append(_UNIDADES[resto])
        else:
            d, u = divmod(resto, 10)
            partes.append(f"{_DECENAS[d]} y {_UNIDADES[u]}" if u else _DECENAS[d])
    return " ".join(partes)


def _hasta_999999(n):
    """Convierte un número 0..999999 a palabras."""
    miles, resto = divmod(n, 1000)
    partes = []
    if miles:
        partes.append("mil" if miles == 1 else f"{_apocope(_centenas(miles))} mil")
    if resto:
        partes.append(_centenas(resto))
    return " ".join(partes)


def numero_a_letras(n):
    """Convierte un entero no negativo a palabras en español (en minúsculas)."""
    n = int(n)
    if n == 0:
        return "cero"
    millones, resto = divmod(n, 1_000_000)
    partes = []
    if millones:
        partes.append("un millón" if millones == 1 else f"{_apocope(_hasta_999999(millones))} millones")
    if resto:
        partes.append(_hasta_999999(resto))
    return " ".join(p for p in partes if p).strip()


def _parse_monto(valor):
    """Devuelve el entero del monto si 'valor' es un número puro; en caso contrario None.

    Acepta enteros/flotantes y cadenas como '15000000', '15.000.000' o '$ 250.000.000'.
    Rechaza (devuelve None) cadenas que contengan letras, para no alterar texto libre
    o valores ya formateados.
    """
    if valor is None:
        return None
    if isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float)):
        return int(round(valor))
    s = str(valor).strip()
    if not s:
        return None
    limpio = s.replace(".", "").replace(",", "").replace("$", "").replace(" ", "")
    return int(limpio) if limpio.isdigit() else None


def formatear_moneda(valor):
    """Formatea un monto como '$ 15.000.000 (QUINCE MILLONES DE PESOS M/CTE)'.

    Si 'valor' no es un monto numérico puro, se devuelve tal cual (sin cambios).
    """
    n = _parse_monto(valor)
    if n is None:
        return "" if valor is None else str(valor)

    # La apócope se aplica siempre porque el sustantivo masculino ("peso(s)") sigue a la cifra.
    letras = _apocope(numero_a_letras(n))
    noun = "peso" if n == 1 else "pesos"
    # Se usa "de pesos" cuando la cifra termina exactamente en millón/millones.
    conector = "de " if (n >= 1_000_000 and n % 1_000_000 == 0) else ""
    frase = f"{letras} {conector}{noun}".upper()

    cifra = f"{n:,}".replace(",", ".")
    return f"$ {cifra} ({frase} M/CTE)"


# Prueba manual rápida
if __name__ == "__main__":
    for v in [15000000, 250000000, 1000000, 1500000, 100, 21, 1, 0, "Anticipo del 30%", "$100.000.000"]:
        print(f"{v!r:>20}  ->  {formatear_moneda(v)}")
