import json
from socket import *

import buscador
from esquema import validar_anuncio
from utils import guardar_json, recibir_mensaje

PUERTO = 10000
FICHERO_CATALOGO = "datos/catalogo_servidor.json"
WEBS = ["flexicar", "ocasionplus", "autohero", "cochescom"]
FILTROS = ["presupuesto", "marca", "modelo", "año_minimo", "km_maximo", "combustible", "cambio", "provincia"]

try:
    with open(FICHERO_CATALOGO, encoding="utf-8") as f:
        catalogo = json.load(f)
except FileNotFoundError:
    catalogo = []

def estado():
    return "OK;" + json.dumps({"anuncios": len(catalogo)})


def guardar_catalogo(anuncios):
    if not isinstance(anuncios, list):
        return "ERROR;Hay que enviar una lista de anuncios"

    # solo los que siguen la normalización de esquema.py y todas esas 
    validos = []
    for anuncio in anuncios:
        if isinstance(anuncio, dict) and validar_anuncio(anuncio) == []:
            validos.append(anuncio)

    # Si no ha llegado ninguno bueno, dejamos el catálogo que teníamos
    if len(validos) == 0:
        return "ERROR;No ha llegado ningún anuncio válido, se mantiene el catálogo anterior"

    catalogo.clear()
    for anuncio in validos:
        catalogo.append(anuncio)
    guardar_json(catalogo, FICHERO_CATALOGO)
    descartados = len(anuncios) - len(validos)
    return "OK;" + json.dumps({"guardados": len(catalogo), "descartados": descartados})


def buscar(filtros):
    if not isinstance(filtros, dict):
        return "ERROR;Los filtros tienen que enviarse como un diccionario"
    for clave in FILTROS:
        if clave not in filtros:
            return "ERROR;Falta el filtro " + clave

    for clave in ["presupuesto", "año_minimo", "km_maximo"]:
        if filtros[clave] is not None and not isinstance(filtros[clave], int):
            return "ERROR;El filtro " + clave + " tiene que ser un número"

    resultados = buscador.buscar(catalogo, filtros)
    alternativas = []
    if len(resultados) == 0:
        alternativas = buscador.buscar_alternativas(catalogo, filtros)
    return "OK;" + json.dumps({"resultados": resultados, "alternativas": alternativas})


def comparar(datos):
    'Es la misma función prácticamente que hemos usado antes en comparador.py'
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
    partes = peticion.split(";", 1)
    orden = partes[0]

    if orden == "ESTADO":
        return estado()

    if len(partes) < 2:
        return "ERROR;Petición sin datos"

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



socket_servidor = socket(AF_INET, SOCK_STREAM)

socket_servidor.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
socket_servidor.bind(("", PUERTO))
socket_servidor.listen()
print("Catálogo cargado:", len(catalogo), "anuncios")
print("Servidor TCP listo en el puerto", PUERTO)

while True:
    (socket_conexion, direccion) = socket_servidor.accept()
    try:
        peticion = recibir_mensaje(socket_conexion)
        print("Conexión desde", direccion, "->", peticion.split(";")[0])

        respuesta = responder(peticion)
        socket_conexion.sendall((respuesta + "\r\n").encode())
    except OSError:
        print("Se ha perdido la conexión con", direccion)
    socket_conexion.close()
