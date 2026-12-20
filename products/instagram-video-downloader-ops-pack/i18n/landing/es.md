# Revisa cambios de reproducciones de video de Instagram en n8n sin feed en vivo

> Compara lecturas consecutivas de reproducciones de video de Instagram por ID y unidad en n8n. 400 observaciones sintéticas, marcas esperadas, hoja de revisión, calculadora de presupuesto de tiempo y guía de configuración por 59 USD pago único.

- **Idioma:** `es` (Español)
- **URL del producto:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Precio:** 59 USD (pago único)
- **Copia de aterrizaje localizada:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/es.md
- **Copia de aterrizaje en inglés:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **Borrador del anuncio:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/store-listings/es.md
- **Referencia LLM:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/es.txt
- **Idiomas:** [English](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ko.md)

Un kit manual para equipos de redes sociales y analítica: importa el flujo inactivo de 3 nodos en n8n, compara lecturas consecutivas de reproducciones de video por ID y unidad, marca cambios del 10% o más y revísalos en hojas de cálculo o Notion. La muestra de 400 filas es sintética. Usa tu propia exportación autorizada para revisiones reales.

**59 USD pago único en Gumroad. Las cuatro observaciones integradas se ejecutan sin credenciales ni inicio de sesión en Instagram. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets.**

## Qué hace el kit

Este kit manual revisa recuentos exportados de reproducciones de video de Instagram. El flujo inactivo de n8n compara lecturas consecutivas por ID y unidad y marca cambios del 10% o más en cualquier dirección. El ZIP incluye una muestra sintética de 400 filas, dos marcas esperadas, una hoja de revisión, una calculadora de presupuesto de tiempo y una guía de configuración. Para exportaciones reales conectas tu propio lector CSV y mapeas tus campos.

### Archivos del ZIP START-HERE

- Flujo n8n inactivo de 3 nodos (review_workflow.json) que compara lecturas consecutivas por ID y unidad y marca cambios del 10% o más en cualquier dirección
- CSV con 400 observaciones sintéticas (observations.csv; id, entity_name, video_plays, unit, captured_at) y expected.csv con dos marcas de ejemplo verificadas (+20% y -25%)
- Hoja de revisión (review_queue.csv) para triaje en hojas de cálculo o Notion
- Calculadora de presupuesto de tiempo (time_budget.csv) con fórmula funcional para horas ahorradas y ahorro neto mensual
- Guía de configuración (START_HERE.md) para importar, mapear campos y revisar los límites; el archivo original permanece en el ZIP como referencia
- El archivo original permanece como referencia; su flujo tiene ajustes vacíos y en su lugar se usa la nueva guía y el nuevo flujo

## Ejemplo resuelto: Studio reel 1

Studio reel 1 empieza en 5.000 reproducciones, sube a 6.000 (+20%), se mantiene plana y luego baja a 4.500 (-25%). Las cuatro observaciones integradas de review_workflow.json producen esas dos marcas, y expected.csv lista las mismas dos marcas para comparar.

Para observations.csv sintético completo de 400 filas, espera 200 marcas en 100 series con cuatro lecturas cada una. Usa tus propios insights exportados para trabajo real, compara ventanas de tiempo iguales y separa las reproducciones promocionadas.

## Configura el flujo

### Abre el ZIP START-HERE e importa el flujo

Abre primero START_HERE.md. Importa review_workflow.json en n8n y ejecuta el flujo inactivo manualmente. Las cuatro observaciones integradas se ejecutan sin credenciales, sin inicio de sesión en Instagram y sin llamada de red.

### Compara las dos marcas integradas

Ejecuta el flujo y abre el nodo Flag material changes. Compara los dos elementos de salida con expected.csv: +20% y -25% para Studio reel 1. La lectura plana no genera alerta, y el umbral incluye el 10% en cualquier dirección. Edita minimumPercent en el nodo Code para cambiarlo.

### Prueba las 400 observaciones sintéticas

Sustituye Sample observations por un lector CSV que devuelva un elemento por fila desde observations.csv. Las 400 observaciones son sintéticas. Espera 200 marcas: dos por serie en 100 series con cuatro lecturas cada una.

### Mapea tu propia exportación

Conecta un lector CSV y mapea tus campos: id estable entre revisiones, entity_name descriptivo, video_plays positivo y numérico, unit consistente (plays) y captured_at como fecha ISO con zona horaria. Convierte antes los valores a la misma unidad. Una sola observación no tiene comparación y las lecturas contradictorias en un mismo momento detienen la ejecución. Compara ventanas de tiempo iguales y separa las reproducciones promocionadas.

