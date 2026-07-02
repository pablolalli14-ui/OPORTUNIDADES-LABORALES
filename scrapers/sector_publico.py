"""Scrapers para oportunidades del sector público/judicial.

MVP: Boletín Oficial (búsqueda de "concursos") y bolsa de trabajo del CPACF.
Poder Judicial CABA/PBA queda como stub documentado: sus portales de
concursos suelen publicar en PDF o requieren navegación por dependencia,
así que no se puede resolver con un scraper HTML genérico. Completar este
módulo es un buen próximo paso cuando el usuario quiera profundizar esta
fuente.
"""

import logging

from bs4 import BeautifulSoup

from scrapers.base import fetch

logger = logging.getLogger("oportunidades")

BOLETIN_OFICIAL_URL = "https://www.boletinoficial.gob.ar/busquedaAvanzada/primera"
CPACF_BOLSA_URL = "https://www.cpacf.org.ar/bolsadetrabajo"


def _search_boletin_oficial(keyword, max_results):
    resultados = []
    try:
        resp = fetch(BOLETIN_OFICIAL_URL, params={"query": keyword, "seccion": "Concursos Oficiales"})
    except Exception:
        return resultados
    soup = BeautifulSoup(resp.text, "lxml")
    for item in soup.select("div.resultado, article, li.item-resultado")[:max_results]:
        link = item.select_one("a")
        if not link or not link.get("href"):
            continue
        href = link["href"]
        url = href if href.startswith("http") else "https://www.boletinoficial.gob.ar" + href
        resultados.append(
            {
                "titulo": link.get_text(strip=True) or "(sin título)",
                "empresa": "Boletín Oficial - Concurso público",
                "ubicacion": "Argentina",
                "modalidad": "",
                "url": url,
                "fuente": "Boletín Oficial",
                "fecha_publicacion": "",
                "descripcion": item.get_text(" ", strip=True)[:300],
            }
        )
    return resultados


def _search_cpacf(max_results):
    resultados = []
    try:
        resp = fetch(CPACF_BOLSA_URL)
    except Exception:
        return resultados
    soup = BeautifulSoup(resp.text, "lxml")
    for item in soup.select("div.aviso, article, li.oferta")[:max_results]:
        link = item.select_one("a")
        titulo = link.get_text(strip=True) if link else item.get_text(strip=True)[:80]
        url = link["href"] if link and link.get("href") else CPACF_BOLSA_URL
        if url and not url.startswith("http"):
            url = "https://www.cpacf.org.ar" + url
        resultados.append(
            {
                "titulo": titulo or "(sin título)",
                "empresa": "CPACF - Bolsa de trabajo",
                "ubicacion": "CABA",
                "modalidad": "",
                "url": url,
                "fuente": "CPACF",
                "fecha_publicacion": "",
                "descripcion": item.get_text(" ", strip=True)[:300],
            }
        )
    return resultados


def search(keywords, max_results=25):
    resultados = []
    for kw in keywords:
        parciales = _search_boletin_oficial(kw, max_results)
        if not parciales:
            logger.warning(
                "Boletin Oficial: la busqueda de avisos es via AJAX/POST, no "
                "por GET+params como asume este scraper; requiere rehacerse"
            )
            break
        resultados.extend(parciales)

    cpacf = _search_cpacf(max_results)
    if not cpacf:
        logger.warning(
            "CPACF: la URL %s no existe (404); falta encontrar la URL real "
            "de la bolsa de trabajo",
            CPACF_BOLSA_URL,
        )
    resultados.extend(cpacf)
    return resultados[:max_results]


def search_poder_judicial(*_args, **_kwargs):
    """Stub: completar cuando se defina el formato de concursos de PJ CABA/PBA."""
    return []
