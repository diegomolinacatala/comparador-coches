# Guion de la presentación (Entrega 4)

Guion de las transparencias de `Transparencias_Entregable_4.pptx`, de diapositiva en diapositiva. De cada una se explica:

- **Qué pone**: el mensaje de la diapositiva en una frase.
- **La idea**: lo que hay detrás y lo que hay que saber contar.
- **En el código**: dónde está, para poder enseñarlo o repasarlo.
- **Si preguntan**: preguntas que puede hacer el profesor, con una respuesta corta.

Si no entiendes algo, pídele a Claude, dentro de esta carpeta, algo así: *«Explícame la diapositiva 11 con presentacion/guion.md y el código»*. También puedes preguntarle por una sola línea de una diapositiva.

Cada diapositiva lleva además unas notas del orador en el PowerPoint (vista Moderador), con lo que se puede decir en voz alta.

Las cifras (731 anuncios, 113/200/240/178 por web, de 72 a 45 marcas…) son de la recogida del **23/11/2026**, las mismas que en la memoria. Si se cambian en la memoria, hay que cambiarlas también aquí y en las transparencias.

Cada uno presenta la diapositiva de su web (5 a 8). El resto se reparte en el grupo.

**El coche.** Un coche naranja recorre la presentación con la transición Morph de PowerPoint: se llama `!!coche` en todas las diapositivas y Morph lo mueve de una a otra. En la portada aparece grande. De la 2 a la 19 va por una carretera arriba a la derecha que hace de barra de progreso (Inicio, Webs, Datos, Sockets, Demo, Cierre). En la 11 hace de petición `BUSCAR` que viaja al servidor, en la 15 se aparca junto al precio más barato y en la 20 acompaña a «¿Preguntas?». Morph necesita PowerPoint 2019 o Microsoft 365; en otros programas se ve un fundido normal.

> Guion y transparencias preparados con Claude (Opus 5.5) a partir del código y de la memoria. Hay que declararlo en el apartado de IA (ya está en la diapositiva 19).

---

## 1. Portada

**Qué pone:** el título, los cuatro nombres y las cuatro webs que acaban en «Un catálogo común».

**La idea:** las cuatro webs entran por arriba y salen como un solo catálogo. Es el resumen visual del proyecto: cuatro fuentes distintas convertidas en un único formato.

---

## 2. Buscar coche en cuatro webs a la vez

**Qué pone:** el problema (hay que buscar web por web y cada una enseña los datos a su manera) y nuestra idea (un solo buscador con los ocho filtros).

**La idea:** el valor del proyecto está en **juntar**. Una vez juntos los anuncios, se ve de un vistazo en qué web sale más barato un coche. La captura es una búsqueda real de un Seat Ibiza en Valencia.

**En el código:** los ocho filtros se piden en `buscador.py` → `pedir_filtros()` y se comprueban en `cumple_filtros()`.

**Si preguntan:**
- *¿Estimáis el precio justo de un coche?* No. Solo comparamos lo que publican las webs, sin estimar precio ni estado.
- *¿Qué pasa si dejo un filtro vacío?* No se usa (queda como `None`).

---

## 3. Flujo de datos

**Qué pone:** el diagrama completo en cuatro pasos: descarga, limpieza, envío y búsqueda.

**La idea:** es el mapa de todo lo que viene después. Hay que saber contarlo de izquierda a derecha:
1. Cada extractor descarga su web y pasa los coches al formato común → `datos/<web>.json`.
2. `limpieza.py` junta los cuatro ficheros, unifica nombres y crea `datos/catalogo.json`.
3. El cliente envía ese catálogo al servidor por un socket TCP.
4. El servidor guarda el catálogo y responde a las búsquedas y comparaciones.

**En el código:** `recoger.py` (paso 1), `limpieza.py` (paso 2), `cliente.py` y `servidor.py` (pasos 3 y 4). `comparador.py` hace los pasos 1 y 2 en local con un menú.

**Si preguntan:**
- *¿Por qué no descarga el servidor directamente?* Porque la entrega pide separar cliente y servidor: el cliente prepara los datos y el servidor los guarda y contesta. También se puede hacer todo seguido con la opción 4 del cliente.

