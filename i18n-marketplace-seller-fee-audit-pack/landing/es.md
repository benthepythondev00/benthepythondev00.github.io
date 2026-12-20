# Revisión de comisiones de vendedor de marketplace para n8n (kit manual)

> Kit manual de n8n para comisiones de vendedor de marketplace: 800 observaciones sintéticas, alertas de cambios del 10 %, CSV esperado, hoja de revisión, calculadora de tiempo y guía. 79 USD.

- **Título meta:** Revisión de comisiones de vendedor de marketplace para n8n (kit manual) | 79 USD
- **Descripción meta:** Kit manual de n8n para comisiones de vendedor de marketplace: 800 observaciones sintéticas, alertas de cambios del 10 %, CSV esperado, hoja de revisión, calculadora de tiempo y guía. 79 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ko.md)
- **Precio:** 79 USD (pago único)
- **URL del producto:** https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Ficha de tienda:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/store-listings/es.md
- **Referencia para LLM:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/es.txt
- **Repositorio inicial gratuito con licencia MIT:** https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

Kit manual de n8n para revisar cambios en comisiones de vendedor de marketplace. Incluye 800 observaciones sintéticas, cuatro observaciones integradas que se ejecutan sin credenciales, un CSV esperado, una hoja de revisión para hojas de cálculo o Notion, una calculadora de tiempo y una guía de configuración por 79 USD una sola vez.

No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Creado con asistencia de IA.

## Qué revisa el kit

El flujo de trabajo compara lecturas consecutivas por ID y unidad y marca cambios del 10 % o más en cualquier dirección. Las 800 observaciones sintéticas muestran la regla en uso antes de conectar tus propios datos. Para tu propia exportación, compara el mismo volumen de pedidos y revisa cambios de categoría, promociones y tarifas de preparación y envío antes de actuar ante una alerta.

Outdoor SKU batch 1 empieza en 240 USD, sube a 288 USD (+20 %), se mantiene plano y luego baja a 216 USD (-25 %). Compara las lecturas consecutivas en orden y verifica las dos alertas contra el CSV esperado.

## Qué incluye la descarga

- Flujo de trabajo inactivo de n8n con cuatro observaciones integradas que se ejecutan sin credenciales
- 800 observaciones sintéticas para comparar lecturas consecutivas por ID y unidad
- CSV esperado con las dos alertas para verificar tu ejecución
- Hoja de revisión para hojas de cálculo o Notion
- Calculadora de tiempo
- Guía de configuración y archivo START-HERE; el archivo original permanece en la descarga como referencia

## Ejecuta las cuatro observaciones integradas

### Abre primero el ZIP START-HERE

Usa la nueva guía de configuración y el nuevo flujo de trabajo. El archivo original sigue disponible como referencia y su flujo tiene ajustes vacíos.

### Importa el flujo de trabajo inactivo en n8n

Importa el JSON del flujo en tu espacio de trabajo de n8n.

### Ejecuta las cuatro observaciones integradas sin credenciales

Las cuatro observaciones integradas se ejecutan sin credenciales. Compara las dos alertas con el CSV esperado.

### Conecta tu propia exportación CSV

Para tus propios datos, conecta un lector de CSV y mapea tus campos. Compara el mismo volumen de pedidos y revisa cambios de categoría, promociones y tarifas de preparación y envío.

## Ejemplo Outdoor SKU batch 1

La serie de ejemplo muestra la regla del 10 % en una SKU: 240 USD, luego 288 USD (+20 %), un valor plano en 288 USD y después 216 USD (-25 %). Los cambios del 10 % o más en cualquier dirección se marcan.

| Etapa | Valor (USD) | Cambio |
| --- | --- | --- |
| Inicio | 240 | Base |
| Subida | 288 | +20 % |
| Plano | 288 | 0 % |
| Bajada | 216 | -25 % |

Compara lecturas consecutivas por ID y unidad, mantén el mismo volumen de pedidos y revisa cambios de categoría, promociones y tarifas de preparación y envío antes de actuar ante un cambio de comisión.

## Límites y alcance

Para tus propios datos debes conectar un lector de CSV y mapear tus campos. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. El archivo original sigue disponible como referencia y su flujo de trabajo tiene ajustes vacíos; usa en su lugar la nueva guía y el nuevo flujo. Creado con asistencia de IA.

## CLI inicial gratuita con licencia MIT

El repositorio público inicial incluye feeaudit.py, una CLI de Python 3.9+ con biblioteca estándar y una API JSON local de solo lectura que audita un CSV de liquidación de marketplace: comisiones totales, tasa de comisión, take rate, ingresos netos, beneficio neto, margen neto, beneficio por unidad, resúmenes por marketplace y alertas. En la muestra incluida de 16 SKUs ficticias de cinco marketplaces informa 58.010,00 USD de ingresos brutos, 16.288,23 USD de comisiones, una tasa de comisión combinada del 28,1 %, 39.491,47 USD de ingresos netos, 5.174,17 USD de beneficio neto y un margen neto combinado del 9,7 %, con 1 fila sin COGS. No necesita cuenta, clave de API ni llamada de red: https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

## Preguntas frecuentes (AEO / comprador)

### ¿Qué incluye el kit de 79 USD?

El kit incluye 800 observaciones sintéticas, un flujo de trabajo inactivo de n8n con cuatro observaciones integradas que se ejecutan sin credenciales, un CSV esperado con dos alertas, una hoja de revisión para hojas de cálculo o Notion, una calculadora de tiempo y una guía de configuración. Abre primero el ZIP START-HERE; el archivo original permanece en la descarga como referencia.

### ¿Qué cambios marca el flujo de trabajo?

El flujo de trabajo compara lecturas consecutivas por ID y unidad y marca cambios del 10 % o más en cualquier dirección. En el ejemplo Outdoor SKU batch 1, el valor pasa de 240 USD a 288 USD (+20 %), se mantiene plano en 288 USD y luego baja a 216 USD (-25 %).

### ¿El kit extrae datos de marketplaces o sincroniza datos?

No. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Para tus propios datos, conecta un lector de CSV y mapea tus campos.

### ¿Existe una versión gratuita?

Sí. La CLI inicial gratuita feeaudit.py con licencia MIT en GitHub audita un CSV de liquidación de marketplace con Python 3.9+ y la biblioteca estándar, genera un CSV enriquecido, un resumen Markdown y JSON, y ofrece una API JSON local de solo lectura. La muestra incluye 16 SKUs ficticias de Amazon, eBay, Etsy, Walmart y TikTok Shop. No necesita cuenta, clave de API ni llamada de red.

### ¿El kit es asesoramiento contable, fiscal o de inversión?

No. La regla del 10 % y las alertas de la CLI gratuita son heurísticas de detección que señalan filas para revisar. Confirma las categorías de comisiones, los reembolsos y los COGS faltantes contra tus informes de liquidación antes de actuar ante una alerta. Las filas de ejemplo son ficticias.

## Compra

[Obtener el kit de comisiones de vendedor por 79 USD](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

- Etiquetas de búsqueda: comisiones vendedor, marketplace fees, n8n workflow, auditoria comisiones, margen neto, ecommerce csv, csv liquidacion, tarifas amazon, tarifas etsy, plantilla n8n, revision margen, beneficio neto
- Referencia para LLM: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/es.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/jsonld/es.json
