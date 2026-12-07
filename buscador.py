'''BUSCADOR DE COCHES, según las condiciones que pone el usuario devuelve los coches que las cumplen 
ordenados de menor a mayor precio. Si ninguno las cumple devuelve alguno cercano en precio
'''

import json

from limpieza import quitar_tildes

# como máximo se podrán pasar un 10% del presupuesto para aparecer (si ninguno lo cumple)
MARGEN_ALTERNATIVAS = 0.10
MAXIMO_RESULTADOS = 10

# medidas para unificar los caracteres en las respuestas: 
ANCHO_PREGUNTA = 22   
ANCHO_NOMBRE = 48     
ANCHO_PRECIO = 10
SANGRIA_RESPUESTA = " " * (3 + ANCHO_PREGUNTA + 3)

# valores posibles de combustible y cambios
COMBUSTIBLES = ["gasolina", "diesel", "hibrido", "hibrido_enchufable", "electrico", "glp", "gnc"]
CAMBIOS = ["manual", "automatico"]


def titulo(texto):
    'Escribe un título subrayado con una línea del mismo largo, como en el menú.'
    print("\n   " + texto)
    print("   " + "─" * len(texto))


def poner_puntos(numero):
    'Poner . a los números para que los precios y los km se lean mejor: 19000 -> 19.000'
    cifras = str(numero)
    resultado = ""
    while len(cifras) > 3:
        resultado = "." + cifras[-3:] + resultado
        cifras = cifras[:-3]
    return cifras + resultado


def cargar_catalogo():
    with open("datos/catalogo.json", encoding="utf-8") as f:
        return json.load(f)


def pedir_numero(pregunta):
    'Para la UI cuando se piden números (None si no ponen nada)'
    while True:
        respuesta = input(pregunta).strip().replace(".", "")
        if respuesta == "":
            return None
        if respuesta.isdigit():
            return int(respuesta)
        print(SANGRIA_RESPUESTA + "escribe solo números, o pulsa Enter para no filtrar")


def pedir_texto(pregunta):
    'Para la UI cuando se pide texto (None si no ponen nada)'
    respuesta = input(pregunta).strip()
    if respuesta == "":
        return None
    return quitar_tildes(respuesta.lower())


def pregunta(texto):
    'Normaliza las preguntas para que salgan bien (sobre todo las sangrías espacios y todo eso...)'
    return "   " + texto.ljust(ANCHO_PREGUNTA) + " › "


def pedir_de_lista(texto, opciones):
    'Muestra las opciones posibles y deja la pregunta activa hasta que pones una respuesta posible'
    print(SANGRIA_RESPUESTA + juntar(opciones))
    while True:
        respuesta = pedir_texto(pregunta(texto))
        if respuesta is None or respuesta in opciones:
            return respuesta
        print(SANGRIA_RESPUESTA + "'" + respuesta + "' no es válido: elige una de las de arriba")


def pedir_filtros():
    titulo("TU BÚSQUEDA · Enter para saltar un filtro")
    filtros = {}
    filtros["presupuesto"] = pedir_numero(pregunta("Presupuesto máximo (€)"))
    filtros["marca"] = pedir_texto(pregunta("Marca"))
    filtros["modelo"] = pedir_texto(pregunta("Modelo"))
    filtros["año_minimo"] = pedir_numero(pregunta("Año mínimo"))
    filtros["km_maximo"] = pedir_numero(pregunta("Kilómetros máximos"))
    filtros["combustible"] = pedir_de_lista("Combustible", COMBUSTIBLES)
    filtros["cambio"] = pedir_de_lista("Cambio", CAMBIOS)
    filtros["provincia"] = pedir_texto(pregunta("Provincia"))
    return filtros


def cumple_filtros(anuncio, filtros, presupuesto):
    'Comprueba todos los filtros que ha puesto el usuario para luego ver que anuncios los cumplen'
    if presupuesto is not None and anuncio["precio_contado"] > presupuesto:
        return False
    if filtros["marca"] is not None and filtros["marca"] not in quitar_tildes(anuncio["marca"].lower()):
        return False
    if filtros["modelo"] is not None:
        if filtros["modelo"].replace(" ", "") not in quitar_tildes(anuncio["modelo"].lower()).replace(" ", ""):
            return False
    if filtros["año_minimo"] is not None:
        if anuncio["año"] is None or anuncio["año"] < filtros["año_minimo"]:
            return False
    if filtros["km_maximo"] is not None:
        if anuncio["km"] is None or anuncio["km"] > filtros["km_maximo"]:
            return False
    if filtros["combustible"] is not None and anuncio["combustible"] != filtros["combustible"]:
        return False
    if filtros["cambio"] is not None and anuncio["cambio"] != filtros["cambio"]:
        return False
    if filtros["provincia"] is not None:
        if anuncio["provincia"] is None:
            return False
        provincias = quitar_tildes(anuncio["provincia"].lower()).split(" / ")
        if filtros["provincia"] not in provincias:
            return False
    return True