---

## 4. Las fuentes de datos

**Qué pone:** las cuatro webs, quién lleva cada una, si tiene coches de Valencia o de toda España y por qué se descartó CochesOk.

**La idea:**
- Flexicar y OcasionPlus se recorren en sus páginas de Valencia; AutoHero y coches.com venden a toda España. Por eso el comparador cubre toda España y cada anuncio guarda su provincia.
- La cuarta web era CochesOk, pero tenía Cloudflare (un servicio que bloquea a los programas que no son un navegador) y respondía 403 (prohibido) a todas las peticiones. En el Entregable 2 la cambiamos por coches.com.

**En el código:** las cuatro webs se descargan con `utils.py` → `descargar()`, que manda un User-Agent de navegador (`CABECERAS`), espera 3 s entre peticiones (`ESPERA`) y reintenta hasta 3 veces (`REINTENTOS`).

**Si preguntan** (no sale en la diapositiva, pero conviene saberlo):
- *¿No se podía saltar el bloqueo de CochesOk?* Habría hecho falta simular un navegador (por ejemplo con Selenium), que no está entre lo visto en clase, y además la web no quiere que se descarguen sus datos así.
- *¿Respetáis las webs?* Sí: seguimos el `robots.txt` de cada una, mandamos un User-Agent de navegador y esperamos 3 s entre peticiones.
- *¿Por qué no usáis la API de Flexicar?* Su `robots.txt` lo prohíbe todo.
- *¿Por qué reintentar?* coches.com a veces no acepta la conexión a la primera y al segundo intento responde enseguida.

---

## 5. Flexicar: sitemap y JSON de la página (Álvaro)

**Qué pone:** de qué páginas se sacan los coches, dónde están los datos, cuál es el precio al contado y de dónde sale la provincia.

**La idea:**
- Flexicar no tiene un listado con `?page=N`. El sitemap XML (la lista de páginas que la web da a los buscadores) se recorre con BeautifulSoup y nos quedamos con las páginas de modelo de Valencia.
- Cada página trae sus coches (12 como máximo) en un JSON escondido, `__NEXT_DATA__`, dentro de una etiqueta `<script>`.
- **Trampa del precio:** `price` es el financiado y el contado es `cashPrice`. Lo comprobamos comparando con la web.

**En el código:** `flexicar.py` → `urls_valencia()`, `coches_de_pagina()` y `convertir()`.

**Si preguntan:**
- *¿Por qué solo 10 modelos?* Cada página es un modelo y descargamos 10 páginas por web (`PAGINAS_POR_WEB` en `recoger.py`). Con más páginas habría más modelos, pero la descarga tardaría más.
- *¿Qué es `__NEXT_DATA__`?* El JSON con el que las webs hechas con Next.js montan la página. Leerlo es más fiable que leer el HTML.

---

## 6. OcasionPlus: JSON-LD y tarjeta HTML (Manuel)

**Qué pone:** el listado de Valencia de 20 en 20, el JSON-LD como fuente de datos y la ubicación sacada de la tarjeta HTML.

**La idea:**
- El JSON-LD es un JSON que las webs ponen para los buscadores (`<script type="application/ld+json">`). Trae una `ItemList` con los coches.
- La ubicación no está en el JSON: se lee de la tarjeta HTML de cada coche, y nos quedamos con lo que hay antes del guion («Valencia - Alzira» → Valencia).
- **Trampa del precio:** el número grande de la tarjeta es el precio de antes de la oferta. El bueno es `offers.price` del JSON.
- El listado mezcla coches nuevos (enlace con `?condition=new`): se quitan.

**En el código:** `ocasionplus.py` → `coches_de_pagina()`, `buscar_ubicacion()`, `rutas_nuevos()` y `convertir()`.

**Si preguntan:**
- *¿Por qué la página 1 va sin `?page=1`?* Porque la web la sirve así; `url_pagina()` lo tiene en cuenta.

---

## 7. AutoHero: la API de la propia web (Diego)

**Qué pone:** se piden los coches a la API de AutoHero de 24 en 24, el precio viene en céntimos y la provincia sale del código postal.

