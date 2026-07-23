"""Orquestador del buscador de oportunidades laborales.

Corre todos los scrapers habilitados, filtra/puntúa contra el perfil de
Pablo, descarta lo ya visto y genera el reporte diario en reports/.

Uso:
    python main.py                         corre el pipeline de scraping
    python main.py track add --empresa ... --puesto ... --link ... [--fuente ...] [--estado postulado] [--notas ...]
    python main.py track list [--estado en_proceso]
    python main.py track update <link_o_empresa> <nuevo_estado>
"""

import argparse
import logging

import yaml

from core import tracking
from core.dedupe import filtrar_nuevas
from core.matcher import filtrar_y_puntuar
from core.report import generar_reporte
from scrapers import bumeran, computrabajo, indeed, sector_publico, zonajobs
from scrapers.base import run_scraper_safely

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("oportunidades")

PROFILE_PATH = "config/profile.yaml"


def cargar_profile(path=PROFILE_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def correr_pipeline():
    profile = cargar_profile()
    keywords = profile.get("keywords_incluir", [])
    max_por_sitio = profile.get("max_resultados_por_sitio", 25)

    ofertas = []
    ofertas += run_scraper_safely("Bumeran", bumeran.search, keywords, max_por_sitio)
    ofertas += run_scraper_safely("ZonaJobs", zonajobs.search, keywords, max_por_sitio)
    ofertas += run_scraper_safely("Computrabajo", computrabajo.search, keywords, max_por_sitio)
    ofertas += run_scraper_safely("Indeed", indeed.search, keywords, max_por_sitio)
    ofertas += run_scraper_safely("Sector público", sector_publico.search, keywords, max_por_sitio)

    logger.info("Total de ofertas recolectadas (antes de filtrar): %d", len(ofertas))

    puntuadas = filtrar_y_puntuar(ofertas, profile)
    nuevas = filtrar_nuevas(puntuadas)

    resumen = tracking.resumen_por_estado()
    md_path, csv_path = generar_reporte(nuevas, resumen_postulaciones=resumen)

    logger.info("Ofertas nuevas hoy: %d", len(nuevas))
    logger.info("Reporte generado en %s y %s", md_path, csv_path)


def _cmd_track_add(args):
    fila = tracking.agregar_postulacion(
        empresa=args.empresa,
        puesto=args.puesto,
        link=args.link,
        fuente=args.fuente or "",
        estado=args.estado,
        notas=args.notas or "",
    )
    print(f"Postulación agregada: {fila['puesto']} en {fila['empresa']} ({fila['estado']})")


def _cmd_track_list(args):
    filas = tracking.listar_postulaciones(estado=args.estado)
    if not filas:
        print("No hay postulaciones registradas.")
        return
    for fila in filas:
        print(f"[{fila['estado']}] {fila['fecha']} — {fila['puesto']} en {fila['empresa']} — {fila['link']}")


def _cmd_track_update(args):
    actualizadas = tracking.actualizar_estado(args.link_o_empresa, args.nuevo_estado)
    if actualizadas:
        print(f"Actualizado el estado de {actualizadas} postulación(es) a '{args.nuevo_estado}'.")
    else:
        print(f"No se encontró ninguna postulación que coincida con '{args.link_o_empresa}'.")


def build_parser():
    parser = argparse.ArgumentParser(description="Buscador y tracker de oportunidades laborales")
    subparsers = parser.add_subparsers(dest="comando")

    track = subparsers.add_parser("track", help="Gestionar el tracking de postulaciones")
    track_sub = track.add_subparsers(dest="track_comando", required=True)

    add = track_sub.add_parser("add", help="Registrar una nueva postulación")
    add.add_argument("--empresa", required=True)
    add.add_argument("--puesto", required=True)
    add.add_argument("--link", required=True)
    add.add_argument("--fuente")
    add.add_argument("--estado", default="postulado", choices=tracking.ESTADOS_VALIDOS)
    add.add_argument("--notas")
    add.set_defaults(func=_cmd_track_add)

    listar = track_sub.add_parser("list", help="Listar postulaciones registradas")
    listar.add_argument("--estado", choices=tracking.ESTADOS_VALIDOS)
    listar.set_defaults(func=_cmd_track_list)

    update = track_sub.add_parser("update", help="Actualizar el estado de una postulación")
    update.add_argument("link_o_empresa")
    update.add_argument("nuevo_estado", choices=tracking.ESTADOS_VALIDOS)
    update.set_defaults(func=_cmd_track_update)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.comando == "track":
        args.func(args)
    else:
        correr_pipeline()


if __name__ == "__main__":
    main()
