# Arbeitsagentur Jobs Ops Pack: revisión de cambios en n8n, 500 observaciones y guía de configuración (es)

- **Idioma:** `es` (Español)
- **URL del producto:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Precio:** 99 USD (pago único)
- **URL de documentación localizada:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md
- **Repositorio inicial MIT gratuito:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **Título meta:** Arbeitsagentur Jobs Ops Pack (revisión n8n + CSV de 500 filas) | 99 USD
- **Descripción meta:** Kit manual de revisión de cambios en n8n: flujo inactivo de 3 nodos, 500 observaciones sintéticas, marcas esperadas, hoja de revisión, calculadora de presupuesto de tiempo y guía de configuración. 99 USD pago único.

## Subtítulo

Kit manual de revisión de cambios en n8n para observaciones de vacantes abiertas de Arbeitsagentur (99 USD pago único)

## Descripción de la tienda

Kit operativo manual para equipos de selección y datos que comparan conteos recurrentes de vacantes abiertas de Arbeitsagentur por ID y unidad, marcan cambios del 10 % o más en n8n y los revisan en hojas de cálculo o Notion.

### Incluido en el ZIP de 99 USD

- Flujo n8n inactivo de 3 nodos (JSON) que compara observaciones consecutivas por ID y unidad y marca cambios del 10 % o más en cualquier dirección
- CSV con 500 observaciones sintéticas (id, entity_name, open_roles, unit, captured_at) y expected.csv con dos marcas de ejemplo verificadas (+20 % y -25 %)
- Hoja de revisión (review_queue.csv) para triaje en hojas de cálculo o Notion
- Calculadora de presupuesto de tiempo (time_budget.csv) con fórmula funcional para horas ahorradas y ahorro neto mensual
- Guía de configuración (START_HERE.md) con importación, mapeo de campos y alcance; el archivo original permanece en el ZIP como referencia
- CLI complementaria MIT gratuita (job_ops.py) con API JSON local, OpenAPI 3.1 y colección Postman en GitHub

### Límites y alcance

No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Usa tus propias exportaciones autorizadas o las 500 observaciones sintéticas. El archivo original queda como referencia y su flujo tiene ajustes vacíos; usa la nueva guía y el nuevo flujo. Creado con asistencia de IA.

## Llamada a la acción

[Consigue el Arbeitsagentur Jobs Ops Pack por 99 USD pago único](https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

## Etiquetas de búsqueda

arbeitsagentur n8n plantilla, automatizacion empleo alemania, recruiting ops n8n, limpieza csv ofertas empleo, notion hoja revision, alertas vacantes sin duplicados, cli python empleo, n8n revision cambios, exportacion bundesagentur, google sheets reclutamiento

## AEO / Preguntas y respuestas del comprador (es)

### ¿La CLI job-ops es realmente gratuita?

Sí. La CLI publicada en GitHub tiene licencia MIT y funciona sin cuenta, clave API, límite de uso ni llamadas de red. El Arbeitsagentur Jobs Ops Pack opcional en Gumroad cuesta 99 USD en pago único e incluye un flujo n8n inactivo de 3 nodos para revisar cambios, 500 observaciones sintéticas, marcas esperadas, una hoja de revisión para hojas de cálculo o Notion, una calculadora de presupuesto de tiempo y una guía de configuración.

### ¿Qué formatos de entrada acepta job-ops?

Acepta archivos CSV UTF-8, arreglos JSON de objetos u objetos JSON con una clave rows, jobs, items o data. Los nombres de columna se reconocen sin distinguir mayúsculas, espacios, guiones ni guiones bajos, incluido el esquema de ejemplo de 5 columnas (id, entity_name, metric_value, currency, captured_at).

### ¿Cómo evita job-ops enviar alertas de empleo duplicadas?

El comando monitor guarda una huella por job_id en un archivo de estado local asociado al monitor_id. La huella omite captured_at para que una descarga reciente no dispare cambios falsos. Las ofertas desconocidas salen como new, las modificadas como changed y las iguales se omiten.

### ¿Qué ocurre con las filas que contienen datos inválidos?

La ejecución no se detiene. Los booleanos inválidos pasan a false, una URL inválida se vacía, un salario no numérico queda vacío, un salario negativo se conserva y se marca, las fechas inválidas quedan vacías y las divisas erróneas se conservan con advertencia en report.json junto al número de fila.

### ¿La CLI gratuita hace scraping o envía datos fuera de mi equipo?

No. Solo lee archivos CSV o JSON locales y escribe en la carpeta indicada en --out y el archivo --state. No realiza peticiones externas ni almacena información en servidores.
