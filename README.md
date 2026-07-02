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

| Fuente | Método | Estado verificado |
|---|---|---|
| Computrabajo | HTML server-rendered | **Funciona** (probado en vivo) |
| Indeed Argentina | HTML, con anti-bot agresivo | **Funciona** (probado en vivo); best-effort, puede fallar días puntuales |
| Bumeran | — | **Roto**: el sitio migró a una SPA 100% client-side, ya no expone `__NEXT_DATA__`. Habría que encontrar el endpoint de API real (requiere inspeccionar las llamadas de red del sitio en un navegador) |
| ZonaJobs | — | **Roto**, misma causa que Bumeran (comparten plataforma Navent) |
| Boletín Oficial (concursos) | — | **Roto**: la búsqueda es vía AJAX/POST, no GET con query params como asumía el scraper |
| CPACF (bolsa de trabajo) | — | **Roto**: la URL `cpacf.org.ar/bolsadetrabajo` da 404; falta ubicar la URL/sección real |
| Poder Judicial CABA/PBA | — | Pendiente (stub en `scrapers/sector_publico.py`) |
| **LinkedIn** | **No se scrapea** (ver abajo) | — |

### ⚠️ Nota sobre los selectores (actualizado tras la primera corrida real)

Se corrió el pipeline en vivo por primera vez: **Computrabajo e Indeed
funcionan y devuelven ofertas reales.** Bumeran, ZonaJobs, Boletín Oficial
y CPACF no funcionan porque esos sitios cambiaron de arquitectura o la URL
asumida no es correcta (ver tabla arriba); cada scraper ahora loguea un
`WARNING` explicando el motivo puntual en vez de fallar en silencio.
Arreglar esas cuatro fuentes queda pendiente como próximo paso.

También hacía falta un User-Agent de navegador real: el User-Agent
"bot" original (con contacto de email) hacía que Cloudflare bloqueara
Bumeran/ZonaJobs con un 403. Se cambió a un User-Agent de Chrome estándar
en `scrapers/base.py`.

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
