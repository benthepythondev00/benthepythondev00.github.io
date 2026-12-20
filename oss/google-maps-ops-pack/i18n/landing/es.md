# Audita un CSV de negocios de Google Maps con un comando de Python

> Kit manual de revisión de cambios en n8n: flujo inactivo de 3 nodos, 450 observaciones sintéticas, marcas esperadas, hoja de revisión, calculadora de tiempo y guía de configuración. 79 USD pago único.

- **Meta título:** Google Maps Ops Pack (revisión de cambios n8n + CSV de 450 filas) | 79 USD
- **Meta descripción:** Kit manual de revisión de cambios en n8n: flujo inactivo de 3 nodos, 450 observaciones sintéticas, marcas esperadas, hoja de revisión, calculadora de tiempo y guía de configuración. 79 USD pago único.
- **Idiomas:** [English](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md) | [Deutsch](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md)

Una CLI gratuita con licencia MIT que lee una exportación de negocios de Google Maps, valida cada fila, puntúa la completitud del perfil de 0 a 100, compara la cantidad de reseñas y las estrellas con medianas por categoría y ciudad, asigna una puntuación de oportunidad y una siguiente acción, y escribe un CSV enriquecido, un resumen en Markdown y JSON. También sirve las mismas filas puntuadas desde una API JSON local de solo lectura para n8n, Postman o un script.

Licencia MIT. Python 3.9 o superior. Solo biblioteca estándar, sin clave de API y sin llamadas de red.

## Qué hace mapsops

`mapsops.py` es una herramienta de línea de comandos en Python 3.9+ sin dependencias que audita un CSV de negocios de Google Maps. Requiere `place_id`, `name`, `city`, `category`, `rating` y `review_count`; acepta columnas opcionales de contacto, horario, coordenadas, estado y `captured_at`; rechaza place IDs duplicados y números inválidos con el número de línea del CSV, y conserva cualquier columna extra en la salida enriquecida. Cada fila recibe `profile_score`, `opportunity_score`, medianas por categoría y ciudad, brechas de reseñas y calificación, un nivel de reseñas, marcas y una `next_action`.

### Hecho para triage de SEO local repetible

La misma entrada produce los mismos archivos puntuados. Un perfil incompleto se marca en vez de rellenarse: un teléfono, sitio web, dirección, horario, coordenada o calificación faltante queda vacío. El ejemplo `examples/businesses.csv` tiene 14 negocios ficticios en 4 ciudades y 3 categorías y activa todos los tipos de marca de la salida.

Usa la API local con `python3 mapsops.py serve examples/businesses.csv --port 8765`. Las rutas son `GET /businesses`, `GET /businesses/{place_id}`, `GET /summary`, `GET /schema` y `GET /health`. OpenAPI 3.1, Postman v2.1 y `SKILL.md` vienen en el mismo repositorio.

### Archivos por ejecución

- `reports/audit.csv`: filas enriquecidas con todas las columnas calculadas
- `reports/summary.md`: medianas, marcas y principales oportunidades
- `reports/audit.json`: filas puntuadas y resumen para scripts

## Inicio rápido

### Clona el repositorio público

Python 3.9 o superior. No hay nada que instalar.

```bash
git clone https://github.com/benthepythondev00/google-maps-ops-pack-starter.git
cd google-maps-ops-pack-starter
```

### Audita un CSV de instantánea

Pasa tu exportación o la muestra ficticia incluida y elige las rutas de salida.

```bash
python3 mapsops.py examples/businesses.csv --csv reports/audit.csv --md reports/summary.md --json reports/audit.json
```

El comando imprime un resumen en Markdown. Sobre la muestra incluida informa 14 negocios, 4 ciudades, calificación promedio 4,47, 1.294 reseñas en total, mediana de 58 reseñas, puntuación de perfil promedio 91,1 y todos los tipos de marca.

### Sirve las filas puntuadas en local

Inicia la API JSON de solo lectura en loopback para n8n, Postman o un script. Sin clave de API y sin solicitudes salientes.

