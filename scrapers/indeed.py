"""Scraper best-effort para ar.indeed.com.

Indeed aplica bloqueos anti-bot agresivos (a veces devuelve captcha incluso
con headers realistas). Este scraper puede fallar días puntuales: eso está
contemplado por el orquestador (main.py), que ignora fuentes que fallan sin
romper el resto del pipeline. No insistir con reintentos agresivos: eso
sería mal comportamiento hacia el sitio y puede derivar en bloqueo de IP.
"""

from urllib.parse import quote

from bs4 import BeautifulSoup

from scrapers.base import fetch

BASE_URL = "https://ar.indeed.com"


def _search_url(keyword):
    return f"{BASE_URL}/jobs?q={quote(keyword)}&l=Argentina"


def search(keywords, max_results=25):
    resultados = []
    vistos = set()
    for kw in keywords:
        try:
            resp = fetch(_search_url(kw))
        except Exception:
            continue
        soup = BeautifulSoup(resp.text, "lxml")
        tarjetas = soup.select("div.job_seen_beacon, td.resultContent")
        for tarjeta in tarjetas:
            link = tarjeta.select_one("a[href*='/rc/clk'], a.jcs-JobTitle, h2 a")
            if not link or not link.get("href"):
                continue
            href = link["href"]
            url = href if href.startswith("http") else BASE_URL + href
            if url in vistos:
                continue
            vistos.add(url)

            empresa_tag = tarjeta.select_one("span.companyName, [data-testid='company-name']")
            ubicacion_tag = tarjeta.select_one("div.companyLocation, [data-testid='text-location']")

            resultados.append(
                {
                    "titulo": link.get_text(strip=True) or "(sin título)",
                    "empresa": empresa_tag.get_text(strip=True) if empresa_tag else "No especificada",
                    "ubicacion": ubicacion_tag.get_text(strip=True) if ubicacion_tag else "No especificada",
                    "modalidad": "",
                    "url": url,
                    "fuente": "Indeed",
                    "fecha_publicacion": "",
                    "descripcion": tarjeta.get_text(" ", strip=True)[:300],
                }
            )
            if len(resultados) >= max_results:
                return resultados
    return resultados
