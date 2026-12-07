'FORMATO COMÚN EN EL QUE HEMOS DECIDIDO DEJAR LOS DATOS'

from datetime import date

COMBUSTIBLES = ["gasolina", "diesel", "hibrido", "hibrido_enchufable", "electrico", "glp", "gnc"]
CAMBIOS = ["manual", "automatico"]
TIPOS_VENDEDOR = ["profesional", "particular", "desconocido"]


def crear_anuncio(fuente, id_anuncio, url, marca, modelo, version, año, km, combustible, cambio, precio_contado, provincia, tipo_vendedor):
    dic = {"fuente": fuente,
        "id_anuncio": str(id_anuncio),
        "url": url,
        "marca": marca,
        "modelo": modelo,
        "version": version,
        "año": año,
        "km": km,
        "combustible": combustible,
        "cambio": cambio,
        "precio_contado": precio_contado,
        "provincia": provincia,
        "tipo_vendedor": tipo_vendedor,
        "fecha_recogida": str(date.today())}
    return dic


def validar_anuncio(anuncio):
    problemas = []
    for campo in ["fuente", "id_anuncio", "url", "marca", "modelo"]:
        if not anuncio.get(campo):
            problemas.append("Falta " + campo)

    precio = anuncio.get("precio_contado")
    if not isinstance(precio, (int, float)) or precio <= 0:
        problemas.append("Precio no válido")

    anyo = anuncio.get("año")
    if not isinstance(anyo, int):
        problemas.append("Año no válido")

    km = anuncio.get("km")
    if not isinstance(km, int) or km < 0:
        problemas.append("Kilometraje no válido")

    combustible = anuncio.get("combustible")
    if combustible not in COMBUSTIBLES:
        problemas.append("Combustible no reconocido: " + str(combustible))

    cambio = anuncio.get("cambio")
    if cambio not in CAMBIOS:
        problemas.append("Cambio no reconocido: " + str(cambio))

    vendedor = anuncio.get("tipo_vendedor")
    if vendedor not in TIPOS_VENDEDOR:
        problemas.append("Tipo de vendedor no reconocido")

    return problemas
