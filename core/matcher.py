"""Puntúa y filtra ofertas según config/profile.yaml.

No se descarta nada de forma dura salvo coincidencias con keywords_excluir.
Todo lo demás suma o resta puntaje para ordenar el reporte de mayor a menor
relevancia; así el usuario ve primero lo más afín pero no pierde ofertas
"raras" que igual podrían interesarle.
"""


def _texto_oferta(oferta):
    return " ".join(
        str(oferta.get(campo, ""))
        for campo in ("titulo", "empresa", "ubicacion", "modalidad", "descripcion")
    ).lower()


def score(oferta, profile):
    texto = _texto_oferta(oferta)
    puntos = 0

    for kw in profile.get("keywords_excluir", []):
        if kw.lower() in texto:
            return None  # descarte duro

    for kw in profile.get("keywords_incluir", []):
        if kw.lower() in texto:
            puntos += 2

    for ubicacion in profile.get("ubicaciones", []):
        if ubicacion.lower() in texto:
            puntos += 1

    for modalidad in profile.get("modalidades_valoradas", []):
        if modalidad.lower() in texto:
            puntos += 1

    for idioma in profile.get("idiomas_valorados", []):
        if idioma.lower() in texto:
            puntos += 1

    for termino, peso in profile.get("seniority_prioridad", {}).items():
        if termino.lower() in texto:
            puntos += peso
            break

    return puntos


def filtrar_y_puntuar(ofertas, profile):
    puntuadas = []
    for oferta in ofertas:
        puntos = score(oferta, profile)
        if puntos is None:
            continue
        oferta_con_score = {**oferta, "score": puntos}
        puntuadas.append(oferta_con_score)
    puntuadas.sort(key=lambda o: o["score"], reverse=True)
    return puntuadas
