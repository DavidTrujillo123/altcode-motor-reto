"""Textos de los códigos de motivo, para reportes y para el equipo comercial."""

MOTIVOS = {
    "E01_EDAD": "Edad fuera del rango del producto.",
    "E02_ANTIGUEDAD": "Antigüedad laboral menor a la mínima.",
    "E03_MORA_GRAVE": "Mora mayor a 90 días (vigente o en los últimos 12 meses).",
    "B01_CONSULTAS": "Muchas consultas al buró en los últimos 6 meses.",
    "B02_MORA_HISTORICA": "Mora en los últimos 12 meses según el buró.",
    "C01_SIN_INGRESO": "Sin ingreso computable.",
    "C02_DTI_ALTO": "Las cuotas comprometen una parte alta del ingreso.",
    "M01_MORA_15": "Tiene una deuda con 15 días de mora.",
    "M02_MORA_30": "Tiene una deuda con 30 días de mora o más.",
    "M03_UTILIZACION_ALTA": "Usa casi todo el cupo de sus tarjetas.",
}


def texto(codigo: str) -> str:
    return MOTIVOS.get(codigo, codigo)


def explicar(codigos: list[str]) -> list[str]:
    vistos = []
    for codigo in codigos:
        if codigo not in vistos:
            vistos.append(codigo)
    return [f"{c}: {texto(c)}" for c in vistos]