```bash
python3 mapsops.py serve examples/businesses.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

Ejecuta las pruebas con `python3 -m unittest discover -s tests -v`. El starter incluye 37 pruebas de fórmulas, validación, salida CLI y rutas HTTP.

## Qué produce la muestra

El archivo [businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv) incluido tiene 14 negocios ficticios. El resumen informa 4 ciudades y 3 categorías, calificación promedio 4,47, 1.294 reseñas en total, mediana de 58 reseñas por negocio y puntuación de perfil promedio 91,1.

- **14** negocios puntuados
- **4** ciudades cubiertas
- **3** categorías cubiertas
- **91,1** puntuación de perfil promedio
- **13** tipos de marca activados

### Marcas en la muestra de 14 filas

La muestra activa missing_phone (1), missing_website (1), missing_address (1), missing_hours (2), missing_coordinates (2), missing_rating (2), low_reviews (3), no_reviews (2), below_market_reviews (7), rating_risk (2), below_market_rating (5), duplicate_phone (2) y duplicate_website (2). Las marcas son heurísticas de screening, no rankings ni valoraciones.

## Comandos y salidas

| Comando | Qué escribe o devuelve |
| --- | --- |
| `python3 mapsops.py INPUT --csv audit.csv --md summary.md --json audit.json` | CSV enriquecido, resumen Markdown y JSON de la instantánea puntuada |
| `python3 mapsops.py serve INPUT --port 8765` | API JSON local de solo lectura en 127.0.0.1 con /businesses, /businesses/{place_id}, /summary, /schema y /health |
| `--low-reviews N` (predeterminado 10) | cantidad de reseñas por debajo de la cual una fila recibe `low_reviews` |
| `--rating-risk N` (predeterminado 4.0) | calificación por debajo de la cual una fila calificada con 5 o más reseñas recibe `rating_risk` |

Los números inválidos detienen la ejecución con el número de línea del CSV y el código de salida 2 antes de escribir cualquier archivo. Los valores duplicados de `place_id` se rechazan. OpenAPI 3.1 está en `openapi-3.1.json` y la Colección Postman v2.1 en `postman_collection.json`.

## Qué no hace la CLI gratuita

- No obtiene listados, no scrapea Google Maps, no llama a una API de datos ni lee una base de datos. Solo calcula sobre el CSV que proporcionas.
- Las marcas y puntuaciones son heurísticas de screening, no rankings, valoraciones ni una promesa de que un cambio de perfil aumente la visibilidad. Una cantidad baja de reseñas puede reflejar un negocio más nuevo o una categoría pequeña.
- Las 14 filas de muestra son ficticias. Sustitúyelas por tu propia exportación antes de actuar sobre una marca.
- El Google Maps Ops Pack de pago es un kit manual de revisión de cambios para n8n sobre solicitudes de indicaciones. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada de Google Sheets.

## Preguntas frecuentes

### ¿La CLI mapsops es realmente gratuita?

Sí. La CLI y la API JSON local tienen licencia MIT y se ejecutan sin cuenta, clave de API, cuota ni llamada de red. El Google Maps Ops Pack opcional en Gumroad es una compra única separada de 79 USD con un flujo n8n inactivo de 3 nodos para revisar cambios, 450 observaciones sintéticas, expected.csv, una hoja de revisión, una calculadora de presupuesto de tiempo y una guía de configuración.

### ¿Qué columnas CSV necesita mapsops?

Las columnas requeridas son place_id, name, city, category, rating y review_count. Las opcionales son state, phone, website, address, has_hours, latitude, longitude y captured_at (YYYY-MM-DD). Cualquier columna extra se conserva en el CSV enriquecido.

### ¿Cómo se calculan las puntuaciones y las marcas?

profile_score suma categoría 10, teléfono 15, sitio web 15, dirección 15, horario 10, coordenadas 10, estado 5, calificación presente 10 y al menos una reseña 10, hasta 100. opportunity_score suma missing_phone 15, missing_website 15, missing_address 5, missing_hours 5, missing_coordinates 5, no_reviews 15, low_reviews 10, below_market_reviews 10, rating_risk 15 y below_market_rating 5, con tope en 100. Las medianas se agrupan por categoría y ciudad.

### ¿mapsops scrapea Google Maps o sube mis datos?

No. Solo lee el CSV que pasas, escribe solo en las rutas de salida que eliges e inicia un servidor HTTP local solo cuando ejecutas serve. No llama a Google, Apify ni a otro servicio.

### ¿Qué incluye el Google Maps Ops Pack de 79 USD?

La ficha actual de Gumroad incluye un ZIP START-HERE con START_HERE.md, review_workflow.json (flujo n8n inactivo de 3 nodos), observations.csv (450 observaciones sintéticas), expected.csv (dos marcas verificadas, +20 % y -25 %), review_queue.csv (hoja para hojas de cálculo o Notion) y time_budget.csv (fórmula =B2*B3/60*B4-B5). El archivo original se conserva como referencia con ajustes de flujo vacíos. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada de Google Sheets. Creado con asistencia de IA.

## Google Maps Ops Pack, 79 USD pago único

El paquete de pago añade un flujo n8n inactivo de 3 nodos para revisar cambios en solicitudes de indicaciones, 450 observaciones sintéticas con marcas esperadas, una hoja de revisión para hojas de cálculo o Notion, una calculadora de presupuesto de tiempo y una guía de configuración. La CLI MIT gratuita y la API JSON local siguen siendo gratuitas en GitHub.

- **Obtener el paquete de 79 USD:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Leer el repositorio inicial:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md
- **Repositorio inicial MIT gratuito:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **URL de documentación localizada:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md
- **Descripción de tienda:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/store-listings/es.md

## Archivos del repositorio

- [mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/mapsops.py)
- [README.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/google-maps-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/context7.json)
- [examples/businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv)
- [tests/test_mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/tests/test_mapsops.py)
- [scripts/build_i18n_docs.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/scripts/build_i18n_docs.py)
- [LICENSE](https://benthepythondev00.github.io/oss/google-maps-ops-pack/LICENSE)

Publicado el 2026-12-20 por benthepythondev. Starter gratuito para Google Maps Ops Pack.