**La idea:**
- Es la única web en la que **no se lee HTML**. La página pide los coches a su propia API (la consulta `searchAdV9AdsV2`). Copiamos esa petición de la pestaña Red del navegador y la repetimos con `requests.post`.
- Para pasar de página solo cambia el `offset`: 0, 24, 48…
- La respuesta ya es JSON. El precio al contado es `offerPrice` y viene en céntimos: se divide para pasarlo a euros.
- El combustible y el cambio llegan como códigos (1039 = gasolina, 1138 = manual) y se traducen con dos diccionarios.
- La provincia sale de las dos primeras cifras del código postal de la sede (45… → Toledo, 46… → Valencia).

**En el código:** `autohero_api.py` → `CUERPO` (el cuerpo de la petición), `pedir_pagina(offset)`, `euros()`, `COMBUSTIBLES`, `CAMBIOS`, `PROVINCIAS` y `convertir()`.

**Si preguntan:**
- *¿Es legal usar su API?* Es la misma petición que hace la web al cargar el listado, y su `robots.txt` no la prohíbe. Mantenemos la pausa de 3 s.
- *¿Por qué POST y no GET?* Porque la consulta lleva un cuerpo JSON con los filtros y el `offset`.

---

## 8. coches.com: JSON de la página y enlaces (Miguel)

**Qué pone:** el listado general de toda España, el JSON `__NEXT_DATA__`, el precio, la provincia y los coches repetidos en varias sedes.

**La idea:**
- Mismo tipo de JSON que Flexicar (`__NEXT_DATA__` → `classifiedList`), pero **sin la URL de la ficha**: se saca de los enlaces `<a>` del HTML y se empareja con cada coche por `visibleId`.
- **Trampa del precio, al revés que Flexicar:** `price` es el contado y `priceOffer` el financiado.
- Se quitan los km 0 (`isKm0`).
- **Coches repetidos en varias sedes:** algunos vendedores publican el mismo coche en varias ciudades, cada vez con un id distinto. Se reconocen por la matrícula y se guarda un solo anuncio con todas sus provincias («Madrid / Barcelona / Sevilla»). La matrícula solo se usa para comparar, no se guarda. El buscador acepta el coche si la provincia buscada es una de las suyas.

**En el código:** `cochescom.py` → `coches_de_pagina()`, `enlaces_de_pagina()`, `convertir()`, `extraer()` y `juntar_provincias()`. Para las provincias juntas, también `limpieza.py` → `unificar_provincia()` y `buscador.py` → `cumple_filtros()`.

**Si preguntan:**
- *¿Por qué no quedarse solo con la primera copia?* Porque al filtrar por provincia no saldría un coche que sí se vende allí.
- *¿Y si no trae matrícula?* No se puede emparejar y se queda como estaba.

---

## 9. Un formato común para las cuatro webs

**Qué pone:** un anuncio real de AutoHero con los 14 campos, los tres sitios donde se valida y que si falta un dato no se inventa.

**La idea:**
- Cada web llama a las cosas de una forma. `crear_anuncio()` las pasa a una ficha con los mismos 14 campos y en el mismo orden. Así, el resto del programa trata igual a las cuatro webs.
- `validar_anuncio()` devuelve la lista de problemas del anuncio (vacía si está bien). Se usa en tres sitios: `recoger.py` (para contar los válidos), `limpieza.py` (los que no valen no entran) y `servidor.py` (no se fía de lo que llega por la red).
- Si un dato falta, se deja vacío (`None`). Los anuncios sin precio, modelo, año o km no entran en el catálogo, porque no se pueden comparar.

**En el código:** `esquema.py` → `crear_anuncio()`, `validar_anuncio()` y las listas `COMBUSTIBLES`, `CAMBIOS` y `TIPOS_VENDEDOR`.

**Si preguntan:**
- *¿Por qué el campo se llama `año` con ñ?* Para que se entienda; Python lo acepta. Se usa igual en todo el proyecto.
- *¿Siempre es el precio al contado?* Sí, nunca el financiado ni la cuota.

---

