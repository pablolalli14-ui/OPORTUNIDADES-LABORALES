"""Scraper para zonajobs.com.ar.

ZonaJobs es del mismo grupo (Navent) que Bumeran y comparte la misma
arquitectura Next.js con __NEXT_DATA__, así que reutilizamos la lógica de
extracción de bumeran.py y solo cambiamos la URL base.
"""

import logging
from urllib.parse import quote

from scrapers.base import extract_next_data, fetch
from scrapers.bumeran import _dig_avisos

logger = logging.getLogger("oportunidades")

BASE_URL = "https://www.zonajobs.com.ar"


def _search_url(keyword):
    slug = quote(keyword.strip().lower().replace(" ", "-"))
    return f"{BASE_URL}/empleos-busqueda-{slug}.html"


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
                "ZonaJobs: la pagina ya no trae __NEXT_DATA__ (paso a ser SPA "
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
                    "fuente": "ZonaJobs",
                    "fecha_publicacion": aviso.get("fechaPublicacion") or aviso.get("published_date") or "",
                    "descripcion": aviso.get("detalle") or aviso.get("description") or "",
                }
            )
            if len(resultados) >= max_results:
                return resultados
    return resultados