### Revisa con la hoja y el presupuesto de tiempo

Usa review_queue.csv en hojas de cálculo o Notion, agrupa por status y filtra los cambios unreviewed. Registra la revisión de origen, el revisor y la decisión antes de actuar. Importa time_budget.csv con las fórmulas activadas y reemplaza B2 a B5 con datos medidos: 120 revisiones, 5 minutos ahorrados por revisión, 30 USD por hora y 50 USD de costos devuelven 250 USD. El flujo no escribe hojas de cálculo.

## Límites y alcance

- No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets.
- El kit revisa recuentos exportados de reproducciones de video. No descarga videos de Instagram, no lee cuentas privadas ni elude controles de acceso.
- Las cuatro observaciones integradas se ejecutan sin credenciales. Para tus propios datos, conecta un lector CSV y mapea tus campos.
- El archivo original permanece en el ZIP como referencia y su flujo tiene ajustes vacíos. Usa la nueva guía y el nuevo flujo.
- Kit independiente, no afiliado ni respaldado por Instagram o Meta. Creado con asistencia de IA.

## Preguntas y respuestas del comprador (es)

### ¿El paquete descarga videos de Instagram o extrae datos en vivo?

No. Es un kit manual de revisión de cambios en n8n para tus propios insights exportados de reproducciones de video de Instagram. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Las cuatro observaciones integradas se ejecutan sin credenciales y la muestra de 400 filas es sintética.

### ¿Qué incluye el kit de 59 USD?

El ZIP START-HERE contiene un flujo n8n inactivo de 3 nodos (review_workflow.json), 400 observaciones sintéticas (observations.csv), expected.csv con dos marcas de ejemplo (+20% y -25%), una hoja de revisión (review_queue.csv), una calculadora de presupuesto de tiempo (time_budget.csv) y una guía de configuración (START_HERE.md). El archivo original permanece disponible como referencia con su flujo de ajustes vacíos.

### ¿Cómo marca cambios el flujo?

Compara lecturas consecutivas por ID y unidad y marca cambios del 10% o más en cualquier dirección. En el ejemplo integrado, Studio reel 1 empieza en 5.000 reproducciones, sube a 6.000 (+20%), se mantiene plana y luego baja a 4.500 (-25%). La lectura plana no genera alerta y una sola observación no tiene comparación. Las lecturas contradictorias en un mismo momento detienen la ejecución. Edita minimumPercent en el nodo Flag material changes para cambiar el umbral inclusivo.

### ¿Puedo usar mi propia exportación de insights de video de Instagram?

Sí. Conecta un lector CSV y mapea tus campos a id, entity_name, video_plays, unit y captured_at. Mantén id estable entre revisiones, entity_name descriptivo, video_plays positivo y numérico, unit consistente (plays) y captured_at como fecha ISO con zona horaria. Compara ventanas de tiempo iguales y separa las reproducciones promocionadas. Para la prueba sintética completa de 400 filas, espera 200 marcas. La calculadora de presupuesto de tiempo parte de 120 revisiones, 0 minutos ahorrados, 30 USD por hora y 0 USD de gastos con la fórmula =B2*B3/60*B4-B5; con 5 minutos ahorrados y 50 USD de costos devuelve 250 USD.

### ¿Cuánto cuesta el paquete y dónde lo compro?

El paquete cuesta 59 USD pago único en Gumroad. Gumroad gestiona el pago y la entrega digital como comerciante registrado. Después de la compra, abre primero el ZIP START-HERE, importa review_workflow.json en n8n y ejecútalo manualmente sin credenciales.

## Consigue el kit

59 USD pago único en Gumroad por el ZIP START-HERE: flujo inactivo de 3 nodos en n8n, 400 observaciones sintéticas, marcas esperadas, hoja de revisión, calculadora de presupuesto de tiempo y guía de configuración. Gumroad gestiona el pago y la entrega digital como comerciante registrado.

- **Comprar en Gumroad (59 USD pago único):** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Leer la copia en inglés:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md

Precios y datos del paquete verificados el 2026-12-20 contra el anuncio en vivo de Gumroad https://benthepythondev.gumroad.com/l/hngpcu. Las copias localizadas para de, es, fr, pt-BR, ja y ko se generan desde i18n/locales.json e i18n/store-listings.json con scripts/build_i18n_docs.py.
