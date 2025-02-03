"""Línea de comandos.

    python -m motor evaluar <solicitud.json> [--perfil dev|produccion] [--formato texto|json]
    python -m motor explicar <solicitud.json> [--perfil ...]
    python -m motor validar <solicitud.json>
    python -m motor lote <carpeta> [--perfil ...] [--csv salida.csv]
    python -m motor version
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from motor import __version__
from motor.config import PERFIL_POR_DEFECTO, ErrorConfig, cargar
from motor.entrada import ErrorEntrada, leer
from motor.lote import como_csv, evaluar_carpeta, resumen
from motor.pipeline import evaluar
from motor.reporte import como_json, como_texto


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="motor", description="Motor de scoring por fases")
    sub = parser.add_subparsers(dest="comando", required=True)

    for nombre, ayuda in (("evaluar", "calcula el score"), ("explicar", "score con el detalle de cada fase")):
        p = sub.add_parser(nombre, help=ayuda)
        p.add_argument("archivo", help="solicitud en JSON")
        p.add_argument(
            "--perfil",
            default=PERFIL_POR_DEFECTO,
            help=f"perfil de configuración (config/<perfil>.toml); por defecto {PERFIL_POR_DEFECTO}",
        )
        if nombre == "evaluar":
            p.add_argument("--formato", choices=("texto", "json"), default="texto")

    p = sub.add_parser("validar", help="revisa que la solicitud esté bien armada")
    p.add_argument("archivo")
    p = sub.add_parser("lote", help="evalúa todas las solicitudes de una carpeta")
    p.add_argument("carpeta")
    p.add_argument("--perfil", default=PERFIL_POR_DEFECTO)
    p.add_argument("--csv", help="archivo donde guardar el detalle")
    sub.add_parser("version", help="versión del motor")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.comando == "version":
        print(__version__)
        return 0
    if args.comando == "lote":
        return _lote(Path(args.carpeta), args.perfil, args.csv)
    try:
        solicitud = leer(args.archivo)
        if args.comando == "validar":
            print(f"{solicitud.solicitud_id}: OK")
            return 0
        ctx = evaluar(solicitud, cargar(args.perfil))
    except ErrorEntrada as exc:
        print("Solicitud inválida:", file=sys.stderr)
        for problema in exc.problemas:
            print(f"  - {problema}", file=sys.stderr)
        return 2
    except ErrorConfig as exc:
        print(f"Error de configuración: {exc}", file=sys.stderr)
        return 3

    if args.comando == "evaluar" and args.formato == "json":
        print(como_json(ctx))
    else:
        print(como_texto(ctx, detallado=args.comando == "explicar"))
    return 0


def _lote(carpeta: Path, perfil: str, destino: str | None) -> int:
    if not carpeta.is_dir():
        print(f"{carpeta}: no es una carpeta", file=sys.stderr)
        return 2
    try:
        config = cargar(perfil)
    except ErrorConfig as exc:
        print(f"Error de configuración: {exc}", file=sys.stderr)
        return 3
    filas = evaluar_carpeta(carpeta, config)
    if destino:
        Path(destino).write_text(como_csv(filas), "utf-8")
    else:
        print(como_csv(filas), end="")
    print(resumen(filas), file=sys.stderr)
    return 0
