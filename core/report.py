"""Genera el reporte diario en Markdown y CSV dentro de reports/."""

import csv
import os
from datetime import date

REPORTS_DIR = "reports"


def _paths(fecha):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    base = os.path.join(REPORTS_DIR, fecha)
    return base + ".md", base + ".csv"


def generar_reporte(ofertas, fecha=None, resumen_postulaciones=None):
    fecha = fecha or date.today().isoformat()
    md_path, csv_path = _paths(fecha)

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# Oportunidades laborales - {fecha}\n\n")

        if resumen_postulaciones is not None:
            f.write("## Postulaciones activas\n\n")
            if not any(resumen_postulaciones.values()):
                f.write("Todavía no registraste postulaciones "
                        "(`python main.py track add ...`).\n\n")
            else:
                for estado, cantidad in resumen_postulaciones.items():
                    if cantidad:
                        f.write(f"- **{estado}:** {cantidad}\n")
                f.write("\n")

        if not ofertas:
            f.write("No se encontraron ofertas nuevas hoy.\n")
        else:
            f.write(f"{len(ofertas)} ofertas nuevas, ordenadas por relevancia.\n\n")
            for o in ofertas:
                f.write(f"## {o['titulo']} ({o['score']} pts)\n")
                f.write(f"- **Empresa:** {o['empresa']}\n")
                f.write(f"- **Ubicación:** {o['ubicacion']}\n")
                if o.get("modalidad"):
                    f.write(f"- **Modalidad:** {o['modalidad']}\n")
                f.write(f"- **Fuente:** {o['fuente']}\n")
                if o.get("fecha_publicacion"):
                    f.write(f"- **Publicado:** {o['fecha_publicacion']}\n")
                f.write(f"- **Link:** {o['url']}\n\n")

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        campos = ["score", "titulo", "empresa", "ubicacion", "modalidad", "fuente", "fecha_publicacion", "url"]
        writer = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        writer.writeheader()
        for o in ofertas:
            writer.writerow(o)

    return md_path, csv_path
