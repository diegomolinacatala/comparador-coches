# Proyecto de ATD: comparador de coches de segunda mano

Somos un grupo de cuatro estudiantes de 2º del Grado en Ciencia de Datos (UPV). Esta carpeta es el código del proyecto de **Adquisición y Transmisión de Datos (ATD)**, que vale el 60 % de la nota. Trabaja solo dentro de esta carpeta y responde siempre en **español**.

Si alguien quiere instrucciones solo para él, que las ponga en `CLAUDE.local.md` (no se sube a GitHub).

## El proyecto

Cada integrante se encarga de una web:

| Integrante | Web | Extractor |
|---|---|---|
| Álvaro Montoya | Flexicar | `flexicar.py` |
| Manuel Martí | OcasionPlus | `ocasionplus.py` |
| Diego Molina | AutoHero | `autohero_api.py` |
| Miguel Oltra | coches.com | `cochescom.py` |

Objetivo: un **comparador** que junta los anuncios de las cuatro webs en un catálogo común. El usuario pone filtros (presupuesto máximo, marca, modelo, año mínimo, km máximos, combustible, cambio, provincia) y ve los coches que los cumplen, ordenados por precio y con el enlace al anuncio. Si no hay ninguno, se le ofrecen alternativas que se pasan como mucho un 10 % del presupuesto. También se puede comparar el precio de un modelo entre las cuatro webs. No se estima el precio ni el estado del coche.

El comparador cubre **toda España**: Flexicar y OcasionPlus tienen coches de Valencia, pero AutoHero y coches.com venden a toda España. Cada anuncio guarda la provincia donde está el coche.

## Entregas

1. Propuesta inicial — entregada.
2. Propuesta en firme y viabilidad de las fuentes — entregada (`Entregable_2.docx`). CochesOk se descartó (Cloudflare, 403 en todo) y se cambió por coches.com.
3. Proyecto hasta el web scraping (22/11/2026) — hecha (`Entregable_3.docx`): extractores, limpieza, buscador y menú.
4. **Proyecto con modelo cliente/servidor (6/12/2026)** — en curso. `servidor.py` y `cliente.py` ya funcionan con **sockets TCP** (la primera versión con Flask se cambió porque la rúbrica exige sockets). Hechas las mejoras 1 (aviso si no conecta), 2 (`ERROR` si los datos están mal), 3 (el servidor solo guarda anuncios que pasan `validar_anuncio()` y, si no llega ninguno válido, mantiene el catálogo anterior) y 4 (opción 4 del cliente: descarga, limpia y envía todo seguido).

Rúbrica de la entrega 4 (−10 cada una si falla): **PDF** (el Entregable 3 se entregó en .docx por error), nombres y apellidos, índices de secciones y de tablas/figuras, sección de IA (qué hizo y con qué modelo), **uso de sockets** y código en un repositorio público. Puntúan: descripción del proyecto con el flujo de datos y **cómo se ha implementado la comunicación por sockets** (5), que todo funcione como un único proyecto con los módulos conectados (4) y las transparencias subidas a PoliformaT (1).

Pendiente para la entrega 4:
- **Explicar en la memoria los coches de coches.com repetidos en varias sedes (ya resuelto en el código, aprobado por el grupo el 5/12/2026).** Algunos vendedores (Subastacar, Dursan…) anuncian el mismo coche en varias sedes, cada vez con un `visibleId` distinto. El 1/12/2026 al menos 23 de los 185 anuncios eran copias. Ahora:
  1. `cochescom.py`: `extraer()` reconoce las copias por la matrícula (`registration.plate`) y guarda un solo anuncio con todas sus provincias, con `juntar_provincias()`: `"provincia": "Madrid / Valencia / Alicante"`. La matrícula solo se usa para comparar, **no se guarda**. Si un anuncio no trae matrícula, no se puede emparejar y se queda como estaba.
  2. `limpieza.py`: `unificar_provincia()` unifica cada provincia por separado (separando por `" / "`).
  3. `buscador.py`: el filtro de provincia acepta el coche si la provincia buscada **está entre** las suyas.
  Se descartó quedarse solo con la primera copia, porque al filtrar por provincia no saldría un coche que sí se vende allí. Con los coches de una sola provincia, los resultados son exactamente los mismos que antes (comprobado con 1.500 búsquedas).
