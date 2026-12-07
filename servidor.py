import json
from socket import *

import buscador
from esquema import validar_anuncio
from utils import guardar_json, recibir_mensaje

PUERTO = 10000
FICHERO_CATALOGO = "datos/catalogo_servidor.json"
WEBS = ["flexicar", "ocasionplus", "autohero", "cochescom"]
FILTROS = ["presupuesto", "marca", "modelo", "año_minimo", "km_maximo", "combustible", "cambio", "provincia"]

# Al arrancar, recuperamos el último catálogo que recibió el servidor
try:
    with open(FICHERO_CATALOGO, encoding="utf-8") as f:
        catalogo = json.load(f)
except FileNotFoundError:
    catalogo = []


def estado():
    return "OK;" + json.dumps({"anuncios": len(catalogo)})


def guardar_catalogo(anuncios):
    # El cliente nos envía todos los anuncios y sustituimos los que teníamos
    if not isinstance(anuncios, list):
        return "ERROR;Hay que enviar una lista de anuncios"

    # Nos quedamos solo con los anuncios que están bien (formato común de esquema.py)
    validos = []
    for anuncio in anuncios:
        if isinstance(anuncio, dict) and validar_anuncio(anuncio) == []:
            validos.append(anuncio)

    # Si no ha llegado ninguno bueno, no tocamos el catálogo que ya teníamos
    if len(validos) == 0:
        return "ERROR;No ha llegado ningún anuncio válido, se mantiene el catálogo anterior"

    catalogo.clear()
    for anuncio in validos:
        catalogo.append(anuncio)
    guardar_json(catalogo, FICHERO_CATALOGO)
    descartados = len(anuncios) - len(validos)
    return "OK;" + json.dumps({"guardados": len(catalogo), "descartados": descartados})


def buscar(filtros):
    # El cliente nos envía los filtros y le devolvemos los coches que los cumplen
    # Comprobamos que nos han llegado todos los filtros (aunque estén vacíos, con None)
    if not isinstance(filtros, dict):
        return "ERROR;Los filtros tienen que enviarse como un diccionario"
    for clave in FILTROS:
        if clave not in filtros:
            return "ERROR;Falta el filtro " + clave

    # Los filtros numéricos tienen que ser números enteros (o None si están vacíos)
    for clave in ["presupuesto", "año_minimo", "km_maximo"]:
        if filtros[clave] is not None and not isinstance(filtros[clave], int):
            return "ERROR;El filtro " + clave + " tiene que ser un número"

    resultados = buscador.buscar(catalogo, filtros)
    alternativas = []
    if len(resultados) == 0:
        alternativas = buscador.buscar_alternativas(catalogo, filtros)
    return "OK;" + json.dumps({"resultados": resultados, "alternativas": alternativas})


def comparar(datos):
    # Para una marca y un modelo, contamos los coches de cada web,
    # el más barato y el precio medio
    if not isinstance(datos, dict) or "marca" not in datos or "modelo" not in datos:
        return "ERROR;Hay que enviar la marca y el modelo"

    marca = datos["marca"]
    modelo = datos["modelo"]

    comparacion = []
    for web in WEBS:
        precios = []
        for anuncio in catalogo:
            if anuncio["fuente"] != web:
                continue
            # Sin tildes, igual que en el buscador ("citroen" encuentra "Citroën"),
            # y el modelo también sin espacios ("c3" encuentra "C 3")
            if marca is not None and marca not in buscador.quitar_tildes(anuncio["marca"].lower()):
                continue
            if modelo is not None and modelo.replace(" ", "") not in buscador.quitar_tildes(anuncio["modelo"].lower()).replace(" ", ""):
                continue
            precios.append(anuncio["precio_contado"])

        if len(precios) > 0:
            comparacion.append({"web": web, "coches": len(precios), "mas_barato": min(precios),
                                "precio_medio": sum(precios) // len(precios)})
        else:
            comparacion.append({"web": web, "coches": 0})
    return "OK;" + json.dumps(comparacion)


def responder(peticion):
    # Separamos la orden de los datos, como en la Práctica 8 (ENVIAR;destino;mensaje)
    partes = peticion.split(";", 1)
    orden = partes[0]

    if orden == "ESTADO":
        return estado()

    if len(partes) < 2:
        return "ERROR;Petición sin datos"

    # Los datos vienen en JSON: si están mal escritos, avisamos al cliente
    try:
        datos = json.loads(partes[1])
    except ValueError:
        return "ERROR;Los datos no están en formato JSON"

    if orden == "CATALOGO":
        return guardar_catalogo(datos)
    elif orden == "BUSCAR":
        return buscar(datos)
    elif orden == "COMPARAR":
        return comparar(datos)
    else:
        return "ERROR;Petición desconocida: " + orden


# Socket TCP (SOCK_STREAM) que escucha en el puerto 10000 de todas las
# interfaces de red (''), para que se puedan conectar otros ordenadores
socket_servidor = socket(AF_INET, SOCK_STREAM)
# Al cerrar conexiones TCP, el sistema deja el puerto reservado un rato (TIME_WAIT).
# Con SO_REUSEADDR podemos volver a encender el servidor enseguida sin que dé
# el error "Address already in use"
socket_servidor.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
socket_servidor.bind(("", PUERTO))
socket_servidor.listen()
print("Catálogo cargado:", len(catalogo), "anuncios")
print("Servidor TCP listo en el puerto", PUERTO)

while True:
    (socket_conexion, direccion) = socket_servidor.accept()
    # Si el cliente se desconecta a mitad (por ejemplo, se corta la wifi), el
    # socket da un error: avisamos y seguimos esperando a los demás clientes
    try:
        peticion = recibir_mensaje(socket_conexion)
        print("Conexión desde", direccion, "->", peticion.split(";")[0])

        respuesta = responder(peticion)
        # sendall (y no send) porque la respuesta puede ser grande (muchos coches)
        socket_conexion.sendall((respuesta + "\r\n").encode())
    except OSError:
        print("Se ha perdido la conexión con", direccion)
    socket_conexion.close()
