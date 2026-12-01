import json
from socket import *

import buscador
import limpieza
import recoger
from utils import recibir_mensaje

PUERTO = 10000


def enviar_peticion(servidor, orden, datos=None):
    # Monta la petición (ORDEN;datos en JSON), la envía y devuelve los datos de
    # la respuesta. Si el servidor contesta con un ERROR, lo muestra y devuelve None
    peticion = orden
    if datos is not None:
        peticion = orden + ";" + json.dumps(datos)

    socket_cliente = socket(AF_INET, SOCK_STREAM)
    socket_cliente.settimeout(10)    # si en 10 s no hay respuesta, damos error
    socket_cliente.connect((servidor, PUERTO))
    # sendall (y no send) para que se envíe todo aunque el mensaje sea muy grande
    socket_cliente.sendall((peticion + "\r\n").encode())
    respuesta = recibir_mensaje(socket_cliente)
    socket_cliente.close()

    partes = respuesta.split(";", 1)
    if partes[0] == "OK":
        return json.loads(partes[1])
    if partes[0] == "ERROR":
        print("\nEl servidor ha rechazado la petición:", partes[1])
    else:
        print("\nEl servidor ha enviado una respuesta que no se entiende")
    return None


def enviar_catalogo(servidor):
    # Si todavía no se ha creado el catálogo, avisamos en vez de cerrar el programa
    try:
        catalogo = buscador.cargar_catalogo()
    except FileNotFoundError:
        print("\nPrimero crea el catálogo con la opción 2 de comparador.py")
        return
    datos = enviar_peticion(servidor, "CATALOGO", catalogo)
    if datos is None:
        return
    print("El servidor ha guardado", datos["guardados"], "anuncios (" + str(datos["descartados"]) + " descartados)")


def buscar_coches(servidor):
    # Primero preguntamos al servidor cuántos coches tiene
    datos = enviar_peticion(servidor, "ESTADO")
    if datos is None:
        return
    print("Catálogo cargado:", datos["anuncios"], "coches")

    filtros = buscador.pedir_filtros()
    datos = enviar_peticion(servidor, "BUSCAR", filtros)
    if datos is None:
        return

    if len(datos["resultados"]) > 0:
        if len(datos["resultados"]) == 1:
            print("\nSe ha encontrado 1 coche:")
        else:
            print("\nSe han encontrado", len(datos["resultados"]), "coches (ordenados por precio):")
        buscador.mostrar(datos["resultados"])
    elif len(datos["alternativas"]) > 0:
        print("\nNo hay coches que cumplan todos los filtros.")
        if len(datos["alternativas"]) == 1:
            print("Pero hay 1 que se pasa un poco del presupuesto:")
        else:
            print("Pero hay", len(datos["alternativas"]), "que se pasan un poco del presupuesto:")
        buscador.mostrar(datos["alternativas"], filtros["presupuesto"])
    else:
        print("\nNo hay coches que cumplan todos los filtros.")
        print("Tampoco hay alternativas cercanas. Prueba a quitar algún filtro.")


def comparar_precios(servidor):
    marca = buscador.pedir_texto("Marca: ")
    modelo = buscador.pedir_texto("Modelo: ")
    comparacion = enviar_peticion(servidor, "COMPARAR", {"marca": marca, "modelo": modelo})
    if comparacion is None:
        return

    print("\nweb          coches   más barato   precio medio")
    hay_coches = False
    for fila in comparacion:
        if fila["coches"] > 0:
            hay_coches = True
            print(fila["web"].ljust(12), str(fila["coches"]).rjust(6), str(fila["mas_barato"]).rjust(10), "€",
                  str(fila["precio_medio"]).rjust(10), "€")
        else:
            print(fila["web"].ljust(12), "     0           -              -")

    if not hay_coches:
        print("\nNo hay coches de ese modelo en el catálogo.")


def actualizar_y_enviar(servidor):
    # Descarga los datos de las cuatro webs, crea el catálogo y lo envía al
    # servidor, todo seguido. Primero comprobamos que el servidor responde, para
    # no esperar los 3 minutos de la descarga y luego no poder enviarlo
    datos = enviar_peticion(servidor, "ESTADO")
    if datos is None:
        return
    print("El servidor está encendido y ahora tiene", datos["anuncios"], "coches")

    print("\n1) Descargando los anuncios (tarda unos 3 minutos)...")
    # Si falla la descarga de alguna web, avisamos aquí (si no, el mensaje
    # diría que el problema es el servidor)
    try:
        recoger.recoger()
    except OSError:
        print("\nNo se han podido descargar los datos de alguna web. ¿Hay conexión a Internet?")
        return

    print("\n2) Limpiando los datos y creando el catálogo...")
    limpieza.crear_catalogo()

    print("\n3) Enviando el catálogo al servidor...")
    enviar_catalogo(servidor)


def main():
    # Para usarlo desde otro ordenador, se escribe la IP del ordenador del servidor
    servidor = input("IP del servidor (pulsa Enter si está en este ordenador): ").strip()
    if servidor == "":
        servidor = "127.0.0.1"

    while True:
        print("\n========== COMPARADOR DE COCHES ==========")
        print("1. Enviar el catálogo al servidor")
        print("2. Buscar coches")
        print("3. Comparar precios de un modelo entre webs")
        print("4. Actualizar los datos de las webs y enviarlos al servidor")
        print("0. Salir")
        opcion = input("Elige una opción: ").strip()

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
            print("\nNo se puede conectar con el servidor. ¿Está encendido y la IP es correcta?")

        if opcion == "0":
            print("¡Hasta luego!")
            break
        elif opcion not in ["1", "2", "3", "4"]:
            print("Opción no válida, escribe un número del 0 al 4")


if __name__ == "__main__":
    main()
