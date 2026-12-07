import json
from socket import *

import buscador
import limpieza
import recoger
from utils import recibir_mensaje

PUERTO = 10000


def enviar_peticion(servidor, orden, datos=None):
    peticion = orden
    if datos is not None:
        peticion = orden + ";" + json.dumps(datos)

    socket_cliente = socket(AF_INET, SOCK_STREAM)
    socket_cliente.settimeout(10)    
    socket_cliente.connect((servidor, PUERTO))
    socket_cliente.sendall((peticion + "\r\n").encode())
    respuesta = recibir_mensaje(socket_cliente)
    socket_cliente.close()

    partes = respuesta.split(";", 1)
    if partes[0] == "OK":
        return json.loads(partes[1])
    if partes[0] == "ERROR":
        print("\n   El servidor ha rechazado la petición:", partes[1])
    else:
        print("\n   El servidor ha enviado una respuesta que no se entiende")
    return None


def enviar_catalogo(servidor):
    try:
        catalogo = buscador.cargar_catalogo()
    except FileNotFoundError:
        print("\n   Todavía no hay catálogo: créalo con la opción 2 de comparador.py")
        print("   o usa la opción 4 de este menú (descarga, limpia y envía todo en uno)")
        return
    datos = enviar_peticion(servidor, "CATALOGO", catalogo)
    if datos is None:
        return
    print("\n   El servidor ha guardado", datos["guardados"], "anuncios (" + str(datos["descartados"]) + " descartados)")


def buscar_coches(servidor):
    datos = enviar_peticion(servidor, "ESTADO")
    if datos is None:
        return
    print("\n   Catálogo cargado:", datos["anuncios"], "coches")

    filtros = buscador.pedir_filtros()
    datos = enviar_peticion(servidor, "BUSCAR", filtros)
    if datos is None:
        return

    buscador.mostrar_resultados(datos["resultados"], datos["alternativas"], filtros["presupuesto"]) #pongo esta función para normalizar con comparador.py


def comparar_precios(servidor):
    print("\n   MODELO A COMPARAR")
    print("   ─────────────────")
    marca = buscador.pedir_texto("   Marca: ")
    modelo = buscador.pedir_texto("   Modelo: ")
    comparacion = enviar_peticion(servidor, "COMPARAR", {"marca": marca, "modelo": modelo})
    if comparacion is None:
        return

    print("\n   web           coches   más barato   precio medio")
    print("   ───────────   ──────   ──────────   ────────────")
    hay_coches = False
    for fila in comparacion:
        if fila["coches"] > 0:
            hay_coches = True
            print("   " + fila["web"].ljust(14) + str(fila["coches"]).rjust(6) +
                  (str(fila["mas_barato"]) + " €").rjust(13) + (str(fila["precio_medio"]) + " €").rjust(15))
        else:
            print("   " + fila["web"].ljust(14) + "0".rjust(6) + "-".rjust(13) + "-".rjust(15))

    if not hay_coches:
        print("\n   No hay coches de ese modelo en el catálogo.")


def actualizar_y_enviar(servidor):
    datos = enviar_peticion(servidor, "ESTADO")
    if datos is None:
        return
    print("\n   El servidor está encendido y ahora tiene", datos["anuncios"], "coches")

    print("\n   1) Descargando los anuncios (tarda unos 3 minutos)...")
    try:
        recoger.recoger()
    except OSError:
        print("\n   No se han podido descargar los datos de alguna web. ¿Hay conexión a Internet?")
        return

    print("\n   2) Limpiando los datos y creando el catálogo...")
    limpieza.crear_catalogo()

    print("\n   3) Enviando el catálogo al servidor...")
    enviar_catalogo(servidor)


def main():
    servidor = input("\n   IP del servidor (Enter si está en este ordenador) › ").strip()
    if servidor == "":
        servidor = "127.0.0.1"

    while True:
        print("\n         COMPARADOR  DE  COCHES")
        print("  ───────────────────────────────────────")
        print("   1 │ Enviar el catálogo al servidor")
        print("   2 │ Buscar coches")
        print("   3 │ Comparar precios de un modelo entre webs")
        print("   4 │ Actualizar los datos de las webs y enviarlos al servidor")
        print("   0 │ Salir")
        opcion = input("\n   Elige una opción › ").strip()

        # Si el servidor está apagado, la IP está mal o tarda demasiado, el socket
        # da un error (OSError): lo capturamos para avisar sin que se cierre el programa
        try:
            if opcion == "1":
                enviar_catalogo(servidor)
            elif opcion == "2":
                buscar_coches(servidor)
            elif opcion == "3":
                comparar_precios(servidor)
            elif opcion == "4":
                actualizar_y_enviar(servidor)
        except OSError:
            print("\n   No se puede conectar con el servidor. ¿Está encendido y la IP es correcta?")

        if opcion == "0":
            print("\n   ¡Hasta luego!")
            break
        elif opcion not in ["1", "2", "3", "4"]:
            print("   Opción no válida, escribe un número del 0 al 4")


if __name__ == "__main__":
    main()
