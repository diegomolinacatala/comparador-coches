# Buscador de coches
# Pide los filtros al usuario, busca en datos/catalogo.json los coches que los
# cumplen y los muestra ordenados por precio. Si no hay ninguno, enseña
# alternativas que se pasan un poco del presupuesto.

import json

from limpieza import quitar_tildes

# Cuánto se puede pasar del presupuesto una alternativa (10 %)
MARGEN_ALTERNATIVAS = 0.10
MAXIMO_RESULTADOS = 10

# Medidas para que todo quede en columna (en caracteres)
ANCHO_PREGUNTA = 22   # la pregunta más larga: "Presupuesto máximo (€)"
ANCHO_NOMBRE = 48     # nombre del coche en la ficha; a su derecha va el precio
ANCHO_PRECIO = 10
# Espacios hasta la columna donde se escriben las respuestas (justo después de " › ")
SANGRIA_RESPUESTA = " " * (3 + ANCHO_PREGUNTA + 3)

# Valores que se pueden escribir en estos filtros (el vocabulario común del proyecto)
COMBUSTIBLES = ["gasolina", "diesel", "hibrido", "hibrido_enchufable", "electrico", "glp", "gnc"]
CAMBIOS = ["manual", "automatico"]


def titulo(texto):
    'Escribe un título subrayado con una línea del mismo largo, como en el menú.'
    print("\n   " + texto)
    print("   " + "─" * len(texto))


def poner_puntos(numero):
    'Pasa 10900 a "10.900" para que los precios y los km se lean mejor.'
    cifras = str(numero)
    resultado = ""
    # Vamos cogiendo las cifras de tres en tres empezando por la derecha
    while len(cifras) > 3:
        resultado = "." + cifras[-3:] + resultado
        cifras = cifras[:-3]
    return cifras + resultado


def cargar_catalogo():
    with open("datos/catalogo.json", encoding="utf-8") as f:
        return json.load(f)


def pedir_numero(pregunta):
    # Pide un número. Si el usuario no escribe nada, devuelve None (sin filtro)
    while True:
        respuesta = input(pregunta).strip().replace(".", "")
        if respuesta == "":
            return None
        if respuesta.isdigit():
            return int(respuesta)
        print(SANGRIA_RESPUESTA + "escribe solo números, o pulsa Enter para no filtrar")


def pedir_texto(pregunta):
    'Pide un texto y si no escriben nada devuelve None'
    respuesta = input(pregunta).strip()
    if respuesta == "":
        return None
    # Sin tildes, para que "citroen" encuentre "Citroën" y "leon" encuentre "León"
    return quitar_tildes(respuesta.lower())


def pregunta(texto):
    'Prepara una pregunta del formulario con la flecha › siempre en la misma columna.'
    return "   " + texto.ljust(ANCHO_PREGUNTA) + " › "


def pedir_de_lista(texto, opciones):
    '''Enseña las opciones válidas encima de la pregunta y repite la pregunta
    hasta que escriba una de ellas (o nada, para no filtrar).'''
    print(SANGRIA_RESPUESTA + juntar(opciones))
    while True:
        respuesta = pedir_texto(pregunta(texto))
        if respuesta is None or respuesta in opciones:
            return respuesta
        print(SANGRIA_RESPUESTA + "«" + respuesta + "» no es válido: elige una de las de arriba")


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
    if presupuesto is not None and anuncio["precio_contado"] > presupuesto:
        return False
    # Comparamos sin tildes en los dos lados (lo que escribe el usuario y el anuncio)
    if filtros["marca"] is not None and filtros["marca"] not in quitar_tildes(anuncio["marca"].lower()):
        return False
    if filtros["modelo"] is not None and filtros["modelo"] not in quitar_tildes(anuncio["modelo"].lower()):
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
        # Un coche puede venderse en varias provincias ("Madrid / Barcelona / Sevilla"):
        # vale si la provincia buscada es una de ellas
        provincias = quitar_tildes(anuncio["provincia"].lower()).split(" / ")
        if filtros["provincia"] not in provincias:
            return False
    return True


def ordenar_por_precio(anuncios):
    # Vamos metiendo cada coche en su sitio, de más barato a más caro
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
    # Coches que cumplen todo menos el presupuesto, pasándose como mucho un 10 %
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
    '''Ficha de un coche, con el mismo estilo que el menú:
          1 │ Seat Ibiza · 1.6 TDI Style                       10.900 €
            │ 2018 · 84.000 km · diesel · manual · Valencia
            │ ocasionplus · https://...'''
    # Marca y modelo van juntos ("Peugeot 2008") y la versión separada con " · "
    nombre = anuncio["marca"] + " " + anuncio["modelo"]
    if anuncio["version"] is not None:
        nombre += " · " + anuncio["version"]
    # Si el nombre es muy largo lo cortamos para que el precio quede en su columna
    if len(nombre) > ANCHO_NOMBRE:
        nombre = nombre[:ANCHO_NOMBRE - 1] + "…"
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
    'Pregunta si se quieren ver los siguientes coches; devuelve True si dice que sí.'
    if quedan == 1:
        texto = "\n   Queda 1 coche. ¿Quieres verlo? (Sí/No) › "
    else:
        texto = ("\n   Quedan " + str(quedan) + " coches. ¿Quieres ver los siguientes " +
                 str(min(MAXIMO_RESULTADOS, quedan)) + "? (Sí/No) › ")

    # Repetimos la pregunta hasta que responda sí o no
    respuesta = input(texto).strip().lower()
    while respuesta not in ["sí", "si", "s", "no", "n"]:
        print("   Responde Sí o No")
        respuesta = input(texto).strip().lower()
    return respuesta in ["sí", "si", "s"]


def mostrar(anuncios, presupuesto=None):
    # Muestra los coches de 10 en 10 y pregunta si se quieren ver los siguientes
    for i in range(len(anuncios)):
        mostrar_ficha(i + 1, anuncios[i], presupuesto)

        # Cada 10 coches, si quedan más, preguntamos si seguir
        quedan = len(anuncios) - (i + 1)
        if (i + 1) % MAXIMO_RESULTADOS == 0 and quedan > 0:
            if not quiere_mas(quedan):
                break


def mostrar_resultados(resultados, alternativas, presupuesto):
    '''Enseña los resultados de una búsqueda o, si no hay, las alternativas.
    La usan comparador.py (en local) y cliente.py (con lo que manda el servidor),
    así las dos se ven igual.'''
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
            titulo("ALTERNATIVAS · 1 coche que se pasa un poco del presupuesto")
        else:
            titulo("ALTERNATIVAS · " + str(len(alternativas)) +
                   " coches que se pasan un poco del presupuesto")
        mostrar(alternativas, presupuesto)
    else:
        print("   Tampoco hay alternativas cercanas. Prueba a quitar algún filtro.")


def ejecutar_busqueda(catalogo):
    filtros = pedir_filtros()
    resultados = buscar(catalogo, filtros)
    # Las alternativas solo se buscan si no ha salido ningún coche
    alternativas = []
    if len(resultados) == 0:
        alternativas = buscar_alternativas(catalogo, filtros)
    mostrar_resultados(resultados, alternativas, filtros["presupuesto"])


if __name__ == "__main__":
    catalogo = cargar_catalogo()
    print("\n   Catálogo cargado:", len(catalogo), "coches")
    ejecutar_busqueda(catalogo)