## 10. Limpieza de los datos

**Qué pone:** ejemplos de nombres antes y después de unificar, valores imposibles, repetidos y el dato «72 → 45».

**La idea:**
- Si no se limpiara, al buscar «Ford» no saldrían los coches de coches.com, que escribe «FORD». Se unifican marcas, modelos, versiones y provincias.
- Se quitan valores imposibles: precio de menos de 500 € o más de 500.000 €, más de 1.000.000 km o año fuera de 1950–2027.
- Se quitan repetidos **dentro de cada web** (misma web y mismo id). Entre webs no: dos anuncios parecidos en webs distintas pueden ser coches distintos.
- Resultado: los nombres de marca distintos bajan de 72 a 45.

**En el código:** `limpieza.py` → `MARCAS`, `PROVINCIAS`, `unificar_marca()`, `unificar_modelo()`, `unificar_version()`, `unificar_provincia()`, `es_correcto()`, `limpiar()` y `crear_catalogo()`.

**Si preguntan:**
- *¿Por qué al limpiar dos veces sale lo mismo?* Porque cada vez se parte de los mismos `datos/<web>.json`, no del catálogo ya limpio.
- *¿Cuántos imposibles o repetidos había?* Con los 731 anuncios, ninguno. La limpieza sirve sobre todo para unificar nombres.

---

## 11. Cliente y servidor con sockets TCP

**Qué pone:** por qué TCP y no UDP, los pasos del servidor y del cliente, y una búsqueda completa de ida y vuelta.

**La idea (es lo que más puntúa en la rúbrica, hay que dominarlo):**
- **TCP y no UDP:** el catálogo ocupa unos 370 KB y tiene que llegar entero y en orden. TCP lo garantiza. Con UDP cada mensaje va suelto, se puede perder y no pasa de unos 64 KB.
- **Servidor:** prepara el socket una vez (`socket`, `bind`, `listen`). Después, en un bucle, por cada cliente hace `accept`, `recv`, `sendall` y `close`.
- **Cliente:** abre una conexión nueva para cada petición (`connect`, `sendall`, `recv`, `close`), como en la Práctica 8.
- `bind(("", 10000))`: la cadena vacía significa «todas las interfaces de red», así se pueden conectar otros ordenadores, no solo el propio.

**En el código:** `servidor.py`, al final (el bucle `while True` con `accept()`), y `cliente.py` → `enviar_peticion()`.

**Si preguntan:**
- *¿Atiende a varios clientes a la vez?* No, de uno en uno: el bucle atiende una conexión y pasa a la siguiente. Como cada petición dura muy poco, basta para el proyecto.
- *¿Qué es `SOCK_STREAM`?* El tipo de socket de TCP (`SOCK_DGRAM` sería UDP, como en la Práctica 7).
- *¿Por qué el puerto 10000?* Cualquier puerto libre por encima de 1024 vale (los de debajo están reservados); el cliente y el servidor solo tienen que usar el mismo.

---

## 12. El protocolo de mensajes

**Qué pone:** el formato `ORDEN;datos en JSON\r\n`, la respuesta `OK;datos` o `ERROR;motivo`, y la tabla con las cuatro órdenes.

**La idea:**
- Es un protocolo de texto inventado por nosotros, con la misma forma que `ENVIAR;destino;mensaje` de la Práctica 8.
- El servidor separa la orden de los datos por el **primer** `;` (`split(";", 1)`), porque dentro del JSON también puede haber `;`.
- El `\r\n` marca dónde acaba el mensaje: TCP no separa mensajes, envía un chorro de bytes.
- Las cuatro órdenes son `ESTADO`, `CATALOGO`, `BUSCAR` y `COMPARAR`. Cualquier otra cosa recibe `ERROR;motivo`.

**En el código:** `servidor.py` → `responder()`, que reparte la petición a `estado()`, `guardar_catalogo()`, `buscar()` o `comparar()`.

**Si preguntan:**
- *¿Por qué JSON?* Porque los anuncios ya son diccionarios y listas: `json.dumps` los pasa a texto y `json.loads` los recupera.
- *¿Qué pasa si los datos no son JSON válido?* `json.loads` lanza `ValueError` y el servidor responde `ERROR;Los datos no están en formato JSON`.

