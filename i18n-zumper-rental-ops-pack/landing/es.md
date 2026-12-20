# Zumper Rental Ops Pack: revisión de cambios de alquiler en n8n, 600 observaciones y guía de configuración | 99 USD

> Kit manual de revisión de cambios en n8n: flujo inactivo, 600 observaciones sintéticas de renta mensual, dos alertas esperadas, hoja de revisión, calculadora de tiempo y guía de configuración. 99 USD pago único.

- **Título meta:** Zumper Rental Ops Pack (revisión de cambios de alquiler en n8n + CSV de 600 filas) | 99 USD
- **Descripción meta:** Kit manual de revisión de cambios en n8n: flujo inactivo, 600 observaciones sintéticas de renta mensual, dos alertas esperadas, hoja de revisión, calculadora de tiempo y guía de configuración. 99 USD pago único.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ko.md)
- **Precio:** 99 USD (pago único)
- **URL del producto:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Borrador de ficha de tienda:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/store-listings/es.md
- **Referencia para LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/es.txt

Un kit manual para administradores de propiedades y equipos de alquiler: importa el flujo inactivo de n8n, compara lecturas consecutivas de renta mensual por ID y unidad, marca cambios del 10 % o más y revísalos en hojas de cálculo o Notion. La muestra de 600 filas es sintética. Usa tu propia exportación autorizada para revisiones reales.

**99 USD pago único en Gumroad. Las cuatro observaciones integradas se ejecutan sin credenciales ni inicio de sesión de Zumper. No se incluye fuente en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets.**

## Qué hace el kit

Este kit manual revisa cambios de renta mensual exportados. El flujo inactivo de n8n compara lecturas consecutivas por ID y unidad y marca cambios del 10 % o más en cualquier dirección. El ZIP START-HERE incluye una muestra sintética de 600 filas, dos alertas esperadas, una hoja de revisión, una calculadora de tiempo y una guía de configuración. Para exportaciones reales conectas tu propio lector CSV y asignas tus campos.

### Archivos del ZIP START-HERE

- Flujo inactivo de n8n que compara lecturas consecutivas de renta mensual por ID y unidad y marca cambios del 10 % o más en cualquier dirección
- observations.csv con 600 observaciones sintéticas de renta mensual y expected.csv con dos alertas de ejemplo (+20 % y -25 %)
- Hoja de revisión (review_queue.csv) para clasificar en hojas de cálculo o Notion
- Calculadora de presupuesto de tiempo (time_budget.csv) con fórmula funcional para horas ahorradas y ahorro neto mensual
- Guía de configuración (START_HERE.md) para importación, mapeo de campos y límites; el archivo original permanece en el ZIP como referencia
- El archivo original permanece disponible como referencia; su flujo tiene ajustes vacíos y usas la nueva guía y el nuevo flujo

## Ejemplo resuelto: Harbor studio 1

Harbor studio 1 empieza en 1.800 USD, sube a 2.160 (+20 %), se mantiene sin cambios y luego baja a 1.620 (-25 %). Las cuatro observaciones integradas producen esas dos alertas, y el CSV esperado enumera las mismas dos para comparar.

Usa los archivos CSV incluidos con la muestra sintética de 600 filas para confirmar la importación y el mapeo de campos. Para trabajo real, usa tu propia exportación autorizada, compara la misma unidad y duración de contrato, y separa la renta publicada de las concesiones por mudanza.

## Configurar el flujo

### Abre el ZIP START-HERE e importa el flujo

Abre primero el ZIP START-HERE y lee START_HERE.md. Importa el review_workflow.json inactivo en n8n y ejecútalo manualmente. Las cuatro observaciones integradas se ejecutan sin credenciales, sin inicio de sesión de Zumper y sin llamada de red.

### Compara las dos alertas integradas

Ejecuta el flujo y compara los dos elementos de salida con expected.csv: +20 % y -25 % para Harbor studio 1. La lectura sin cambios no genera alerta, y el umbral incluye 10 % en cualquier dirección.

### Prueba las 600 observaciones sintéticas

Sustituye la muestra integrada por un lector CSV que devuelva un elemento por fila desde observations.csv. Las 600 observaciones son sintéticas y la regla del 10 % marca 300 de ellas; usa el archivo para confirmar la importación y el mapeo de campos antes de tus propios datos.

### Asigna tu propia exportación

Conecta un lector CSV y asigna tu propia exportación autorizada a las mismas columnas: mantén id estable entre revisiones, entity_name descriptivo, monthly_rent positivo y numérico, unit consistente (USD) y captured_at como marca de tiempo ISO con zona horaria. Convierte primero los importes a la misma unidad. Una sola observación no tiene comparación, y las lecturas contradictorias en un mismo momento detienen la ejecución. Compara la misma unidad y duración de contrato, y separa la renta publicada de las concesiones por mudanza.

### Clasifica con la hoja y el presupuesto de tiempo

Usa review_queue.csv en hojas de cálculo o Notion, agrupa por estado y filtra por cambios sin revisar. Registra la revisión de origen, el revisor y la decisión antes de actuar. Importa time_budget.csv con las fórmulas activadas y sustituye B2 a B5 por cifras medidas; con 120 revisiones, 5 minutos ahorrados en cada una, 30 USD por hora y 50 USD de gastos, el neto es 250 USD. El flujo no escribe en hojas de cálculo.

## Límites y alcance

- No se incluye fuente en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets.
- El kit revisa tus propias exportaciones autorizadas de renta mensual. No obtiene anuncios de Zumper ni de otros portales, no llama a una API de datos y no lee bases de datos.
- Las cuatro observaciones integradas se ejecutan sin credenciales. Para tus datos, conecta un lector CSV y asigna tus campos.
- El archivo original permanece en el ZIP como referencia y su flujo tiene ajustes vacíos. Usa la nueva guía y el nuevo flujo.
- Kit independiente, no afiliado ni respaldado por Zumper. Creado con ayuda de IA.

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

## Consigue el kit

99 USD pago único en Gumroad por el ZIP START-HERE: flujo inactivo de n8n, 600 observaciones sintéticas, alertas esperadas, hoja de revisión, calculadora de tiempo y guía de configuración. Gumroad gestiona el pago y la entrega digital como comerciante registrado.

- **Comprar en Gumroad (99 USD pago único):** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Etiquetas de búsqueda:** zumper n8n, cambio de alquiler, renta mensual, n8n workflow, n8n template, revisión de renta, 600 observaciones, csv datos, notion worksheet, presupuesto csv, alertas 10 %, kit manual
- **Referencia para LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/es.txt
- **CLI inicial gratuita con licencia MIT:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- JSON-LD: https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/jsonld/es.json

Precios y datos del paquete comprobados el 2026-12-20 en la ficha de Gumroad https://benthepythondev.gumroad.com/l/qulzg y en el ZIP START-HERE entregado. Las copias localizadas para de, es, fr, pt-BR, ja y ko se generan desde i18n-zumper-rental-ops-pack/locales.json y i18n-zumper-rental-ops-pack/store-listings.json con scripts/build_zumper_rental_ops_i18n.py.
