"""Scraper para bumeran.com.ar.

Bumeran fue una SPA en Next.js con los resultados embebidos como JSON en
<script id="__NEXT_DATA__">; el sitio migró a un render 100% client-side y
ese script ya no aparece. Estrategia actual, en orden:

1. Intentar `__NEXT_DATA__` igual (por si alguna variante de la página
   todavía lo trae — es más confiable y rápido cuando existe).
2. Si no está, renderizar la página con Playwright (`scrapers.browser`) y
   parsear el DOM ya generado por el JS.

IMPORTANTE: el selector usado en el paso 2 (`_JOB_LINK_HREF_HINT`) es una
heurística basada en el patrón de URL típico de avisos de Bumeran
(`/empleos/<slug>`), no en clases CSS verificadas en vivo — este entorno de
desarrollo no tiene acceso de red a bumeran.com.ar para confirmarlas. Si al
correrlo no aparecen resultados, revisar `data/debug_bumeran.html` (se
genera automáticamente) y ajustar `_parse_rendered_avisos`.
"""

import logging
from urllib.parse import quote, urljoin

from scrapers.base import extract_next_data, fetch

logger = logging.getLogger("oportunidades")

BASE_URL = "https://www.bumeran.com.ar"
_JOB_LINK_HREF_HINT = "/empleos/"


def _search_url(keyword):
    slug = quote(keyword.strip().lower().replace(" ", "-"))
    return f"{BASE_URL}/empleos-busqueda-{slug}.html"


def _dig_avisos(data):
    """Busca la lista de avisos dentro del árbol de props de Next.js.

    La ubicación exacta de la key puede variar entre despliegues de Bumeran,
    por eso se busca de forma tolerante en vez de asumir un path fijo.
    """
    stack = [data]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for key in ("avisos", "jobs", "results"):
                if key in node and isinstance(node[key], list):
                    return node[key]
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)
    return []


def _parse_rendered_avisos(html, base_url, fuente):
    """Heurística de fallback: extrae avisos de un HTML ya renderizado.

    Busca links cuyo href matchee el patrón de aviso individual del sitio
    (`/empleos/...`) y usa el texto del propio link (o de un heading dentro
    de él) como título. Deliberadamente tolerante porque no hay forma de
    verificar clases CSS exactas sin acceso de red al sitio real.
    """
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "lxml")
    resultados = []
    vistos = set()
    for link in soup.select(f'a[href*="{_JOB_LINK_HREF_HINT}"]'):
        href = link.get("href") or ""
        if not href or href.rstrip("/").endswith(_JOB_LINK_HREF_HINT.rstrip("/")):
            continue
        url = urljoin(base_url, href)
        if url in vistos:
            continue
        titulo = link.get_text(" ", strip=True) or link.get("title") or link.get("aria-label")
        if not titulo:
            continue
        vistos.add(url)
        resultados.append(
            {
                "titulo": titulo,
                "empresa": "No especificada",
                "ubicacion": "No especificada",
                "modalidad": "",
                "url": url,
                "fuente": fuente,
                "fecha_publicacion": "",
                "descripcion": "",
            }
        )
    return resultados


def search(keywords, max_results=25):
    from scrapers.browser import RenderedSession, save_debug_html

    resultados = []
    vistos = set()
    session = None
    try:
        for kw in keywords:
            url = _search_url(kw)
            data = None
            try:
                resp = fetch(url)
                data = extract_next_data(resp.text)
            except Exception:
                pass

            if data:
                avisos = _dig_avisos(data)
            else:
                if session is None:
                    session = RenderedSession().__enter__()
                html = session.fetch(url, wait_selector=f'a[href*="{_JOB_LINK_HREF_HINT}"]')
                if not html:
                    logger.warning(
                        "Bumeran: no se pudo obtener __NEXT_DATA__ ni renderizar "
                        "la pagina con Playwright para '%s'",
                        kw,
                    )
                    continue
                avisos_render = _parse_rendered_avisos(html, BASE_URL, "Bumeran")
                if not avisos_render:
                    save_debug_html(html, "bumeran")
                    logger.warning(
                        "Bumeran: la pagina se renderizo pero no se encontraron "
                        "avisos con la heuristica actual; revisar "
                        "data/debug_bumeran.html y ajustar _parse_rendered_avisos"
                    )
                for aviso in avisos_render:
                    if aviso["url"] in vistos:
                        continue
                    vistos.add(aviso["url"])
                    resultados.append(aviso)
                    if len(resultados) >= max_results:
                        return resultados
                continue

            for aviso in avisos:
                url_aviso = aviso.get("url") or aviso.get("aviso_url") or ""
                if not url_aviso:
                    titulo_slug = aviso.get("titulo", "")
                    url_aviso = f"{BASE_URL}/empleos/{titulo_slug}"
                if url_aviso in vistos:
                    continue
                vistos.add(url_aviso)
                resultados.append(
                    {
                        "titulo": aviso.get("titulo") or aviso.get("title") or "(sin título)",
                        "empresa": aviso.get("nombreEmpresa") or aviso.get("company") or "No especificada",
                        "ubicacion": aviso.get("ubicacion") or aviso.get("location") or "No especificada",
                        "modalidad": aviso.get("modalidadTrabajo") or "",
                        "url": url_aviso if url_aviso.startswith("http") else BASE_URL + url_aviso,
                        "fuente": "Bumeran",
                        "fecha_publicacion": aviso.get("fechaPublicacion") or aviso.get("published_date") or "",
                        "descripcion": aviso.get("detalle") or aviso.get("description") or "",
                    }
                )
                if len(resultados) >= max_results:
                    return resultados
    finally:
        if session is not None:
            session.__exit__(None, None, None)
    return resultados
