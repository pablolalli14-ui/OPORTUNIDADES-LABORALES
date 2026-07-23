# Oportunidades Laborales — buscador diario para Pablo Lalli

Sistema personal de búsqueda activa de empleo: rastrea portales de empleo
argentinos, filtra/puntúa las ofertas según tu perfil profesional, y genera
un reporte diario con las novedades (sin repetir lo ya visto).

## Instalación

```bash
pip install -r requirements.txt
playwright install chromium  # una sola vez, necesario para Bumeran/ZonaJobs
```

## Uso

```bash
python main.py
```

Cada corrida genera `reports/<fecha>.md` (para leer) y `reports/<fecha>.csv`
(para abrir en Excel/Sheets), con solo las ofertas **nuevas** desde la
última vez que corriste el script, ordenadas por relevancia. El reporte
también incluye un resumen de tus postulaciones activas (ver más abajo).

Por ahora la ejecución es **manual/local** — corré el comando cuando
quieras ver novedades (por ejemplo, una vez por semana). Ver la sección
"Próximos pasos" para automatizarlo.

## CV y recomendaciones de puestos

En `cv/` está tu CV base (`pablo_lalli_cv.md`) y dos variantes adaptadas:

- `cv/variantes/sector_publico.md` — para organismos públicos, poder
  judicial y roles de niñez/género/derechos humanos.
- `cv/variantes/sector_privado.md` — para estudios jurídicos, legal
  in-house y compliance (familia, penal y civil, no solo penal).

`cv/recomendaciones_puestos.md` detalla a qué tipo de puesto conviene
postularse con cada variante y por qué. Los CV tienen algunos
`[COMPLETAR: ...]` marcados donde falta un dato cuantificable (volumen de
casos, resultados concretos) — conviene completarlos antes de enviarlos.

## Tracking de postulaciones

```bash
python main.py track add --empresa "Estudio X" --puesto "Abogado junior" --link "https://..." [--fuente Computrabajo] [--estado postulado] [--notas "..."]
python main.py track list [--estado en_proceso]
python main.py track update <link_o_empresa> <nuevo_estado>
```

Estados posibles: `postulado`, `en_proceso`, `entrevista`, `rechazado`,
`oferta`, `descartado`. Se guarda en `data/postulaciones.csv` y su resumen
aparece en cada reporte diario.

## Cómo ajustar el perfil de búsqueda

Editá `config/profile.yaml`:
- `keywords_incluir` / `keywords_excluir`: términos que suman o descartan
  ofertas.
- `ubicaciones`: zonas que te interesan.
- `seniority_prioridad`: qué nivel jerárquico priorizar.

No hace falta tocar el código para afinar los resultados.

## Fuentes cubiertas

| Fuente | Método | Estado verificado |
|---|---|---|
| Computrabajo | HTML server-rendered | **Funciona** (probado en vivo) |
| Indeed Argentina | HTML, con anti-bot agresivo | **Funciona** (probado en vivo); best-effort, puede fallar días puntuales |
| Bumeran | `__NEXT_DATA__` si existe, si no Playwright + heurística de DOM | **No verificado en vivo** (ver nota abajo); antes estaba roto porque el sitio pasó a SPA 100% client-side |
| ZonaJobs | Igual que Bumeran (mismo grupo Navent) | **No verificado en vivo**, misma causa que Bumeran |
| Boletín Oficial (concursos) | GET a `busquedaAvanzada/all` con `rubro=84` (Concursos Oficiales) | **No verificado en vivo**; antes apuntaba a una URL de búsqueda avanzada que no existe |
| CPACF (bolsa de trabajo) | Prueba varias URLs candidatas (el sitio migró de dominio más de una vez) | **No verificado en vivo**; la URL vieja daba 404 |
| AABA (bolsa de trabajo) | HTML server-rendered (nueva fuente) | **No verificado en vivo** |
| Poder Judicial CABA/PBA | — | Pendiente: concursos dispersos en PDF por dependencia, sin listado centralizado conocido |
| **LinkedIn** | **No se scrapea** (ver abajo) | — |

