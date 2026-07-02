"""Scraper para bumeran.com.ar.

Bumeran es una SPA en Next.js: los resultados de búsqueda vienen embebidos
como JSON dentro de <script id="__NEXT_DATA__">, lo cual es mucho más
confiable que parsear el HTML/CSS renderizado (que cambia seguido).
"""

import logging
from urllib.parse import quote

from scrapers.base import extract_next_data, fetch

logger = logging.getLogger("oportunidades")

BASE_URL = "https://www.bumeran.com.ar"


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


def search(keywords, max_results=25):
    resultados = []
    vistos = set()
    for kw in keywords:
        try:
            resp = fetch(_search_url(kw))
        except Exception:
            continue
        data = extract_next_data(resp.text)
        if not data:
            logger.warning(
                "Bumeran: la pagina ya no trae __NEXT_DATA__ (paso a ser SPA "
                "client-side); scraper desactualizado, requiere API nueva"
            )
            break
        for aviso in _dig_avisos(data):
            url = aviso.get("url") or aviso.get("aviso_url") or ""
            if not url:
                titulo_slug = aviso.get("titulo", "")
                url = f"{BASE_URL}/empleos/{titulo_slug}"
            if url in vistos:
                continue
            vistos.add(url)
            resultados.append(
                {
                    "titulo": aviso.get("titulo") or aviso.get("title") or "(sin título)",
                    "empresa": aviso.get("nombreEmpresa") or aviso.get("company") or "No especificada",
                    "ubicacion": aviso.get("ubicacion") or aviso.get("location") or "No especificada",
                    "modalidad": aviso.get("modalidadTrabajo") or "",
                    "url": url if url.startswith("http") else BASE_URL + url,
                    "fuente": "Bumeran",
                    "fecha_publicacion": aviso.get("fechaPublicacion") or aviso.get("published_date") or "",
                    "descripcion": aviso.get("detalle") or aviso.get("description") or "",
                }
            )
            if len(resultados) >= max_results:
                return resultados
    return resultados
