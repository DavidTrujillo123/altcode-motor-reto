"""Motor de scoring por fases de AltScore.

Evalúa una solicitud de crédito en fases encadenadas (elegibilidad, buró, capacidad de pago,
comportamiento y consolidación) y devuelve un score entero entre 0 y 1000.
"""

__version__ = "1.4.2"