- Probar cliente y servidor en dos ordenadores de la misma red (la wifi de la universidad puede bloquearlo: usar los datos del móvil).
- Memoria final en **PDF** (con un apartado sobre los sockets) y transparencias subidas a PoliformaT, con capturas del cliente y el servidor funcionando a la vez.
- **Corregir en la memoria lo de los datos que faltan.** La Tabla 1 dice que solo se quitan los anuncios sin precio o sin modelo, pero `validar_anuncio()` también quita los que no tienen año o kilómetros (decidido el 1/12/2026: se dejan fuera). Poner: «Los anuncios sin precio, modelo, año o kilómetros no se incluyen en el catálogo, porque no se pueden comparar».
- **Buscar sin tener en cuenta las tildes (aprobado por el grupo y hecho el 7/12/2026, falta subirlo a `dev`).** Antes el buscador solo pasaba a minúsculas, así que escribir `citroen` daba 0 coches (hay 40 `Citroën`), `leon` daba 0 (hay 9 `León`) y `malaga` daba 0 (hay 14 en `Málaga`). Ahora, con `quitar_tildes()` de `limpieza.py`:
  1. `buscador.py`: `pedir_texto()` devuelve el texto sin tildes y `cumple_filtros()` quita las tildes a la marca, el modelo y la provincia del anuncio antes de comparar.
  2. `servidor.py` (`comparar()`) y `comparador.py` (`comparar_precios()`): lo mismo en las líneas de marca y modelo.
  Comprobado: con 1.500 búsquedas escritas como antes y comparando cada una de las 40 marcas (en el servidor y en `comparador.py`), los resultados son exactamente los mismos; solo cambia que ahora también se encuentran las escritas sin tilde. Probado también con cliente y servidor por sockets. La ñ no se toca (`coruna` sigue sin encontrar `A Coruña`). Hay que contarlo en la sección de IA de la memoria.
- **Modelos sin espacios y SsangYong (aprobado por el grupo y hecho el 7/12/2026, falta subirlo a `dev`).** Con la descarga grande del 7/12 (3.357 anuncios) salieron nombres sin unificar:
  1. Modelos escritos con y sin espacio según la web: AutoHero pone `C 3` y `RAV 4`, y OcasionPlus `DS 4` y `DS 7`, mientras que las demás webs ponen `C3`, `Rav4` y `DS4`. Al buscar o comparar `c3` se perdían los 18 Citroën C3 de AutoHero (y con `rav4`, sus 16 RAV 4). Ahora `buscador.py` (`cumple_filtros()`), `servidor.py` (`comparar()`) y `comparador.py` (`comparar_precios()`) comparan el modelo **también sin espacios** (`.replace(" ", "")` en lo que escribe el usuario y en el anuncio).
  2. `limpieza.py`: `MARCAS` une `Ssangyong` y `Ssangyong Kgm` en `SsangYong` (de 59 marcas a 57).
  Comprobado: con 1.500 búsquedas y comparando los 408 pares marca/modelo, nunca sale un coche menos. Solo cambian los 12 pares de C3, RAV4 y DS, que ahora encuentran los coches de todas las webs. Efecto secundario: con trozos de 2 letras pueden salir coches de más, porque al quitar los espacios se juntan palabras (`as` encuentra «Sports Tourer»). Con nombres de modelo completos no pasa.

## Archivos

| Archivo | Qué hace |
|---|---|
| `flexicar.py`, `ocasionplus.py`, `autohero_api.py`, `cochescom.py` | Extractores. Misma estructura: `extraer(max_paginas)`, `coches_de_pagina()` (`pedir_pagina()` en AutoHero) y `convertir()` |
| `esquema.py` | Formato común: `crear_anuncio()` (14 campos, siempre en el mismo orden) y `validar_anuncio()` (devuelve la lista de problemas; `[]` si está bien) |
| `utils.py` | `descargar()` (User-Agent, 3 s de pausa, hasta 3 intentos), `guardar_json()`, `recibir_mensaje()` (lee un mensaje entero de un socket, en trozos de 4096 bytes hasta el `\r\n`), `normalizar_combustible()` y `normalizar_cambio()` |
| `recoger.py` | Ejecuta los cuatro extractores con `PAGINAS_POR_WEB` (ahora 10) y guarda `datos/<web>.json` |
| `limpieza.py` | Unifica marcas, modelos, versiones y provincias, quita datos imposibles y repetidos y guarda `datos/catalogo.json` |
| `buscador.py` | Pide los filtros, busca, ofrece alternativas y muestra los coches de 10 en 10 (pregunta Sí/No) |
| `comparador.py` | Programa en local con menú: 1 descargar, 2 limpiar, 3 buscar, 4 comparar. Sirve para **preparar los datos** |
| `servidor.py` | Servidor con sockets TCP (puerto 10000), como en la Práctica 8: `setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)` (para poder reiniciarlo sin esperar al TIME_WAIT), `bind`, `listen` y un bucle con `accept`, `recibir_mensaje`, `sendall` y `close`. `responder()` reparte la petición según la orden. Si un cliente se desconecta a mitad, un `try/except OSError` en el bucle avisa y el servidor sigue funcionando. Solo guarda los anuncios que pasan `validar_anuncio()` (si no llega ninguno válido, mantiene el anterior). Guarda el catálogo en `datos/catalogo_servidor.json` y lo recupera al arrancar |
| `cliente.py` | Menú que habla con el servidor por sockets TCP: 1 enviar el catálogo, 2 buscar, 3 comparar, 4 descargar + limpiar + enviar (comprueba antes con `ESTADO` que el servidor responde). `enviar_peticion()` abre una conexión por petición (`connect`, `sendall`, `recibir_mensaje`, `close`, con `settimeout(10)`). Avisa si no puede conectar (`OSError`) o si el servidor responde `ERROR` |
| `ver_datos.py` | Comprobación: muestra el primer anuncio de cada JSON de `datos/` |
| `requirements.txt` | requests, beautifulsoup4 y lxml (para el sitemap XML de Flexicar). Los sockets vienen con Python |
| `presentacion/` | Transparencias de la entrega 4 (`Transparencias_Entregable_4.pptx`, con notas del orador) y `guion.md`: de cada diapositiva, qué pone, la idea que hay detrás, dónde está en el código y posibles preguntas del profesor. Si alguien no entiende una diapositiva, explicársela con este guion y el código |
| `datos/` | Un JSON por web (se suben a GitHub). `catalogo.json` y `catalogo_servidor.json` se generan y no se suben |
| `.github/workflows/tests.yml` | En cada push, GitHub instala las librerías y comprueba que ningún `.py` tiene errores de sintaxis |