---

## 13. Mensajes grandes y errores

**Qué pone:** los tres problemas que resolvimos (`recibir_mensaje()`, `sendall()` y `SO_REUSEADDR`) y las tres situaciones que el programa distingue (no conecta, datos incorrectos y sin resultados).

**La idea:**
- `recv(4096)` lee como mucho 4 KB de golpe. El catálogo es mucho más grande, así que `recibir_mensaje()` repite `recv` y junta los trozos hasta que llega el `\r\n`.
- `send()` puede mandar solo una parte; `sendall()` manda todos los bytes. Con `send()` el catálogo no llegaba entero.
- `SO_REUSEADDR`: al cerrar el servidor, el sistema deja el puerto reservado un rato (TIME_WAIT). Con esta opción se puede volver a encender enseguida.
- **No conecta:** servidor apagado, IP mal escrita o 10 s sin respuesta (`settimeout(10)`). El cliente avisa y vuelve al menú, no se cierra.
- **Datos incorrectos:** el servidor responde `ERROR` y sigue funcionando. Si el catálogo no trae ningún anuncio válido, se queda con el anterior.
- **Sin resultados:** no es un error; se ofrecen alternativas.

**En el código:** `utils.py` → `recibir_mensaje()`; `servidor.py` → `setsockopt(...)`, `sendall` y el `try/except OSError` del bucle; `cliente.py` → `settimeout(10)` y `except OSError` en `main()`.

**Si preguntan:**
- *Esto no venía en las prácticas, ¿por qué lo usáis?* Porque hacía falta: con el catálogo completo vimos que no llegaba entero, y sin `SO_REUSEADDR` había que esperar unos 15 s para reiniciar el servidor.
- *¿Y si el cliente se desconecta a mitad?* El `except OSError` del servidor avisa y sigue atendiendo a los demás.

---

## 14. Demo: buscar coches

**Qué pone:** los tres casos de una búsqueda: con resultados (Seat Ibiza), con alternativas (Mercedes Clase A por 16.500 €) y sin resultados (Tesla por 3.000 €).

**La idea:**
- Con resultados: salen ordenados por precio, con la web y el enlace al anuncio.
- Sin resultados dentro del presupuesto: se buscan coches que se pasan como mucho un 10 % (`MARGEN_ALTERNATIVAS = 0.10`) y se dice cuánto se pasan.
- Si tampoco hay alternativas, se pide quitar algún filtro.

**En el código:** `buscador.py` → `buscar()`, `buscar_alternativas()`, `ordenar_por_precio()` y `mostrar()`. En el servidor, `servidor.py` → `buscar()`.

**Si preguntan:**
- *¿Cómo ordenáis sin `sort(key=...)`?* `ordenar_por_precio()` lo hace a mano: mete cada coche en la lista delante del primero que es más caro que él.
- *¿Y si escribo letras donde va un número?* `pedir_numero()` lo vuelve a pedir.

---

## 15. Demo: comparar precios entre webs

**Qué pone:** para el Mercedes Clase A, cuántos coches hay en cada web, el más barato y el precio medio. El gráfico compara las cuatro webs.

**La idea:** es la parte que hace de *comparador*. El más barato está en Flexicar (16.990 €), aunque su precio medio es el más alto. Con un solo coche en coches.com, su más barato y su medio coinciden.

**En el código:** `servidor.py` → `comparar()` (responde una fila por web) y `cliente.py` → `comparar_precios()`. En local, `comparador.py` → `comparar_precios()`.

**Si preguntan:**
- *¿Cómo sabe qué coches son el mismo modelo en webs distintas?* Por la limpieza: marca y modelo están unificados, así que «Mercedes-Benz Clase A» es igual en las cuatro.

---

## 16. Demo en dos ordenadores

**Qué pone:** los pasos de la demo con el servidor en el ordenador A y el cliente en el B, la salida del servidor y la respuesta al enviar el catálogo.

