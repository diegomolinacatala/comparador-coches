'Extractor de datos de la web flexicar.es'

import json

from bs4 import BeautifulSoup

from esquema import crear_anuncio
from utils import descargar, guardar_json, normalizar_cambio, normalizar_combustible

FUENTE = "flexicar"
URL_SITEMAP = "https://www.flexicar.es/sitemap-marca-modelo-provincia.xml"


def urls_valencia():
    'Devuelve la lista de URLs del sitemap que son de Valencia'
    
    urls = []
    xml = descargar(URL_SITEMAP)
    # XML porque es un sitemap, no HTML
    soup = BeautifulSoup(xml, "xml") 
    # cada <loc> es una URL
    for loc in soup.find_all("loc"):
        url = loc.text
        if "coches-valencia" in url:
            urls.append(url)
    return urls


def coches_de_pagina(html):
    '''Recibe el HTML de una página y devuelve la lista de coches que trae, sin el formato común todavía
       La página pesa unos 560k de carácteres en HTML, luego aprovechamos que Flexicar está hecha con
       Next.js, que guarda todos los datos de la página en un JSON dentro de la etiqueta <script id = "__NEXT_DATA__">
       
       
       El HTML solo trae los primeros 12 coches de cada página (initialVehicles). El resto los 
       carga la web al hacer scroll con la API, pero su robots.txt lo prohíbe, asi que no la usamos '''
    
    # es html.parser porque es una página web normal, ya no es xml
    soup = BeautifulSoup(html, "html.parser")
    # find busca la primera etiqueta <script> con id = __NEXT_DATA__, solo hay una
    script = soup.find("script", id="__NEXT_DATA__")
    if script is None:
        return []
    # script.string es el texto de dentro, el json.loads lo convierte en diccionario
    datos = json.loads(script.string)
    # se entra por las claves hasta llegar a la lista de coches
    return datos["props"]["pageProps"]["initialVehicles"]


def convertir(coche):
    'Convierte un coche de flexicar al formato común que hemos elegido en todas.'
    
    anuncio = crear_anuncio(
        fuente=FUENTE,              # viene dada en el inicio del archivo
        id_anuncio=coche["id"],     # el id, crear_anuncio () lo pasa a string porque cada web usa un tipo distinto
        # montamos el enlace, slug es el nombre que Flexicar le da al dato en el JSON
        url="https://www.flexicar.es/coches-ocasion/" + coche["slug"] + "/",    
        marca=coche["brand"],
        modelo=coche["model"],
        version=coche["version"],
        año=coche["year"],
        km=coche["km"],
        # combustible y cambio pasan por las funciones de utils.py para normalizarlos y que todas aparezcan igual
        combustible=normalizar_combustible(coche["fuel"]),  
        cambio=normalizar_cambio(coche["transmission"]),
        # usamos cashPrice -> precio al contado porque Flexicar hace descuento al precio si financias el coche
        precio_contado=coche["cashPrice"],
        # la provincia es fija porque urls_valencia() solo coge páginas de Valencia
        provincia="Valencia",
        # porque flexicar es una cadena de concesionarios y no hay particulares
        tipo_vendedor="profesional")

    return anuncio

def extraer(max_paginas=1):
    '''Descarga las primeras (max_paginas) páginas y devuelve una lista en la que cada diccionario es un anuncio de un coche'''
    
    anuncios = []
    # conjunto para apuntar los id de los coches y no guardar el mismo coche dos veces
    ids_vistos = set()
    # devuelve las URLs de Valencia y max_páginas se queda solo con las primeras
    for url in urls_valencia()[:max_paginas]:
        # descarga el html de esa página, espera 3 segundos entre peticiones
        html = descargar(url)
        # saca del __NEXT__DATA__ la lista de coches de esa página, como mucho 12
        coches = coches_de_pagina(html)
        # imprime cuantos coches ha encontrado, para ir viendo el progreso
        print(" ", url, ":", len(coches), "coches")
        # recorre los coches de la página
        for coche in coches:
            # si el coche es nuevo lo añade al conjunto y lo convierte al formato común y añade a la lista
            if coche["id"] not in ids_vistos:
                ids_vistos.add(coche["id"])
                anuncios.append(convertir(coche))
    return anuncios


if __name__ == "__main__":
    anuncios = extraer(max_paginas=5)
    guardar_json(anuncios, "datos/flexicar.json")
    print("Guardados", len(anuncios), "anuncios en datos/flexicar.json")
