# Oportunidades Laborales — buscador diario para Pablo Lalli

Sistema personal de búsqueda activa de empleo: rastrea portales de empleo
argentinos, filtra/puntúa las ofertas según tu perfil profesional, y genera
un reporte diario con las novedades (sin repetir lo ya visto).

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

Cada corrida genera `reports/<fecha>.md` (para leer) y `reports/<fecha>.csv`
(para abrir en Excel/Sheets), con solo las ofertas **nuevas** desde la
última vez que corriste el script, ordenadas por relevancia.

Por ahora la ejecución es **manual/local** — corré el comando cuando
quieras ver novedades (por ejemplo, una vez por semana). Ver la sección
"Próximos pasos" para automatizarlo.

## Cómo ajustar el perfil de búsqueda

Editá `config/profile.yaml`:
- `keywords_incluir` / `keywords_excluir`: términos que suman o descartan
  ofertas.
- `ubicaciones`: zonas que te interesan.
- `seniority_prioridad`: qué nivel jerárquico priorizar.

No hace falta tocar el código para afinar los resultados.

## Fuentes cubiertas

| Fuente | Método | Confiabilidad |
|---|---|---|
| Bumeran | JSON embebido (`__NEXT_DATA__`) | Alta |
| ZonaJobs | JSON embebido (`__NEXT_DATA__`) | Alta |
| Computrabajo | HTML server-rendered | Alta |
| Indeed Argentina | HTML, con anti-bot agresivo | Best-effort, puede fallar días puntuales |
| Boletín Oficial (concursos) + CPACF | HTML | Media (MVP, sitios heterogéneos) |
| Poder Judicial CABA/PBA | — | Pendiente (stub en `scrapers/sector_publico.py`) |
| **LinkedIn** | **No se scrapea** (ver abajo) | — |

### ⚠️ Nota importante sobre los selectores

Este proyecto se armó en un entorno con acceso de red restringido a estos
sitios (no pude verificar en vivo el HTML/JSON real de Bumeran,
Computrabajo, ZonaJobs, Indeed, Boletín Oficial ni CPACF). Los scrapers
están escritos con la mejor estimación de su estructura conocida, pero
**es muy probable que algún selector no coincida exactamente** la primera
vez que lo corras en tu máquina. Es normal y esperable: correlo, mirá los
logs (`INFO`/`WARNING` por fuente) y si una fuente da 0 resultados, avisame
el HTML de esa página de búsqueda y ajustamos el selector puntual.

## Por qué no se scrapea LinkedIn

Scrapear LinkedIn con tu sesión iniciada viola sus Términos de Servicio y
puede derivar en el bloqueo de tu cuenta. En cambio, usá su función nativa:

1. Andá a [linkedin.com/jobs](https://www.linkedin.com/jobs/) y buscá, por
   ejemplo, "abogado derecho de familia" en CABA / Remoto.
2. Activá **"Crear alerta de empleo"** en la búsqueda (toggle arriba de los
   resultados).
3. En preferencias de la alerta, elegí frecuencia **"Diaria"** y notificación
   por **email**.
4. Repetí para cada combinación de keyword/ubicación que te interese
   (derecho penal, compliance, sector público, etc.).

Así las ofertas de LinkedIn te llegan igual, todos los días, sin riesgo
para tu cuenta.

## Notas éticas y legales de scraping

- Se identifica con un `User-Agent` propio (ver `scrapers/base.py`) que
  indica que es un bot de uso personal, con contacto de email.
- Hay una espera (`RATE_LIMIT_SECONDS`) entre requests para no sobrecargar
  los servidores.
- Uso estrictamente personal, sin fines comerciales ni redistribución de
  los datos extraídos.
- Si algún sitio bloquea el acceso o pide explícitamente no ser scrapeado
  (`robots.txt`), respetá esa restricción antes de forzar el acceso.

## Próximos pasos opcionales (no implementados todavía)

- **Automatizar con GitHub Actions**: agregar un workflow con `cron` diario
  que corra `python main.py` y commitee el reporte al repo.
- **Envío de email diario**: generar un App Password de Gmail
  ([myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords))
  y guardarlo como GitHub Secret para que el workflow te mande el reporte
  por correo además de commitearlo.
- **Poder Judicial CABA/PBA**: completar `search_poder_judicial()` en
  `scrapers/sector_publico.py` una vez definido el formato de sus
  concursos.
- **Ingesta automática de alertas de LinkedIn**: parsear los emails que te
  llegan de LinkedIn (por ejemplo vía Gmail API) para incorporarlos al
  mismo reporte unificado.

## Estructura del proyecto

```
config/profile.yaml     perfil de búsqueda (editable sin tocar código)
scrapers/                un módulo por sitio + utilidades comunes (base.py)
core/matcher.py           scoring de relevancia contra el perfil
core/dedupe.py             evita repetir ofertas ya reportadas
core/report.py              genera reports/<fecha>.md y .csv
main.py                      orquestador end-to-end
docs/PROMPT_PERFIL.md         prompt reutilizable para armar perfiles de búsqueda
```
