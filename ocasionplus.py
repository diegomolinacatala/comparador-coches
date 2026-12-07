import json
from bs4 import BeautifulSoup
from esquema import crear_anuncio
from utils import descargar, guardar_json, normalizar_cambio, normalizar_combustible

FUENTE = "ocasionplus"
DOMINIO = "https://www.ocasionplus.com"
URL_VALENCIA = DOMINIO + "/coches-segunda-mano/valencia"


def url_pagina(numero):
    """Construye la URL de la página del listado de OcasionPlus que queremos descargar."""
    if numero == 1:
        return URL_VALENCIA
    return URL_VALENCIA + "?page=" + str(numero)


def coches_de_pagina(html):
    """Extrae los anuncios del JSON incluido en la página, añade la ubicación que aparece en cada tarjeta y marca los coches que la web identifica como nuevos."""
    soup = BeautifulSoup(html, "html.parser")
    nuevos = rutas_nuevos(soup)
    coches = []
    for script in soup.find_all("script", type="application/ld+json"):
        datos = json.loads(script.string)
        if datos.get("@type") == "ItemList":
            for coche in datos["itemListElement"]:
                if coche.get("@type") != "Vehicle":
                    continue
                oferta = coche["offers"]
                url = oferta["url"]
                ruta = url.replace(DOMINIO, "")
                coche["ubicacion"] = buscar_ubicacion(soup, ruta)
                coche["es_nuevo"] = ruta in nuevos
                coches.append(coche)
    return coches


def rutas_nuevos(soup):
    """Busca los enlaces de los coches nuevos y devuelve sus rutas (sin los parámetros de la URL)"""
    rutas = []
    for a in soup.find_all("a"):
        href = a.get("href")
        if href is not None and "condition=new" in href:
            rutas.append(href.split("?")[0])
    return rutas


def buscar_ubicacion(soup, ruta):
    """Busca la tarjeta de un coche en el HTML y devuelve la ubicación que aparece en ella"""
    tarjeta = soup.find("a", href=ruta)
    if tarjeta is None:
        return None
    ubicacion = tarjeta.find("div", attrs={"data-test": "div-dealer"})
    if ubicacion is None:
        return None
    return ubicacion.get_text(" ", strip=True)


def convertir(coche):
    """Pasa un coche de OcasionPlus al formato común."""
    marca = coche["brand"]["name"]
    nombre = coche["name"]
    modelo = nombre
    if nombre.startswith(marca + " "):
        modelo = nombre[len(marca) + 1:]

    version = coche["model"]
    if version.lower().startswith(nombre.lower() + " "):
        version = version[len(nombre) + 1:]
    
    provincia = None
    if coche["ubicacion"] is not None:
        provincia = coche["ubicacion"].split(" - ")[0]

    url = coche["offers"]["url"]
    return crear_anuncio(
        fuente=FUENTE,
        id_anuncio=url.split("-")[-1], 
        url=url,
        marca=marca,
        modelo=modelo,
        version=version,
        año=int(coche["productionDate"][:4]),
        km=int(coche["mileageFromOdometer"]["value"]),
        combustible=normalizar_combustible(coche["fuelType"]),
        cambio=normalizar_cambio(coche["vehicleTransmission"]),
        precio_contado=int(coche["offers"]["price"]),
        provincia=provincia,
        tipo_vendedor="profesional",
    )


def extraer(max_paginas=1):
    """Recoge anuncios de segunda mano sin repetirlos."""
    anuncios = []
    ids_vistos = set()
    for numero in range(1, max_paginas + 1):
        html = descargar(url_pagina(numero))
        coches = coches_de_pagina(html)
        print("  Página", numero, ":", len(coches), "coches")
        for coche in coches:
            if coche["es_nuevo"]:
                continue
            anuncio = convertir(coche)
            id_anuncio = anuncio["id_anuncio"]
            if id_anuncio in ids_vistos:
                continue
            ids_vistos.add(id_anuncio)
            anuncios.append(anuncio)
    return anuncios


if __name__ == "__main__":
    anuncios = extraer(max_paginas=2)
    guardar_json(anuncios, "datos/ocasionplus.json")
    print("Guardados", len(anuncios), "anuncios en datos/ocasionplus.json")
