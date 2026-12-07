'''LIMPIA LOS DATOS
Coge los datos de las 4 webs y los unifica, cuando ya están los mete en /datos/catalogo.json'''

import json

from esquema import validar_anuncio
from utils import guardar_json

WEBS = ["flexicar", "ocasionplus", "autohero", "cochescom"]

# Normalizar los nombres distintos de una misma marca en las cuatro webs (revisados a mano)
MARCAS = {"mercedes": "Mercedes-Benz",
    "mercedes benz": "Mercedes-Benz",
    "citroen": "Citroën",
    "citroën": "Citroën",
    "kia": "Kia",
    "seat": "Seat",
    "cupra": "Cupra",
    "mini": "Mini",
    "bmw": "BMW",
    "mg": "MG",
    "ds": "DS",
    "ds automobiles": "DS",
    "byd": "BYD",
    "dr automobiles": "DR",
    "dr": "DR",
    "ssangyong": "SsangYong",
    "ssangyong kgm": "SsangYong"}

# lo mismo con las provincias
PROVINCIAS = { "Palmas, Las": "Las Palmas",
    "Coruña, A": "A Coruña",
    "Rioja, La": "La Rioja",
    "Balears, Illes": "Baleares",
    "Guipúzcoa": "Gipuzkoa",
    "Vizcaya": "Bizkaia",
    "Tenerife": "Santa Cruz de Tenerife"}

# Límites para quitar valores que no tienen sentido
PRECIO_MINIMO = 500
PRECIO_MAXIMO = 500000
KM_MAXIMO = 1000000
AÑO_MINIMO = 1950
AÑO_MAXIMO = 2027


def cargar_anuncios():
    'Lee el JSON de cada web y junta todos los anuncios en una lista (cada anuncio es un diccionario)'
    anuncios = []
    for web in WEBS:
        with open("datos/" + web + ".json", encoding="utf-8") as f:
            datos = json.load(f)
        print(" ", web, ":", len(datos), "anuncios")
        anuncios += datos
    return anuncios


def unificar_marca(marca):
    clave = marca.lower().replace("-", " ")
    if clave in MARCAS:
        return MARCAS[clave]
    # Si viene todo en mayúsculas ("VOLKSWAGEN"), la ponemos como "Volkswagen"
    if marca.isupper():
        return marca.title()
    return marca


def unificar_modelo(marca, modelo):
    # Si repite la marca ("Mini Countryman"), la quitamos menos en DS que sus modelos literalmente se llaman DS (y un número)
    if marca != "DS" and modelo.lower().startswith(marca.lower() + " "):
        modelo = modelo[len(marca) + 1:]
    # Si es una palabra en mayúsculas ("QASHQAI"), la ponemos como "Qashqai"
    if modelo.isupper() and modelo.isalpha() and len(modelo) > 3:
        modelo = modelo.title()
    return modelo


def quitar_tildes(texto):
    texto = texto.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ë", "e")
    return texto


def unificar_version(marca, modelo, version):
    'Se usa solo para mostrar los resultados y lo que hace es que no repita el nombre del modelo cuando pone la versión'
    if version is None:
        return None
    palabras = version.split(" ")
    if quitar_tildes(palabras[0].lower()) != quitar_tildes(marca.lower()):
        return version
    # Quitamos las primeras palabras mientras sean la marca o parte del modelo
    palabras_quitar = quitar_tildes(marca.lower() + " " + modelo.lower()).split(" ")
    while len(palabras) > 0 and quitar_tildes(palabras[0].lower()) in palabras_quitar:
        palabras = palabras[1:]
    return " ".join(palabras)


def unificar_provincia(provincia):
    'Unificar las provincias teniendo en cuenta que los coches de coches.com pueden venderse en más de una provincia'
    if provincia is None:
        return None
    unificadas = []
    for parte in provincia.split(" / "):
        if parte in PROVINCIAS:
            parte = PROVINCIAS[parte]
        unificadas.append(parte)
    return " / ".join(unificadas)


def es_correcto(anuncio):
    if validar_anuncio(anuncio) != []:
        return False
    if anuncio["precio_contado"] < PRECIO_MINIMO or anuncio["precio_contado"] > PRECIO_MAXIMO:
        return False
    if anuncio["km"] is not None and anuncio["km"] > KM_MAXIMO:
        return False
    if anuncio["año"] is not None:
        if anuncio["año"] < AÑO_MINIMO or anuncio["año"] > AÑO_MAXIMO:
            return False
    return True


def limpiar(anuncios):
    catalogo = []
    vistos = []
    descartados = 0
    repetidos = 0

    for anuncio in anuncios:
        anuncio["marca"] = unificar_marca(anuncio["marca"])
        anuncio["modelo"] = unificar_modelo(anuncio["marca"], anuncio["modelo"])
        anuncio["version"] = unificar_version(anuncio["marca"], anuncio["modelo"], anuncio["version"])
        anuncio["provincia"] = unificar_provincia(anuncio["provincia"])

    
        clave = anuncio["fuente"] + "-" + anuncio["id_anuncio"] # IMPORTANTE para saber si está repetido (que sea de la misma web y tenga el mismo identificador)

        if not es_correcto(anuncio):
            descartados = descartados + 1
        elif clave in vistos:
            repetidos = repetidos + 1
        else:
            vistos.append(clave)
            catalogo.append(anuncio)

    print("Descartados por datos incorrectos:", descartados)
    print("Descartados por estar repetidos:", repetidos)
    return catalogo


def contar_marcas(anuncios):
    marcas = []
    for anuncio in anuncios:
        if anuncio["marca"] not in marcas:
            marcas.append(anuncio["marca"])
    return len(marcas)


def crear_catalogo():
    print("Leyendo los datos de cada web:")
    anuncios = cargar_anuncios()
    marcas_antes = contar_marcas(anuncios)

    catalogo = limpiar(anuncios)
    marcas_despues = contar_marcas(catalogo)

    guardar_json(catalogo, "datos/catalogo.json")
    print("Anuncios leídos:", len(anuncios))
    print("Anuncios en el catálogo:", len(catalogo))
    print("Marcas distintas: antes", marcas_antes, "y después", marcas_despues)


if __name__ == "__main__":
    crear_catalogo()

