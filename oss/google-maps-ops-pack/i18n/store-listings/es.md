# Google Maps Ops Pack: revisión manual de cambios de solicitudes de indicaciones en n8n, 450 observaciones sintéticas y guía de configuración (es)

- **Idioma:** `es` (Español)
- **URL del producto:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Precio:** 79 USD (pago único)
- **URL de documentación localizada:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md
- **Repositorio inicial MIT gratuito:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **Meta título:** Google Maps Ops Pack (revisión de cambios n8n + CSV de 450 filas) | 79 USD
- **Meta descripción:** Kit manual de revisión de cambios en n8n: flujo inactivo de 3 nodos, 450 observaciones sintéticas, marcas esperadas, hoja de revisión, calculadora de tiempo y guía de configuración. 79 USD pago único.

## Subtítulo

Kit manual de revisión de cambios en n8n para solicitudes de indicaciones de Google Maps (79 USD pago único)

## Descripción de tienda

Kit operativo manual para equipos de SEO local y agencias que comparan observaciones consecutivas de solicitudes de indicaciones de Google Maps por id y unidad, marcan cambios del 10 % o más en n8n y los revisan en hojas de cálculo o Notion.

### Incluido en el ZIP de 79 USD

- Flujo de trabajo n8n inactivo de 3 nodos (review_workflow.json) que compara observaciones consecutivas por id y unidad y marca cambios del 10 % o más en cualquier dirección
- CSV con 450 observaciones sintéticas (observations.csv; id, entity_name, direction_requests, unit, captured_at) y expected.csv con dos marcas de ejemplo verificadas (+20 % y -25 %)
- Hoja de revisión (review_queue.csv) para hojas de cálculo o Notion con estado, revisión de origen, revisor, decisión y comprobación
- Calculadora de presupuesto de tiempo (time_budget.csv) con fórmula funcional =B2*B3/60*B4-B5; con 120 revisiones, 5 minutos ahorrados, 30 USD por hora y 50 USD de costos da 250 USD
- Guía de configuración (START_HERE.md) para importar, mapear campos y conocer los límites; el archivo original permanece como referencia en el ZIP
- Archivo original (google-maps-ops-pack.zip) solo como referencia: su flujo tiene ajustes vacíos; usa la nueva guía y el nuevo flujo

### Límites y alcance

Sin feed en vivo, scraper, descargador, sincronización programada ni integración conectada de Google Sheets en el ZIP. Usa tus propios exportes autorizados o las 450 observaciones sintéticas. El archivo original permanece como referencia y su flujo tiene ajustes vacíos; usa la nueva guía y el nuevo flujo. Revisión manual de cambios, no monitoreo automático. Creado con asistencia de IA.

## Comprar

[Obtener Google Maps Ops Pack por 79 USD pago único](https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

## Términos de búsqueda

google maps ops pack, revision de exportaciones de ubicaciones google maps, solicitudes de indicaciones n8n, plantilla de flujo n8n, revision de cambios n8n, 450 observaciones sinteticas, plantilla csv google maps, hoja de revision notion, calculadora de presupuesto de tiempo csv, flujo n8n manual, plantilla ops seo local, revision de datos google maps

## AEO / Preguntas y respuestas del comprador (es)

### ¿Qué incluye el paquete de 79 USD?

El ZIP START-HERE incluye START_HERE.md, review_workflow.json (flujo n8n inactivo de 3 nodos), observations.csv con 450 observaciones sintéticas, expected.csv con dos marcas verificadas (+20 % y -25 %), review_queue.csv como hoja de revisión para hojas de cálculo o Notion y time_budget.csv con la fórmula =B2*B3/60*B4-B5. El archivo original permanece como referencia en el ZIP y su flujo tiene ajustes vacíos.

### ¿El paquete scrapea Google Maps o conecta Google Sheets?

No. El ZIP no incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada de Google Sheets. Las 450 observaciones son sintéticas. Para tus propios datos conecta un lector CSV y mapea los campos. El flujo está inactivo por defecto y se ejecuta manualmente.

### ¿Cómo marca el flujo de n8n un cambio material?

Compara observaciones consecutivas por id y unidad, ordenadas por captured_at, y marca cambios del 10 % o más (inclusive) en cualquier dirección. Un valor sin cambios no genera alerta. Ejemplo: West branch 1 empieza en 200 solicitudes, sube a 240 (+20 %), repite 240 y baja a 180 (-25 %). Lecturas contradictorias en el mismo momento detienen la ejecución y una sola observación no tiene comparación. El umbral minimumPercent se puede editar.

### ¿Hay una CLI gratuita para datos de empresas de Google Maps?

Sí. mapsops.py es una CLI de Python 3.9+ con licencia MIT y una API JSON local. Audita un CSV de negocios de Google Maps con puntuación de perfil, medianas por categoría y ciudad, niveles de reseñas, marcas y next_action, y supera 37 pruebas en GitHub. El paquete opcional de 79 USD es independiente.

### ¿Cómo uso mi propia exportación?

Mapea un id estable, un entity_name descriptivo, direction_requests numérico y positivo, una unidad coherente (requests) y captured_at como marca ISO con zona horaria. Reemplaza Sample observations por un lector CSV. Usa la misma ubicación y duración del periodo y revisa cierres y cambios de horario. Importa time_budget.csv con las fórmulas activadas; 120 revisiones, 5 minutos ahorrados, 30 USD por hora y 50 USD de costos dan 250 USD.
