"""Utilidades comunes para todos los scrapers de sitios de empleo."""

import json
import logging
import time

import requests

logger = logging.getLogger("oportunidades")

USER_AGENT = (
    "Mozilla/5.0 (compatible; OportunidadesLaboralesBot/1.0; "
    "uso personal, no comercial; contacto: pablo.lalli.14@gmail.com)"
)

DEFAULT_HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept-Language": "es-AR,es;q=0.9,en;q=0.8",
}

REQUEST_TIMEOUT = 15
RATE_LIMIT_SECONDS = 2


def fetch(url, params=None, headers=None):
    """GET con headers identificables, timeout y espera entre requests."""
    time.sleep(RATE_LIMIT_SECONDS)
    merged_headers = {**DEFAULT_HEADERS, **(headers or {})}
    response = requests.get(
        url, params=params, headers=merged_headers, timeout=REQUEST_TIMEOUT
    )
    response.raise_for_status()
    return response


def extract_next_data(html):
    """Extrae el JSON embebido en <script id="__NEXT_DATA__"> (Bumeran/ZonaJobs)."""
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "lxml")
    tag = soup.find("script", id="__NEXT_DATA__")
    if not tag or not tag.string:
        return None
    return json.loads(tag.string)


def run_scraper_safely(name, scraper_fn, *args, **kwargs):
    """Corre un scraper individual sin tumbar el pipeline si falla."""
    try:
        results = scraper_fn(*args, **kwargs)
        logger.info("%s: %d ofertas encontradas", name, len(results))
        return results
    except Exception as exc:  # noqa: BLE001 - queremos capturar cualquier falla de red/parseo
        logger.warning("%s: fallo la busqueda (%s)", name, exc)
        return []