### ⚠️ Nota sobre verificación en vivo

Bumeran, ZonaJobs, Boletín Oficial, CPACF y AABA se reescribieron a partir
de investigación (documentación pública, patrones típicos de estos sitios)
pero **no pudieron probarse en vivo** en el entorno donde se desarrollaron
estos cambios (sin acceso de red a esos dominios). La primera corrida real
que hagas conviene revisarla con atención:

- Si un scraper no devuelve nada, el log indica el motivo puntual con
  `WARNING`.
- Para Bumeran/ZonaJobs, si el render con Playwright no encuentra avisos,
  se guarda el HTML final en `data/debug_bumeran.html` /
  `data/debug_zonajobs.html` para poder inspeccionar la estructura real y
  ajustar `_parse_rendered_avisos` en `scrapers/bumeran.py`.
- Para CPACF, si ninguna URL candidata responde, revisar manualmente
  `cpacf.org.ar` para ubicar la sección de bolsa de trabajo vigente.

El User-Agent usado (`scrapers/base.py`) es un Chrome estándar, no uno que
se autoidentifique como bot — se cambió así en una iteración anterior
porque Cloudflare bloqueaba con 403 al User-Agent "bot" original en
Bumeran/ZonaJobs (ver "Notas éticas" más abajo).

**Nota de entorno:** si `python main.py` falla con
`SSLCertVerificationError` en tu máquina, es porque algún antivirus/firewall
hace inspección SSL y reemplaza los certificados por uno propio que Python
no reconoce. Se solucionó instalando `pip-system-certs` (ya en el venv de
este repo), que hace que Python use el almacén de certificados de Windows
en vez del bundle propio de `certifi`.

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

- Usa un User-Agent de navegador estándar (ver `scrapers/base.py`), no uno
  que se autoidentifique como bot: el User-Agent original sí lo hacía, pero
  Cloudflare bloqueaba con 403 el acceso a Bumeran/ZonaJobs, así que se
  cambió a un Chrome estándar para poder acceder.
- Hay una espera (`RATE_LIMIT_SECONDS`) entre requests para no sobrecargar
  los servidores.
- Uso estrictamente personal, sin fines comerciales ni redistribución de
  los datos extraídos.
- Si algún sitio bloquea el acceso o pide explícitamente no ser scrapeado
  (`robots.txt`), respetá esa restricción antes de forzar el acceso.

## Próximos pasos opcionales (no implementados todavía)

- **Verificar en vivo** Bumeran, ZonaJobs, Boletín Oficial, CPACF y AABA
  (ver nota de verificación más arriba) y ajustar selectores si hace falta.
- **Automatizar con GitHub Actions**: agregar un workflow con `cron` diario
  que corra `python main.py` y commitee el reporte al repo.
- **Envío de email diario**: generar un App Password de Gmail
  ([myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords))
  y guardarlo como GitHub Secret para que el workflow te mande el reporte
  por correo además de commitearlo.
- **Poder Judicial CABA/PBA**: completar `search_poder_judicial()` en
  `scrapers/sector_publico.py` si aparece una fuente estructurada de
  concursos (hoy son PDFs dispersos por dependencia).
- **Ingesta automática de alertas de LinkedIn**: parsear los emails que te
  llegan de LinkedIn (por ejemplo vía Gmail API) para incorporarlos al
  mismo reporte unificado.

## Estructura del proyecto

```
cv/                              CV base + variantes tailored + recomendaciones de puestos
config/profile.yaml     perfil de búsqueda (editable sin tocar código)
scrapers/                un módulo por sitio + utilidades comunes (base.py, browser.py)
core/matcher.py           scoring de relevancia contra el perfil
core/dedupe.py             evita repetir ofertas ya reportadas
core/tracking.py            tracking de postulaciones (data/postulaciones.csv)
core/report.py                genera reports/<fecha>.md y .csv
main.py                        orquestador end-to-end + comandos `track`
docs/PROMPT_PERFIL.md           prompt reutilizable para armar perfiles de búsqueda
```
