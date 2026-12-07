'Extractor de datos de la web autohero.com'

import json
import time

import requests

from esquema import crear_anuncio
from utils import CABECERAS, ESPERA, guardar_json

FUENTE = "autohero"
DOMINIO = "https://www.autohero.com"
# la web pide los coches a esta dirección, lo vimos en la pestaña Red del navegador
URL_API = DOMINIO + "/v1/retail-customer-gateway/graphql/searchAdV9AdsV2"
COCHES_POR_PAGINA = 24

# es la misma petición que hace la web, copiada tal cual de la pestaña Red
# solo cambiamos el offset para pedir los siguientes 24 coches
CUERPO = {
    "operationName": "searchAdV9AdsV2",
    "variables": {
        "search": {
            "offset": 0,
            "limit": COCHES_POR_PAGINA,
            "sort": "most_popular",
            "filter": {"field": "countryCode", "op": "eq", "value": "ES"},
            "aggs": [],
            "postFilter": None,
            "fields": [],
            "properties": {"filterByEligibleDate": True},
        }
    },
    "query": "query searchAdV9AdsV2($search: EsSearchRequestProjectionInput!, $tradeInId: UUID) {\n"
             "  searchAdV9AdsV2(search: $search, tradeInId: $tradeInId)\n}",
}

# el combustible y el cambio vienen como números, los sacamos comparando con lo que pone en la web
# 1140 es semiautomático y 1141 doble embrague, los dos los contamos como automático
COMBUSTIBLES = {1039: "gasolina", 1040: "diesel", 1044: "electrico", 1046: "hibrido"}
CAMBIOS = {1138: "manual", 1139: "automatico", 1140: "automatico", 1141: "automatico"}

# con las dos primeras cifras del código postal sabemos la provincia
PROVINCIAS = {
    "01": "Álava", "02": "Albacete", "03": "Alicante", "04": "Almería", "05": "Ávila",
    "06": "Badajoz", "07": "Baleares", "08": "Barcelona", "09": "Burgos", "10": "Cáceres",
    "11": "Cádiz", "12": "Castellón", "13": "Ciudad Real", "14": "Córdoba", "15": "A Coruña",
    "16": "Cuenca", "17": "Girona", "18": "Granada", "19": "Guadalajara", "20": "Gipuzkoa",
    "21": "Huelva", "22": "Huesca", "23": "Jaén", "24": "León", "25": "Lleida",
    "26": "La Rioja", "27": "Lugo", "28": "Madrid", "29": "Málaga", "30": "Murcia",
    "31": "Navarra", "32": "Ourense", "33": "Asturias", "34": "Palencia", "35": "Las Palmas",
    "36": "Pontevedra", "37": "Salamanca", "38": "Santa Cruz de Tenerife", "39": "Cantabria",
    "40": "Segovia", "41": "Sevilla", "42": "Soria", "43": "Tarragona", "44": "Teruel",
    "45": "Toledo", "46": "Valencia", "47": "Valladolid", "48": "Bizkaia", "49": "Zamora",
    "50": "Zaragoza", "51": "Ceuta", "52": "Melilla",
}


def pedir_pagina(offset):
    'Pide a la API 24 coches empezando en offset y devuelve la lista'

    # esperamos 3 segundos entre peticiones, igual que en las otras webs
    time.sleep(ESPERA)
    CUERPO["variables"]["search"]["offset"] = offset
    # copiamos las cabeceras de utils.py y añadimos que lo que mandamos es JSON
    cabecera = dict(CABECERAS)
    cabecera["Content-Type"] = "application/json"
    # aquí es POST y no GET porque hay que mandarle el cuerpo con la búsqueda
    respuesta = requests.post(URL_API, headers=cabecera, data=json.dumps(CUERPO), timeout=20)
    # si la web responde con error, paramos
    respuesta.raise_for_status()
    datos = respuesta.json()
    return datos["data"]["searchAdV9AdsV2"]["data"]


def euros(precio):
    'El precio viene en céntimos, lo pasamos a euros'
    if not precio:
        return None
    return precio["amountMinorUnits"] // precio["conversionMajor"]


def convertir(coche):
    'Pasa un coche de AutoHero al formato común'

    combustible = COMBUSTIBLES.get(coche["fuelType"])
    # el híbrido enchufable tiene el mismo código que el híbrido, se distingue con isPluginSystem
    if combustible == "hibrido" and coche.get("isPluginSystem"):
        combustible = "hibrido_enchufable"

    # la versión es lo que sale debajo del nombre en la web, viene en dos trozos
    version = ""
    if coche.get("subType"):
        version = coche["subType"]
    if coche.get("subTypeExtra"):
        version = version + " " + coche["subTypeExtra"]
    version = version.strip()
    if version == "":
        version = None

    # la provincia la sacamos del código postal de la sede donde está el coche
    provincia = None
    sede = coche.get("esBranch")
    if sede is not None and sede.get("zipcode"):
        provincia = PROVINCIAS.get(str(sede["zipcode"])[:2])

    anuncio = crear_anuncio(
        fuente=FUENTE,
        id_anuncio=coche["id"],
        # el JSON no trae el enlace entero, lo montamos con el nombre del coche y su id
        url=DOMINIO + "/es/" + coche["carUrlTitle"] + "/id/" + coche["id"] + "/",
        marca=coche["manufacturer"],
        modelo=coche["model"],
        version=version,
        año=coche.get("firstRegistrationYear"),
        km=coche["mileage"]["distance"],
        combustible=combustible,
        cambio=CAMBIOS.get(coche["gearType"]),
        # offerPrice es el precio al contado
        precio_contado=euros(coche.get("offerPrice")),
        provincia=provincia,
        # AutoHero vende sus propios coches, no hay particulares
        tipo_vendedor="profesional")

    return anuncio


def extraer(max_paginas=1):
    'Pide las primeras (max_paginas) páginas a la API y devuelve la lista de anuncios'

    anuncios = []
    # para no guardar el mismo coche dos veces
    ids_vistos = set()
    for numero in range(max_paginas):
        # la página 1 empieza en el coche 0, la 2 en el 24, la 3 en el 48...
        coches = pedir_pagina(numero * COCHES_POR_PAGINA)
        print("  Página", numero + 1, ":", len(coches), "coches")
        # si ya no quedan coches, paramos
        if len(coches) == 0:
            break
        for coche in coches:
            if coche["id"] in ids_vistos:
                continue
            ids_vistos.add(coche["id"])
            anuncios.append(convertir(coche))
    return anuncios


if __name__ == "__main__":
    anuncios = extraer(max_paginas=5)
    guardar_json(anuncios, "datos/autohero.json")
    print("Guardados", len(anuncios), "anuncios en datos/autohero.json")
