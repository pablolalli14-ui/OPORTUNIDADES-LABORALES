"""Scrapers para oportunidades del sector público/judicial.

Boletín Oficial, CPACF y AABA (bolsa de trabajo de abogacía). Poder Judicial
CABA/PBA queda como stub documentado: sus portales de concursos suelen
publicar en PDF o requieren navegación por dependencia, así que no se puede
resolver con un scraper HTML genérico.

NOTA IMPORTANTE: este entorno de desarrollo no tiene acceso de red a
boletinoficial.gob.ar, cpacf.org.ar ni aaba.org.ar (bloqueados por la
política de red del sandbox), así que las URLs/selectores de abajo están
basados en investigación (búsquedas web) y no pudieron verificarse en vivo.
Cada función loguea un WARNING específico si no encuentra resultados, para
que sea fácil de diagnosticar corriendo el script con acceso real a
internet.
"""

import logging

from bs4 import BeautifulSoup

from scrapers.base import fetch

logger = logging.getLogger("oportunidades")

# La sección "Concursos Oficiales" del Boletín Oficial vive en la Primera
# Sección con rubro=84; la búsqueda avanzada real es
# https://www.boletinoficial.gob.ar/busquedaAvanzada/all (no
# /busquedaAvanzada/primera como se asumía antes, que no existe).
BOLETIN_OFICIAL_URL = "https://www.boletinoficial.gob.ar/busquedaAvanzada/all"

# El sitio de CPACF migró de dominio/plataforma más de una vez; probamos los
# candidatos conocidos en orden hasta encontrar uno que responda 200.
CPACF_BOLSA_CANDIDATOS = [
    "https://www.cpacf.org.ar/bolsadetrabajo",
    "https://new.cpacf.org.ar/public/bolsadetrabajo",
    "https://nuevositio.cpacf.org.ar/bolsadetrabajo",
]

AABA_BOLSA_URL = "https://aaba.org.ar/bolsa-de-trabajo/"


def _search_boletin_oficial(keyword, max_results):
    resultados = []
    try:
        resp = fetch(
            BOLETIN_OFICIAL_URL,
            params={"texto": keyword, "seccion": "primera", "rubro": "84"},
        )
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


def _find_working_cpacf_url():
    for candidato in CPACF_BOLSA_CANDIDATOS:
        try:
            resp = fetch(candidato)
        except Exception:
            continue
        if resp.status_code == 200:
            return candidato, resp
    return None, None


def _search_cpacf(max_results):
    resultados = []
    url_base, resp = _find_working_cpacf_url()
    if not resp:
        return resultados
    soup = BeautifulSoup(resp.text, "lxml")
    for item in soup.select("div.aviso, article, li.oferta")[:max_results]:
        link = item.select_one("a")
        titulo = link.get_text(strip=True) if link else item.get_text(strip=True)[:80]
        url = link["href"] if link and link.get("href") else url_base
        if url and not url.startswith("http"):
            url = url_base.split("/bolsadetrabajo")[0] + url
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


def _search_aaba(max_results):
    resultados = []
    try:
        resp = fetch(AABA_BOLSA_URL)
    except Exception:
        return resultados
    soup = BeautifulSoup(resp.text, "lxml")
    for item in soup.select("article, div.aviso, li.oferta, div.job-listing")[:max_results]:
        link = item.select_one("a")
        titulo = link.get_text(strip=True) if link else item.get_text(strip=True)[:80]
        if not titulo:
            continue
        url = link["href"] if link and link.get("href") else AABA_BOLSA_URL
        if url and not url.startswith("http"):
            url = "https://aaba.org.ar" + url
        resultados.append(
            {
                "titulo": titulo,
                "empresa": "AABA - Bolsa de trabajo",
                "ubicacion": "CABA",
                "modalidad": "",
                "url": url,
                "fuente": "AABA",
                "fecha_publicacion": "",
                "descripcion": item.get_text(" ", strip=True)[:300],
            }
        )
    return resultados


def search(keywords, max_results=25):
    resultados = []
    boletin_ok = False
    for kw in keywords:
        parciales = _search_boletin_oficial(kw, max_results)
        if parciales:
            boletin_ok = True
        resultados.extend(parciales)
    if not boletin_ok:
        logger.warning(
            "Boletin Oficial: no se encontraron resultados en %s; puede que "
            "la busqueda real siga siendo AJAX/POST en vez de GET+params, "
            "o que los selectores de HTML hayan cambiado",
            BOLETIN_OFICIAL_URL,
        )

    cpacf = _search_cpacf(max_results)
    if not cpacf:
        logger.warning(
            "CPACF: ninguna de las URLs candidatas respondio con avisos (%s); "
            "el sitio pudo haber migrado a otra direccion, revisar manualmente",
            ", ".join(CPACF_BOLSA_CANDIDATOS),
        )
    resultados.extend(cpacf)

    aaba = _search_aaba(max_results)
    if not aaba:
        logger.warning(
            "AABA: no se encontraron resultados en %s; revisar selectores",
            AABA_BOLSA_URL,
        )
    resultados.extend(aaba)

    return resultados[:max_results]


def search_poder_judicial(*_args, **_kwargs):
    """Stub documentado: los concursos de PJ CABA/PBA suelen publicarse en
    PDF y por dependencia, sin un listado centralizado navegable. Completar
    si en el futuro aparece una fuente estructurada (ej. una API o un
    listado HTML único)."""
    logger.warning(
        "Poder Judicial CABA/PBA: no implementado (concursos dispersos en "
        "PDF por dependencia, sin listado centralizado conocido)"
    )
    return []
