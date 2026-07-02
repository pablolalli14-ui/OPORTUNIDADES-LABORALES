"""Orquestador del buscador de oportunidades laborales.

Corre todos los scrapers habilitados, filtra/puntúa contra el perfil de
Pablo, descarta lo ya visto y genera el reporte diario en reports/.

Uso:
    python main.py
"""

import logging

import yaml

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


def main():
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

    md_path, csv_path = generar_reporte(nuevas)

    logger.info("Ofertas nuevas hoy: %d", len(nuevas))
    logger.info("Reporte generado en %s y %s", md_path, csv_path)


if __name__ == "__main__":
    main()
