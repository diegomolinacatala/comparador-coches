'Extractor de datos de la web coches.com'

import json

from bs4 import BeautifulSoup

from esquema import crear_anuncio
from utils import descargar, guardar_json, normalizar_cambio, normalizar_combustible

FUENTE = "cochescom"
DOMINIO = "https://www.coches.com"
URL_LISTADO = DOMINIO + "/coches-segunda-mano/coches-ocasion.htm"


def url_pagina(numero):
    if numero == 1:
        return URL_LISTADO
    return URL_LISTADO + "?page=" + str(numero)


def coches_de_pagina(html):
    'Devuelve la lista de coches de una página'
    soup = BeautifulSoup(html, "html.parser")
    script = soup.find("script", id="__NEXT_DATA__")
    if script is None:
        return []
    datos = json.loads(script.string)
    coches = datos["props"]["pageProps"]["classifieds"]["classifiedList"]
    enlaces = enlaces_de_pagina(soup)
    for coche in coches:
        coche["enlace"] = enlaces.get(coche["visibleId"])
    return coches


def enlaces_de_pagina(soup):
    'Devuelve un diccionario {visibleId: enlace a la ficha} con los enlaces del HTML.'
    enlaces = {}
    for a in soup.find_all("a"):
        href = a.get("href")
        if href is not None and "?id=" in href:
            id_coche = href.split("?id=")[1]
            if href.startswith("/"):
                href = DOMINIO + href
            enlaces[id_coche] = href
    return enlaces



def convertir(coche):
    'Convierte un coche de coches.com al formato común que hemos elegido en todas.'
    año = None
    if coche.get("registration") and coche["registration"].get("year"):
        año = int(coche["registration"]["year"])  # IMPORTANTE ACORDARME: el año viene como texto

    tipo_vendedor = "desconocido"
    if coche.get("dealer"):
        if coche["dealer"].get("type") == "INDIVIDUAL":
            tipo_vendedor = "particular"
        else:
            tipo_vendedor = "profesional"

    provincia = None
    if coche.get("currentProvince"):
        provincia = coche["currentProvince"]["name"]

    anuncio = crear_anuncio(
        fuente=FUENTE,
        id_anuncio=coche["visibleId"],
        url=coche["enlace"],
        marca=coche["make"]["name"],
        modelo=coche["model"]["name"],
        version=coche["version"]["name"],
        año=año,
        km=coche["mileage"]["amount"],
        combustible=normalizar_combustible(coche["fuel"]["name"]),
        cambio=normalizar_cambio(coche["transmission"]["name"]),
        precio_contado=coche["price"]["amount"],
        provincia=provincia,
        tipo_vendedor=tipo_vendedor)

    return anuncio


def extraer(max_paginas=1):
    '''Descarga las primeras (max_paginas) páginas y devuelve una lista en la que cada diccionario es un anuncio de un coche
    usamos anuncio por matrícula para solucionar el problema de los vendedores que ponen el mismo coche en distintas provincias'''

    anuncios = []
    ids_vistos = set()
    anuncios_por_matricula = {}

    for numero in range(1, max_paginas + 1):
        html = descargar(url_pagina(numero))
        coches = coches_de_pagina(html)
        print("  Página", numero, ":", len(coches), "coches")

        for coche in coches:
            if coche["isKm0"]:
                continue
            if coche["visibleId"] in ids_vistos:
                continue

            ids_vistos.add(coche["visibleId"])
            anuncio = convertir(coche)

            matricula = None
            if coche.get("registration"):
                matricula = coche["registration"].get("plate")

            if matricula and matricula in anuncios_por_matricula:
                anterior = anuncios_por_matricula[matricula]
                anterior["provincia"] = juntar_provincias(anterior["provincia"], anuncio["provincia"])
                continue

            if matricula:
                anuncios_por_matricula[matricula] = anuncio
            anuncios.append(anuncio)

    return anuncios


def juntar_provincias(provincias, nueva):
    'solo pasa cuando un vendedor pone el mismo coche en distintas provincias'
    if nueva is None:
        return provincias
    if provincias is None:
        return nueva
    if nueva in provincias.split(" / "):
        return provincias
    return provincias + " / " + nueva


if __name__ == "__main__":
    anuncios = extraer(max_paginas=5)
    guardar_json(anuncios, "datos/cochescom.json")
    print("Guardados", len(anuncios), "anuncios en datos/cochescom.json")
