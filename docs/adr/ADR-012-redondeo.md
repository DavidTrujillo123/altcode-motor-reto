# ADR-012: redondeo del score final

- Estado: **Aceptada** (2025-02-04)
- Autora: Andrea Vélez

## Contexto

El score bruto sale con decimales (por ejemplo 671.9250). El reporte regulatorio pide un entero y Riesgo necesita que el número del motor coincida con el del reporte.

## Decisión

Redondear al entero más cercano, con las mitades hacia arriba (`ROUND_HALF_UP`), en un único lugar: `motor/utils/redondeo.py::redondear_score`. Nadie redondea el score en otra parte.

## Consecuencias

- El mismo score en el motor, el reporte y el core.
- Si Riesgo cambia la política (truncar, redondeo bancario), se cambia esa función y su test, y se actualiza este ADR.
