# Zumper Rental Ops Pack: revisión de cambios de alquiler en n8n, 600 observaciones y guía de configuración (es)

- **Idioma:** `es` (Español)
- **URL del producto:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Precio:** 99 USD (pago único)
- **Copia de aterrizaje localizada:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/es.md
- **Referencia para LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/es.txt
- **CLI inicial gratuita con licencia MIT:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- **Título meta:** Zumper Rental Ops Pack (revisión de cambios de alquiler en n8n + CSV de 600 filas) | 99 USD
- **Descripción meta:** Kit manual de revisión de cambios en n8n: flujo inactivo, 600 observaciones sintéticas de renta mensual, dos alertas esperadas, hoja de revisión, calculadora de tiempo y guía de configuración. 99 USD pago único.

## Subtítulo

Kit manual de revisión de cambios en n8n para observaciones de renta mensual (600 filas sintéticas, alertas del 10 %), 99 USD pago único

## Descripción de tienda

Kit operativo manual para administradores de propiedades y equipos de alquiler que comparan observaciones recurrentes de renta mensual por ID y unidad, marcan cambios del 10 % o más en n8n y los revisan en hojas de cálculo o Notion.

### Incluido en el ZIP de 99 USD

- Flujo inactivo de n8n que compara lecturas consecutivas de renta mensual por ID y unidad y marca cambios del 10 % o más en cualquier dirección
- observations.csv con 600 observaciones sintéticas de renta mensual y expected.csv con dos alertas de ejemplo (+20 % y -25 %)
- Hoja de revisión (review_queue.csv) para clasificar en hojas de cálculo o Notion
- Calculadora de presupuesto de tiempo (time_budget.csv) con fórmula funcional para horas ahorradas y ahorro neto mensual
- Guía de configuración (START_HERE.md) para importación, mapeo de campos y límites; el archivo original permanece en el ZIP como referencia
- El archivo original permanece disponible como referencia; su flujo tiene ajustes vacíos y usas la nueva guía y el nuevo flujo

### Límites y alcance

No se incluye fuente en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Usa tu propia exportación autorizada de renta mensual o las 600 observaciones sintéticas. El kit revisa filas de cambios de alquiler y no obtiene anuncios de Zumper, no llama a una API de datos ni lee bases de datos. El archivo original permanece en el ZIP como referencia y su flujo tiene ajustes vacíos; usa la nueva guía y el nuevo flujo. Kit independiente, no afiliado ni respaldado por Zumper. Creado con ayuda de IA.

## Llamada a la acción

[Consigue Zumper Rental Ops Pack por 99 USD pago único](https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

## Etiquetas de búsqueda

zumper n8n, cambio de alquiler, renta mensual, n8n workflow, n8n template, revisión de renta, 600 observaciones, csv datos, notion worksheet, presupuesto csv, alertas 10 %, kit manual

## Preguntas y respuestas del comprador (es)

### ¿El paquete obtiene anuncios en vivo de Zumper o datos de renta?

No. Es un kit manual de revisión de cambios en n8n para tus propias exportaciones autorizadas de renta mensual. No se incluye fuente en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Las cuatro observaciones integradas se ejecutan sin credenciales y la muestra de 600 filas es sintética.

### ¿Qué incluye el kit de 99 USD?

El ZIP START-HERE contiene un flujo inactivo de n8n (review_workflow.json), 600 observaciones sintéticas de renta mensual (observations.csv), un CSV esperado con dos alertas de ejemplo (+20 % y -25 %), una hoja de revisión (review_queue.csv) para hojas de cálculo o Notion, una calculadora de tiempo (time_budget.csv) y una guía de configuración (START_HERE.md). El archivo original permanece disponible como referencia con ajustes de flujo vacíos.

### ¿Cómo marca el flujo los cambios de renta?

Compara lecturas consecutivas por ID y unidad y marca cambios del 10 % o más en cualquier dirección. En el ejemplo integrado, Harbor studio 1 empieza en 1.800 USD, sube a 2.160 (+20 %), se mantiene sin cambios y luego baja a 1.620 (-25 %). La lectura sin cambios no genera alerta y una sola observación no tiene comparación. Las lecturas contradictorias en un mismo momento detienen la ejecución. En todo observations.csv, 300 de las 600 lecturas sintéticas generan alertas. El límite del 10 % incluye ambos extremos; edita minimumPercent en Flag material changes para cambiarlo.

### ¿Puedo usar mi propia exportación de renta mensual?

Sí. Conecta un lector CSV y asigna tu propia exportación autorizada a las mismas columnas: mantén id estable entre revisiones, entity_name descriptivo, monthly_rent positivo y numérico, unit consistente (USD) y captured_at como marca de tiempo ISO con zona horaria. Convierte primero los importes a la misma unidad. Compara la misma unidad y duración de contrato, y separa la renta publicada de las concesiones por mudanza. Usa las 600 observaciones sintéticas para confirmar la importación y el mapeo de campos antes de tus propios datos.

### ¿Cuánto cuesta el paquete y dónde lo compro?

El paquete cuesta 99 USD pago único en USD en Gumroad. Gumroad gestiona el pago y la entrega digital como comerciante registrado. Después de la compra, abre primero el ZIP START-HERE, importa review_workflow.json en n8n y ejecútalo manualmente sin credenciales.