**La idea:**
1. En A: `python servidor.py`, que queda escuchando en el puerto 10000.
2. En B: `python cliente.py` y se escribe la IP de A.
3. Opción 1: se envía el catálogo y el servidor guarda 731 anuncios.
4. Opciones 2 y 3: cada búsqueda o comparación viaja por la red hasta el servidor.
5. Opción 4: descarga, limpia y envía todo seguido (unos 3 minutos, no se hace en directo).

**Pendiente:** la captura del servidor de esta diapositiva se hizo en un solo ordenador (el servidor y el cliente tienen la misma IP). Hay que repetirla con el cliente en otro ordenador y cambiarla aquí y en la memoria.

**En el código:** `cliente.py` → `main()` (el menú), `enviar_catalogo()` y `actualizar_y_enviar()`; en el servidor, el `print("Conexión desde", ...)` del bucle.

**Si preguntan:**
- *¿Cómo sabéis la IP del servidor?* Con `ipconfig` en Windows, mirando la dirección IPv4 de la red a la que está conectado.
- *¿Y si la wifi de la universidad lo bloquea?* Usamos los datos del móvil para que los dos ordenadores estén en la misma red.

---

## 17. Resultados

**Qué pone:** 731 anuncios en el catálogo, todos válidos, de 4 webs con técnicas distintas; el reparto por web y una comprobación con la ficha real de coches.com.

**La idea:**
- Con 10 páginas por web: Flexicar 113, OcasionPlus 200, AutoHero 240 y coches.com 178.
- Los datos se comprobaron con las webs: el primer Seat Ibiza de la búsqueda coincide con su ficha (2010, 246.462 km, diésel, manual, 2.850 €).
- En el Entregable 2 se descargaban 2 páginas por web (unos 139 anuncios) y muchas búsquedas no daban nada.

**Si preguntan:**
- *¿Por qué Flexicar tiene menos?* Cada página es un modelo con 12 coches como máximo, y no todas llegan a 12.
- *¿Por qué no descargáis más páginas?* Con la pausa de 3 s entre peticiones, 10 páginas por web ya son unos 3 minutos.

---

## 18. Limitaciones y decisiones

**Qué pone:** seis limitaciones: los datos caducan, Flexicar solo tiene 10 modelos, las provincias son desiguales, no se quitan repetidos entre webs, no entran los anuncios incompletos y el servidor es sencillo.

**La idea:** es mejor contarlas nosotros antes de que pregunten. La más visible es que los datos son una foto del día de la recogida: un coche puede salir y estar ya vendido. Por eso cada anuncio guarda la fecha y el enlace al anuncio original.

**Si preguntan:**
- *¿Cómo lo mejoraríais?* Descargar más a menudo o más páginas, quitar repetidos entre webs con algún dato fiable y, en el servidor, atender a varios clientes a la vez.
- *¿Es seguro el servidor?* No está pensado para internet: no cifra ni controla quién se conecta. Funciona dentro de la misma red.

---

## 19. Uso de inteligencia artificial

**Qué pone:** qué hizo la IA y qué hicimos nosotros en cada parte, y con qué modelos (Claude Opus 5.5 con Claude Code y Codex de OpenAI).

**La idea:** la rúbrica lo exige (−10 si falta). La IA ayudó sobre todo a programar lo que no sabíamos hacer, a redactar y a hacer las transparencias. Las decisiones, las pruebas y la comprobación de los datos son nuestras. El detalle está en el apartado 12 de la memoria.

**Si preguntan:**
- *¿Entendéis el código?* Para eso está este guion: cada parte tiene que poder explicarla quien la presenta.

---

## 20. Un único proyecto, todo conectado

**Qué pone:** el resumen en tres bloques (adquisición, limpieza y transmisión), el enlace al repositorio y «¿Preguntas?».

**La idea:** cerrar con las tres partes del nombre de la asignatura:
- **Adquisición:** cuatro webs y cuatro técnicas (sitemap XML, JSON dentro de la página, JSON-LD y una API con POST).
- **Limpieza:** un formato común y un catálogo con los mismos nombres en todas las webs.
- **Transmisión:** cliente y servidor con sockets TCP y un protocolo propio, funcionando en dos ordenadores.
