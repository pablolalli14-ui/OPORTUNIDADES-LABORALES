"""Renderizado con navegador headless (Playwright) para sitios SPA.

Sitios como Bumeran y ZonaJobs dejaron de exponer sus resultados de
búsqueda en el HTML inicial (pasaron a ser 100% client-side), así que
`requests` + BeautifulSoup ya no alcanza para leerlos. Este módulo abre la
página en un Chromium headless, espera a que el JS termine de renderizar, y
devuelve el HTML final para parsear igual que cualquier otro scraper.

Requiere `pip install playwright` y, la primera vez, `playwright install
chromium` (en este entorno de desarrollo ya viene preinstalado en
`/opt/pw-browsers`).
"""

import logging
import time

from scrapers.base import DEFAULT_HEADERS, RATE_LIMIT_SECONDS, USER_AGENT

logger = logging.getLogger("oportunidades")


class RenderedSession:
    """Sesión de navegador headless reutilizable entre varias URLs.

    Abrir un Chromium por URL es lento (varios segundos cada vez); cuando un
    scraper necesita renderizar N keywords conviene abrir el browser una
    sola vez con `with RenderedSession() as session:` y llamar a
    `session.fetch(url, ...)` por cada una.
    """

    def __init__(self):
        self._playwright = None
        self._browser = None
        self.disponible = True

    def __enter__(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            logger.warning(
                "Playwright no esta instalado (pip install playwright && "
                "playwright install chromium); no se puede renderizar paginas SPA"
            )
            self.disponible = False
            return self

        try:
            self._playwright = sync_playwright().start()
            self._browser = self._playwright.chromium.launch(headless=True)
        except Exception as exc:
            logger.warning("No se pudo iniciar Playwright/Chromium (%s)", exc)
            self.disponible = False
        return self

    def __exit__(self, *exc_info):
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()

    def fetch(self, url, wait_selector=None, timeout=15000):
        """Devuelve el HTML de `url` ya renderizado, o `None` si falla."""
        if not self.disponible:
            return None

        time.sleep(RATE_LIMIT_SECONDS)
        try:
            page = self._browser.new_page(
                user_agent=USER_AGENT,
                extra_http_headers={
                    k: v for k, v in DEFAULT_HEADERS.items() if k != "User-Agent"
                },
            )
            try:
                page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                if wait_selector:
                    try:
                        page.wait_for_selector(wait_selector, timeout=timeout)
                    except Exception:
                        logger.warning(
                            "No aparecio el selector esperado '%s' en %s "
                            "(la pagina puede haber cambiado de estructura)",
                            wait_selector,
                            url,
                        )
                else:
                    try:
                        page.wait_for_load_state("networkidle", timeout=timeout)
                    except Exception:
                        pass
                return page.content()
            finally:
                page.close()
        except Exception as exc:
            logger.warning("No se pudo renderizar %s con Playwright (%s)", url, exc)
            return None


def fetch_rendered_html(url, wait_selector=None, timeout=15000):
    """Atajo para renderizar una única URL (abre y cierra su propio browser).

    Si vas a renderizar varias URLs seguidas (ej. un scraper iterando
    keywords), usá `RenderedSession` directamente para no pagar el costo de
    abrir un Chromium nuevo por cada una.
    """
    with RenderedSession() as session:
        return session.fetch(url, wait_selector=wait_selector, timeout=timeout)


def save_debug_html(html, name):
    """Vuelca `html` a data/debug_<name>.html para inspeccionar selectores rotos."""
    import os

    if not html:
        return
    os.makedirs("data", exist_ok=True)
    path = os.path.join("data", f"debug_{name}.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    logger.info("HTML de depuracion guardado en %s", path)
