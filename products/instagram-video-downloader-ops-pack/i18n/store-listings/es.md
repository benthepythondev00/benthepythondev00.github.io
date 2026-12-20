# Instagram Video Downloader Ops Pack: revisión de insights de video en n8n, 400 observaciones y guía de configuración (es)

- **Idioma:** `es` (Español)
- **URL del producto:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Precio:** 59 USD (pago único)
- **Copia de aterrizaje localizada:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/es.md
- **Referencia LLM:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/es.txt
- **Copia de aterrizaje en inglés:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **Título meta:** Instagram Video Downloader Ops Pack (revisión de insights de video en n8n + CSV de 400 filas) | 59 USD
- **Descripción meta:** Kit manual de revisión de cambios en n8n: flujo inactivo de 3 nodos, 400 observaciones sintéticas de reproducciones de video de Instagram, dos marcas esperadas, hoja de revisión, calculadora de presupuesto de tiempo y guía de configuración. 59 USD pago único.

## Subtítulo

Kit manual de revisión de cambios en n8n para observaciones de reproducciones de video de Instagram (400 filas sintéticas, marcas del 10%), 59 USD pago único

## Descripción de la tienda

Kit operativo manual para equipos de redes sociales y analítica que comparan observaciones recurrentes de reproducciones de video de Instagram por ID y unidad, marcan cambios del 10% o más en n8n y los revisan en hojas de cálculo o Notion.

### Incluido en el ZIP de 59 USD

- Flujo n8n inactivo de 3 nodos (review_workflow.json) que compara lecturas consecutivas por ID y unidad y marca cambios del 10% o más en cualquier dirección
- CSV con 400 observaciones sintéticas (observations.csv; id, entity_name, video_plays, unit, captured_at) y expected.csv con dos marcas de ejemplo verificadas (+20% y -25%)
- Hoja de revisión (review_queue.csv) para triaje en hojas de cálculo o Notion
- Calculadora de presupuesto de tiempo (time_budget.csv) con fórmula funcional para horas ahorradas y ahorro neto mensual
- Guía de configuración (START_HERE.md) para importar, mapear campos y revisar los límites; el archivo original permanece en el ZIP como referencia
- El archivo original permanece como referencia; su flujo tiene ajustes vacíos y en su lugar se usa la nueva guía y el nuevo flujo

### Límites y alcance

No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Usa tus propios insights exportados o las 400 observaciones sintéticas. El kit revisa recuentos de reproducciones de video y no descarga videos de Instagram ni lee cuentas privadas. El archivo original permanece en el ZIP como referencia y su flujo tiene ajustes vacíos; usa la nueva guía y el nuevo flujo. Kit independiente, no afiliado ni respaldado por Instagram o Meta. Creado con asistencia de IA.

## Llamada a la acción

[Consigue el Instagram Video Downloader Ops Pack por 59 USD pago único](https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

## Etiquetas de búsqueda

instagram n8n, video insights, n8n workflow, plantilla n8n, instagram reels, revision cambios, 400 observaciones, csv datos, hoja notion, presupuesto tiempo, marcas 10%, kit manual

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