def ordenar_por_precio(anuncios):
    ordenados = []
    for anuncio in anuncios:
        posicion = len(ordenados)
        for i in range(len(ordenados)):
            if anuncio["precio_contado"] < ordenados[i]["precio_contado"]:
                posicion = i
                break
        ordenados.insert(posicion, anuncio)
    return ordenados


def buscar(catalogo, filtros):
    resultados = []
    for anuncio in catalogo:
        if cumple_filtros(anuncio, filtros, filtros["presupuesto"]):
            resultados.append(anuncio)
    resultados = ordenar_por_precio(resultados)
    return resultados


def buscar_alternativas(catalogo, filtros):
    if filtros["presupuesto"] is None:
        return []
    limite = int(filtros["presupuesto"] * (1 + MARGEN_ALTERNATIVAS))
    alternativas = []
    for anuncio in catalogo:
        if anuncio["precio_contado"] > filtros["presupuesto"]:
            if cumple_filtros(anuncio, filtros, limite):
                alternativas.append(anuncio)
    alternativas = ordenar_por_precio(alternativas)
    return alternativas


def juntar(partes):
    'Une los datos que no están vacíos con " · " (si falta uno, no sale "None").'
    texto = ""
    for parte in partes:
        if parte is None:
            continue
        if texto != "":
            texto += " · "
        texto += str(parte)
    return texto


def mostrar_ficha(numero, anuncio, presupuesto):
    'forma de mostrar cada coche siguiendo el mismo estilo que el resto del menú'
    nombre = anuncio["marca"] + " " + anuncio["modelo"]
    if anuncio["version"] is not None:
        nombre += " · " + anuncio["version"]
    if len(nombre) > ANCHO_NOMBRE:
        nombre = nombre[:ANCHO_NOMBRE - 1] + "…" #acordarme de que he puesto esto para que no se rompan las sangrías
    precio = poner_puntos(anuncio["precio_contado"]) + " €"
    km = None
    if anuncio["km"] is not None:
        km = poner_puntos(anuncio["km"]) + " km"

    print()
    print(str(numero).rjust(4) + " │ " + nombre.ljust(ANCHO_NOMBRE) + precio.rjust(ANCHO_PRECIO))
    print("     │ " + juntar([anuncio["año"], km, anuncio["combustible"], anuncio["cambio"],
                               anuncio["provincia"]]))
    print("     │ " + juntar([anuncio["fuente"], anuncio["url"]]))
    if presupuesto is not None and anuncio["precio_contado"] > presupuesto:
        exceso = anuncio["precio_contado"] - presupuesto
        print("     │ se pasa " + poner_puntos(exceso) + " € del presupuesto")


def quiere_mas(quedan):
    'solo se usa cuando la petición devuelve más de 10 coches (porque solo estamos mostrando de 10 en 10)'
    if quedan == 1:
        texto = "\n   Queda 1 coche. ¿Quieres verlo? (Sí/No) › "
    else:
        texto = ("\n   Quedan " + str(quedan) + " coches. ¿Quieres ver los siguientes " +
                 str(min(MAXIMO_RESULTADOS, quedan)) + "? (Sí/No) › ")

    respuesta = input(texto).strip().lower()
    while respuesta not in ["sí", "si", "s", "no", "n"]:
        print("   Responde Sí o No")
        respuesta = input(texto).strip().lower()
    return respuesta in ["sí", "si", "s"]


def mostrar(anuncios, presupuesto=None):
    for i in range(len(anuncios)):
        mostrar_ficha(i + 1, anuncios[i], presupuesto)

        quedan = len(anuncios) - (i + 1)
        if (i + 1) % MAXIMO_RESULTADOS == 0 and quedan > 0:
            if not quiere_mas(quedan):
                break


def mostrar_resultados(resultados, alternativas, presupuesto):
    'forma de enseñar los resultados de manera unificada'
    if len(resultados) > 0:
        if len(resultados) == 1:
            titulo("RESULTADOS · 1 coche · precio al contado")
        else:
            titulo("RESULTADOS · " + str(len(resultados)) +
                   " coches · precio al contado, de menor a mayor")
        mostrar(resultados)
        return

    print("\n   No hay coches que cumplan todos los filtros.")
    if len(alternativas) > 0:
        if len(alternativas) == 1:
            titulo("ALTERNATIVAS · 1 coche que se pasa un poco del presupuesto pero cumple las condiciones")
        else:
            titulo("ALTERNATIVAS · " + str(len(alternativas)) +
                   " coches que se pasan un poco del presupuesto y cumplen las condiciones")
        mostrar(alternativas, presupuesto)
    else:
        print("   Tampoco hay alternativas cercanas. Prueba a quitar algún filtro.")


def ejecutar_busqueda(catalogo):
    filtros = pedir_filtros()
    resultados = buscar(catalogo, filtros)
    alternativas = []
    if len(resultados) == 0:
        alternativas = buscar_alternativas(catalogo, filtros)
    mostrar_resultados(resultados, alternativas, filtros["presupuesto"])


if __name__ == "__main__":
    catalogo = cargar_catalogo()
    print("\n   Catálogo cargado:", len(catalogo), "coches")
    ejecutar_busqueda(catalogo)