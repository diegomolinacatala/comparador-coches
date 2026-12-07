'FUNCIONES QUE SE USAN EN LOS CUATRO EXTRACTORES'

import json
import time

import requests


CABECERAS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",}
ESPERA = 3
REINTENTOS = 3
# Reintentos es para cochescom que a veces tarda mucho y se queda colgando y otras responde en un segundo. 


def descargar(url):
    for intento in range(1, REINTENTOS + 1):
        time.sleep(ESPERA)
        try:
            respuesta = requests.get(url, headers=CABECERAS, timeout=30)
            respuesta.raise_for_status()
            return respuesta.text
        except (requests.ConnectionError, requests.Timeout):
            if intento == REINTENTOS:
                raise
            print("    Sin respuesta, reintento", intento, "de", REINTENTOS - 1)


def guardar_json(datos, ruta):
    'Guarda los datos en un json que tenemos en la carpeta datos'
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=2)


def recibir_mensaje(socket_conexion):
    'coge el mensaje en bloques de 4096 Bytes y los va uniendo hasta que llega al final y lo devuelve en str'
    recibido = b""
    while not recibido.endswith(b"\r\n"):
        trozo = socket_conexion.recv(4096)
        if len(trozo) == 0:
            break
        recibido = recibido + trozo
    return recibido.decode().rstrip("\r\n")


def sin_tildes(texto):
    texto = texto.lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ü", "u")
    return texto.strip()


def normalizar_combustible(texto):
    if texto is None:
        return None
    
    texto = sin_tildes(texto)

    if "enchufable" in texto and "no enchufable" not in texto:
        return "hibrido_enchufable"
    
    if "hibrid" in texto:
        return "hibrido"
    
    if "electric" in texto:
        return "electrico"
    
    if "diesel" in texto:
        return "diesel"
    
    if "gasolina" in texto:
        return "gasolina"
    
    if "glp" in texto or "licuado" in texto:
        return "glp"
    
    if "gnc" in texto or "natural" in texto:
        return "gnc"
    
    return texto


def normalizar_cambio(texto):
    if texto is None:
        return None
    
    texto = sin_tildes(texto)
    if "manual" in texto:
        return "manual"
    
    if "auto" in texto or "embrague" in texto:
        return "automatico"
    
    return texto
