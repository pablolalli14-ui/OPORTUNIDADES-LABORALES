"""Persistencia de ofertas ya vistas para no repetir alertas día a día."""

import hashlib
import json
import os

SEEN_JOBS_PATH = os.path.join("data", "seen_jobs.json")


def _hash_url(url):
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def cargar_vistos(path=SEEN_JOBS_PATH):
    if not os.path.exists(path):
        return set()
    with open(path, "r", encoding="utf-8") as f:
        try:
            return set(json.load(f))
        except json.JSONDecodeError:
            return set()


def guardar_vistos(hashes, path=SEEN_JOBS_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sorted(hashes), f, ensure_ascii=False, indent=2)


def filtrar_nuevas(ofertas, path=SEEN_JOBS_PATH):
    """Devuelve solo las ofertas no vistas antes y actualiza el histórico."""
    vistos = cargar_vistos(path)
    nuevas = []
    for oferta in ofertas:
        h = _hash_url(oferta["url"])
        if h in vistos:
            continue
        vistos.add(h)
        nuevas.append(oferta)
    guardar_vistos(vistos, path)
    return nuevas