Cómo se usa:
1. `pip install -r requirements.txt`
2. `python comparador.py` → opción 1 (descargar, unos 3 minutos) y opción 2 (limpiar).
3. Terminal 1: `python servidor.py`. Terminal 2: `python cliente.py` → Enter en la IP (o la IP del ordenador del servidor) → opción 1 para enviar el catálogo y luego buscar o comparar.

Protocolo entre cliente y servidor (texto terminado en `\r\n`, como `ENVIAR;destino;mensaje` en la Práctica 8; los datos van en JSON):

| Petición | Respuesta |
|---|---|
| `ESTADO` | `OK;{"anuncios": N}` |
| `CATALOGO;[anuncios]` | `OK;{"guardados": N, "descartados": M}` (o `ERROR` si no hay ninguno válido) |
| `BUSCAR;{filtros}` (los 8 filtros, `null` si están vacíos) | `OK;{"resultados": [...], "alternativas": [...]}` |
| `COMPARAR;{"marca": ..., "modelo": ...}` | `OK;[{"web", "coches", "mas_barato", "precio_medio"}, ...]` |
| Orden desconocida o datos incorrectos | `ERROR;motivo` |

Campos del formato común: `fuente, id_anuncio, url, marca, modelo, version, año, km, combustible, cambio, precio_contado, provincia, tipo_vendedor, fecha_recogida`. El campo del año se llama **`año`** (con ñ) en todo el proyecto, también en los JSON y en el filtro `año_minimo`. Siempre el **precio al contado**, nunca el financiado ni la cuota. Si falta un dato se deja vacío, no se inventa. No se guardan datos personales de los vendedores.

Vocabulario: combustible `gasolina, diesel, hibrido, hibrido_enchufable, electrico, glp, gnc`; cambio `manual, automatico`; vendedor `profesional, particular, desconocido`.

## Cómo saca los datos cada web

| Web | Páginas | Dónde están los datos | Precio al contado | Provincia |
|---|---|---|---|---|
| Flexicar | Páginas de marca y modelo de Valencia del sitemap (12 coches máx. cada una) | `__NEXT_DATA__` → `initialVehicles` | `cashPrice` (`price` es el financiado) | Valencia fija |
| OcasionPlus | Listado de Valencia con `?page=N` (20 por página; la página 1 va sin parámetro) | JSON-LD (`ItemList` de `Vehicle`) + tarjeta HTML para la ubicación | `offers.price` (el número grande de la tarjeta es el precio anterior a la oferta) | Texto de la tarjeta antes del guion |
| AutoHero | POST a la consulta `searchAdV9AdsV2`, de 24 en 24 (`offset`) | Respuesta JSON | `offerPrice` en céntimos | 2 primeras cifras del código postal de la sede |
| coches.com | Listado general con `?page=N` (20 por página) | `__NEXT_DATA__` → `props.pageProps.classifieds.classifiedList` | `price` (`priceOffer` es el financiado) | `currentProvince` |

Flexicar: la API `services.flexicar.es` carga el resto de coches al hacer scroll, pero su `robots.txt` lo prohíbe todo, así que no se usa.

