"""Fase 1: filtros duros. Si alguno falla, la solicitud se rechaza sin puntaje."""

from motor.fases.base import Fase
from motor.modelos import Contexto, ResultadoFase


class FaseElegibilidad(Fase):
    nombre = "elegibilidad"

    def evaluar(self, ctx: Contexto) -> ResultadoFase:
        s = ctx.solicitud
        cfg = self.config
        motivos = []

        if not cfg.entero("elegibilidad.edad_minima") <= s.cliente.edad <= cfg.entero(
            "elegibilidad.edad_maxima"
        ):
            motivos.append("E01_EDAD")
        if s.cliente.antiguedad_laboral_meses < cfg.entero("elegibilidad.antiguedad_minima_meses"):
            motivos.append("E02_ANTIGUEDAD")

        mora_maxima = cfg.entero("elegibilidad.mora_maxima_dias")
        if any(d.dias_mora > mora_maxima for d in s.deudas) or s.buro.peor_mora_12m > mora_maxima:
            motivos.append("E03_MORA_GRAVE")

        return self.resultado(aprobado=not motivos, motivos=motivos)
