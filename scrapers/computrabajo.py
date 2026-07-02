"""Scraper para ar.computrabajo.com.

A diferencia de Bumeran/ZonaJobs, Computrabajo renderiza el listado en HTML
del lado del servidor, así que se parsea directamente con BeautifulSoup.
"""

from urllib.parse import quote

from bs4 import BeautifulSoup

from scrapers.base import fetch

BASE_URL = "https://ar.computrabajo.com"


def _search_url(keyword, page=1):
    q = quote(keyword.strip())
    url = f"{BASE_URL}/trabajo-de-{quote(keyword.strip().lower().replace(' ', '-'))}"
    if page > 1:
        url += f"?p={page}"
    return url


def search(keywords, max_results=25):
    resultados = []
    vistos = set()
    for kw in keywords:
        try:
            resp = fetch(_search_url(kw))
        except Exception:
            continue
        soup = BeautifulSoup(resp.text, "lxml")
        articulos = soup.select("article.box_offer") or soup.select("article")
        for art in articulos:
            link = art.select_one("a.js-o-link, h2 a, a[href*='/ofertas-de-trabajo/']")
            if not link or not link.get("href"):
                continue
            href = link["href"]
            url = href if href.startswith("http") else BASE_URL + href
            if url in vistos:
                continue
            vistos.add(url)

            empresa_tag = art.select_one("a[offer-grid-article-company-url]")
            ubicacion_tag = art.select_one("p.fs16.fc_base.mt5:not(.dFlex) span.mr10")

            resultados.append(
                {
                    "titulo": link.get_text(strip=True) or "(sin título)",
                    "empresa": empresa_tag.get_text(strip=True) if empresa_tag else "No especificada",
                    "ubicacion": ubicacion_tag.get_text(strip=True) if ubicacion_tag else "No especificada",
                    "modalidad": "",
                    "url": url,
                    "fuente": "Computrabajo",
                    "fecha_publicacion": "",
                    "descripcion": art.get_text(" ", strip=True)[:300],
                }
            )
            if len(resultados) >= max_results:
                return resultados
    return resultados
