"""Scraper para zonajobs.com.ar.

ZonaJobs es del mismo grupo (Navent) que Bumeran y comparte arquitectura, así
que reutiliza la lógica de `bumeran.py`: intenta `__NEXT_DATA__` primero y,
si ya no está presente, renderiza con Playwright (una sola sesión de browser
reutilizada entre keywords) y aplica la misma heurística de extracción de
avisos por patrón de URL. Ver el docstring de `scrapers/bumeran.py` para el
detalle de esa heurística y sus límites.
"""

import logging
from urllib.parse import quote

from scrapers.base import extract_next_data, fetch
from scrapers.bumeran import _dig_avisos, _parse_rendered_avisos

logger = logging.getLogger("oportunidades")

BASE_URL = "https://www.zonajobs.com.ar"
_JOB_LINK_HREF_HINT = "/empleos/"


def _search_url(keyword):
    slug = quote(keyword.strip().lower().replace(" ", "-"))
    return f"{BASE_URL}/empleos-busqueda-{slug}.html"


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
                        "ZonaJobs: no se pudo obtener __NEXT_DATA__ ni renderizar "
                        "la pagina con Playwright para '%s'",
                        kw,
                    )
                    continue
                avisos_render = _parse_rendered_avisos(html, BASE_URL, "ZonaJobs")
                if not avisos_render:
                    save_debug_html(html, "zonajobs")
                    logger.warning(
                        "ZonaJobs: la pagina se renderizo pero no se encontraron "
                        "avisos con la heuristica actual; revisar "
                        "data/debug_zonajobs.html y ajustar _parse_rendered_avisos "
                        "en scrapers/bumeran.py"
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
                        "fuente": "ZonaJobs",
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