## Lo que sabemos de coches.com

- El listado es `https://www.coches.com/coches-segunda-mano/coches-ocasion.htm`; `/coches-segunda-mano/` es solo una página de presentación.
- Responde 200 a `requests` con User-Agent; no hace falta Selenium. A veces no acepta la conexión a la primera (ConnectTimeout) y al reintentar responde en 1 s: por eso `descargar()` reintenta.
- `price` es el **contado** y `priceOffer` el **financiado** (al revés que Flexicar). No vale «el mayor es el contado»: hay coches con el financiado más alto.
- El JSON no trae la URL de la ficha: se saca de los `<a>` con `?id=` y se cruza por `visibleId`.
- El listado mezcla ocasión con km 0: se descartan con `isKm0` (en el JSON, `category` 2 = km 0 y 3 = ocasión; no se ha visto ninguna categoría de seminuevos). OcasionPlus también mete coches nuevos en su listado y se quitan igual (enlace con `?condition=new`); Flexicar y AutoHero no tienen km 0.
- El mismo coche puede salir varias veces con distinto `visibleId`, una por cada sede del vendedor (Subastacar: Madrid, Barcelona y Sevilla; Dursan: Valencia, Madrid y Alicante). `extraer()` las junta por matrícula en un solo anuncio con varias provincias separadas por `" / "`.
- Todos los híbridos llevan «Gasolina» en el combustible («Híbrido Enchufable Gasolina»): `normalizar_combustible()` mira primero si es híbrido.
- `coches-ocasion-en-valencia.htm` filtra por **concesionarios con sede en Valencia**, no por dónde está el coche.
- Las marcas vienen en mayúsculas (`limpieza.py` las unifica). Puede haber vendedores particulares (`dealer.type == "INDIVIDUAL"`); en las otras tres webs todos son profesionales.
- `robots.txt`: para `User-agent: *` solo prohíbe `/reserva`, `/contacto` e `/index.php`, con `Allow: /`.

## Ramas de Git: `dev` y `main`

Repositorio: `github.com/diegomolinacatala/comparador-coches`.

- **`main`** — la versión estable. **Nunca se trabaja ni se hace commit directamente en `main`.**
- **`dev`** — la rama de desarrollo. Todo el trabajo se hace aquí.

Forma de trabajar:
1. Antes de empezar: `git checkout dev` y `git pull`.
2. Trabajar, probar que funciona y hacer commit en `dev`.
3. `git push origin dev`.
4. Cuando lo de `dev` está probado y el grupo está de acuerdo, se pasa a `main` con un Pull Request `dev` → `main`.
5. Si alguien sube algo a `main`, hay que traerlo también a `dev`.

Reglas para Claude:
- Antes de cualquier commit, comprobar con `git branch --show-current` que estamos en `dev`. Si estamos en `main`, **parar y avisar**.
- No hacer merge de `dev` en `main`, ni push a `main`, ni push con `--force`, salvo que se pida expresamente.
- Antes de cambiar de rama, comprobar con `git status` que no hay cambios sin guardar.
- Los JSON de `datos/` cambian cada vez que se descarga: preguntar antes de subirlos.

## Reglas para el código

- **Solo lo visto en clase**: `requests` (GET y POST) con cabeceras, HTML, JSON, XML, BeautifulSoup (`find`, `find_all`, `get`, `get_text`), sockets con `from socket import *` como en las Prácticas 7 (UDP) y 8 (TCP), el filtrado de datos del Tema 3 y Python básico. Nada de Selenium, Scrapy, expresiones regulares, selectores CSS ni `sort(key=...)`. Si algo no se puede hacer sin salirse de lo dado, **avisar antes**. Ya usamos cuatro cosas que no salen en las prácticas porque hacían falta: `sendall()` (con `send()` el catálogo no llegaba entero), el bucle de `recibir_mensaje()`, `except OSError` en el cliente y `SO_REUSEADDR` en el servidor (sin él, al reiniciarlo había que esperar unos 15 s).
- Código **sencillo y comentado en español**: lo tenemos que entender y defender delante del profesor.
- Antes de simplificar o cambiar algo, comprobar que el resultado es **exactamente el mismo** que antes.
- Respetar el `robots.txt` de cada web y mantener la pausa entre peticiones.
- El código común (`esquema.py`, `utils.py`, `recoger.py`, `buscador.py`) y los extractores de los demás afectan a todos: avisar al grupo antes de cambiarlos.
- **Uso de IA:** la asignatura exige indicar en cada entrega qué ha hecho la IA y con qué modelo. Lo que escriba Claude hay que declararlo, aunque luego lo simplifiquemos o adaptemos.
- Si no estás seguro de algo, pregunta antes de ejecutar.
