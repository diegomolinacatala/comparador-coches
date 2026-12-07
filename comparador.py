'''Es el programa principal del proyecto (se ejecuta con python3 comparador.py).
Solo se usa cuando lo ejecutamos en local, cuando sea entre ordenadores usaremos servidor y cliente.'''

import buscador
import limpieza
import recoger


def pedir_opcion():
    print("\n         COMPARADOR  DE  COCHES")
    print("  ───────────────────────────────────────")
    print("   1 │ Actualizar los datos de las webs")
    print("   2 │ Limpiar los datos y crear el catálogo")
    print("   3 │ Buscar coches")
    print("   4 │ Comparar precios de un modelo entre webs")
    print("   0 │ Salir")
    return input("\n   Elige una opción › ").strip()


def comparar_precios(catalogo):
    'Compara el precio de los coches dada una marca y un modelo.'
    print("\n   MODELO A COMPARAR")
    print("   ─────────────────")
    marca = buscador.pedir_texto("   Marca: ")
    modelo = buscador.pedir_texto("   Modelo: ")

    print("\n   web           coches   más barato   precio medio")
    print("   ───────────   ──────   ──────────   ────────────")
    hay_coches = False
    for web in limpieza.WEBS:
        precios = []
        for anuncio in catalogo:
            if anuncio["fuente"] != web:
                continue
            # Sin tildes, igual que en el buscador ("citroen" encuentra "Citroën"),
            # y el modelo también sin espacios ("c3" encuentra "C 3")
            if marca is not None and marca not in limpieza.quitar_tildes(anuncio["marca"].lower()):
                continue
            if modelo is not None and modelo.replace(" ", "") not in limpieza.quitar_tildes(anuncio["modelo"].lower()).replace(" ", ""):
                continue
            precios.append(anuncio["precio_contado"])

        if len(precios) > 0:
            hay_coches = True
            media = sum(precios) // len(precios)
            print("   " + web.ljust(14) + str(len(precios)).rjust(6) +
                  (str(min(precios)) + " €").rjust(13) + (str(media) + " €").rjust(15))
        else:
            print("   " + web.ljust(14) + "0".rjust(6) + "-".rjust(13) + "-".rjust(15))

    if not hay_coches:
        print("\n   No hay coches de ese modelo en el catálogo.")


def main():
    while True:
        opcion = pedir_opcion()

        if opcion == "1":
            print("\n   Descargando los anuncios...")
            recoger.recoger()
        elif opcion == "2":
            limpieza.crear_catalogo()
        elif opcion == "3": 
            try:
                catalogo = buscador.cargar_catalogo()
            except FileNotFoundError:
                print("\n   Primero crea el catálogo con la opción 2")
                continue
            print("\n   Catálogo cargado:", len(catalogo), "coches")
            buscador.ejecutar_busqueda(catalogo)
        elif opcion == "4":
            try:
                catalogo = buscador.cargar_catalogo()
            except FileNotFoundError:
                print("\n   Primero crea el catálogo con la opción 2")
                continue
            comparar_precios(catalogo)
        elif opcion == "0":
            print("\n   ¡Hasta luego!")
            break
        else:
            print("   Opción no válida, escribe un número del 0 al 4")


if __name__ == "__main__":
    main()