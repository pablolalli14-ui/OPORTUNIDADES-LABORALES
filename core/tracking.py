"""Tracking de postulaciones en data/postulaciones.csv.

Registro plano (mismo patrón que data/seen_jobs.json) de a qué ofertas te
postulaste y en qué estado está cada una, para no perder el hilo cuando
tenés varias postulaciones abiertas a la vez.
"""

import csv
import os
from datetime import date

POSTULACIONES_PATH = "data/postulaciones.csv"
CAMPOS = ["fecha", "empresa", "puesto", "fuente", "link", "estado", "notas"]
ESTADOS_VALIDOS = [
    "postulado",
    "en_proceso",
    "entrevista",
    "rechazado",
    "oferta",
    "descartado",
]


def _leer_todas():
    if not os.path.exists(POSTULACIONES_PATH):
        return []
    with open(POSTULACIONES_PATH, "r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _escribir_todas(filas):
    os.makedirs(os.path.dirname(POSTULACIONES_PATH), exist_ok=True)
    with open(POSTULACIONES_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CAMPOS)
        writer.writeheader()
        writer.writerows(filas)


def agregar_postulacion(empresa, puesto, link, fuente="", estado="postulado", notas="", fecha=None):
    if estado not in ESTADOS_VALIDOS:
        raise ValueError(f"Estado invalido '{estado}'. Opciones: {', '.join(ESTADOS_VALIDOS)}")
    filas = _leer_todas()
    fila = {
        "fecha": fecha or date.today().isoformat(),
        "empresa": empresa,
        "puesto": puesto,
        "fuente": fuente,
        "link": link,
        "estado": estado,
        "notas": notas,
    }
    filas.append(fila)
    _escribir_todas(filas)
    return fila


def listar_postulaciones(estado=None):
    filas = _leer_todas()
    if estado:
        filas = [f for f in filas if f["estado"] == estado]
    return filas


def actualizar_estado(link_o_empresa, nuevo_estado):
    if nuevo_estado not in ESTADOS_VALIDOS:
        raise ValueError(f"Estado invalido '{nuevo_estado}'. Opciones: {', '.join(ESTADOS_VALIDOS)}")
    filas = _leer_todas()
    actualizadas = 0
    for fila in filas:
        if fila["link"] == link_o_empresa or fila["empresa"] == link_o_empresa:
            fila["estado"] = nuevo_estado
            actualizadas += 1
    if actualizadas:
        _escribir_todas(filas)
    return actualizadas


def resumen_por_estado():
    filas = _leer_todas()
    resumen = {estado: 0 for estado in ESTADOS_VALIDOS}
    for fila in filas:
        if fila["estado"] in resumen:
            resumen[fila["estado"]] += 1
    return resumen
