'''Lo usamos solo para comprobar que se han recogido bien los datos
Muestra el primer anuncio de las 4 webs para ver que está el formato común bien puesto así como que se han recogido bien los anuncios'''

import json

FUENTES = ["flexicar", "ocasionplus", "autohero", "cochescom"]
ANCHO = 22

primeros = []
for fuente in FUENTES:
    with open("datos/" + fuente + ".json", encoding="utf-8") as archivo:
        anuncios = json.load(archivo)
    print(fuente.ljust(12), len(anuncios), "anuncios en datos/" + fuente + ".json")
    primeros.append(anuncios[0])

print()
cabecera = "campo".ljust(15)
for fuente in FUENTES:
    cabecera += fuente.ljust(ANCHO)
print(cabecera)
for campo in primeros[0]:
    if campo in ["fuente", "url"]:
        continue
    fila = campo.ljust(15)
    for anuncio in primeros:
        valor = str(anuncio[campo])
        if len(valor) > ANCHO - 2:
            valor = valor[:ANCHO - 4] + ".."
        fila += valor.ljust(ANCHO)
    print(fila)
