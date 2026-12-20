# Craigslist Real Estate Ops Pack: revisión de anuncios de alquiler en n8n, 600 observaciones y guía de configuración | 99 USD

> Kit manual de revisión de cambios en n8n: workflow inactivo, 600 observaciones sintéticas de renta mensual en anuncios de alquiler de Craigslist, dos alertas esperadas, hoja de trabajo, calculadora de presupuesto de tiempo y guía de configuración. 99 USD pago único.

- **Título meta:** Craigslist Real Estate Ops Pack (revisión de renta en n8n + CSV de 600 filas) | 99 USD
- **Descripción meta:** Kit manual de revisión de cambios en n8n: workflow inactivo, 600 observaciones sintéticas de renta mensual en anuncios de alquiler de Craigslist, dos alertas esperadas, hoja de trabajo, calculadora de presupuesto de tiempo y guía de configuración. 99 USD pago único.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ko.md)
- **Precio:** 99 USD (pago único)
- **URL del producto:** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Borrador de listado de tienda:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/store-listings/es.md
- **Referencia para LLM:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/es.txt

Un kit manual para operadores de renta, gestores de propiedades y analistas inmobiliarios: importa el workflow inactivo de n8n, compara lecturas consecutivas de renta mensual por ID de anuncio y unidad, marca cambios del 10% o más y revísalos en hojas de cálculo o Notion. La muestra de 600 filas es sintética. Usa tu propia exportación autorizada para revisiones reales.

**99 USD pago único en Gumroad. Las cuatro observaciones integradas se ejecutan sin credenciales ni conexión en vivo con Craigslist. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets.**

## Qué hace el kit

Este kit manual revisa cifras exportadas de renta mensual de anuncios de alquiler de Craigslist. El workflow inactivo de n8n compara lecturas consecutivas por ID de anuncio y unidad y marca cambios del 10% o más en cualquier dirección. El ZIP incluye una muestra sintética de 600 filas, dos alertas esperadas, una hoja de trabajo, una calculadora de presupuesto de tiempo y una guía de configuración. Para exportaciones reales conectas tu propio lector de CSV y mapeas tus campos.

### Archivos del ZIP START-HERE

- Workflow inactivo de n8n que compara lecturas consecutivas de renta mensual en anuncios de alquiler de Craigslist por ID de anuncio y unidad y marca cambios del 10% o más en cualquier dirección
- CSV con 600 observaciones sintéticas de renta en anuncios de alquiler y un CSV esperado con dos alertas de ejemplo (+20% y -25%)
- Hoja de trabajo para clasificar en hojas de cálculo o Notion
- Calculadora de presupuesto de tiempo con fórmula funcional para horas ahorradas y ahorro neto mensual
- Guía de configuración para importación, mapeo de campos y límites; el archivo original queda en el ZIP como referencia
- El archivo original permanece disponible como referencia; su workflow tiene ajustes vacíos y usas la nueva guía y el nuevo workflow

## Ejemplo resuelto: Maple duplex 1

Maple duplex 1 comienza en 1.600 USD, sube a 1.920 (+20%), se mantiene estable y luego baja a 1.440 (-25%). Las cuatro observaciones integradas generan esas dos alertas, y el CSV esperado lista las mismas dos alertas para comparar.

Usa los archivos CSV incluidos con la muestra sintética de 600 filas para confirmar la importación y el mapeo de campos. Para trabajo real usa tus propias exportaciones de anuncios, empareja la misma unidad y plazo de arrendamiento, separa servicios y concesiones de apertura y compara ventanas de tiempo equivalentes.

## Configura el workflow

### Abre el ZIP START-HERE e importa el workflow

Abre primero el ZIP START-HERE y lee la guía de configuración. Importa el workflow inactivo en n8n y ejecútalo manualmente. Las cuatro observaciones integradas se ejecutan sin credenciales, sin conexión en vivo con Craigslist y sin llamada de red.

### Compara las dos alertas integradas

Ejecuta el workflow y compara los dos elementos de salida con el CSV esperado: +20% y -25% para Maple duplex 1. La lectura estable no genera alerta y el umbral es inclusivo en 10% en cualquier dirección.

### Prueba las 600 observaciones sintéticas

Reemplaza la muestra integrada por un lector de CSV que devuelva un elemento por fila de las 600 observaciones sintéticas. Las 600 observaciones son sintéticas; úsalas para confirmar la importación y el mapeo de campos antes de tus propios datos.

### Mapea tu propia exportación de rentas

Conecta un lector de CSV y mapea tus propios campos exportados: mantén estable el ID de anuncio entre revisiones, usa una unidad por anuncio, valores numéricos positivos de renta y una marca de tiempo ISO con zona horaria. Empareja la misma unidad y plazo de arrendamiento, separa servicios y concesiones de apertura y compara ventanas de tiempo equivalentes. Una sola observación no tiene comparación y lecturas en conflicto en un mismo momento detienen la ejecución.

### Clasifica con la hoja de trabajo y el presupuesto de tiempo

Usa la hoja de trabajo en hojas de cálculo o Notion, agrupa por estado y filtra cambios sin revisar. Registra la revisión de origen, el revisor y la decisión antes de actuar. Importa la calculadora de presupuesto de tiempo con las fórmulas activadas y reemplaza sus entradas con cifras medidas de horas ahorradas y ahorro neto mensual. El workflow no escribe hojas de cálculo.

## Límites y alcance

- No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets.
- El kit revisa cifras exportadas de renta mensual de anuncios de alquiler de Craigslist. No scrapea Craigslist, no evita controles de acceso y no contacta a propietarios ni inquilinos.
- Las cuatro observaciones integradas se ejecutan sin credenciales. Para tus propios datos, conecta un lector de CSV y mapea tus campos.
- El archivo original permanece en el ZIP como referencia y su workflow tiene ajustes vacíos. Usa la nueva guía y el nuevo workflow.
- Kit independiente, no afiliado a Craigslist ni respaldado por Craigslist. Creado con asistencia de IA.

## Preguntas y respuestas del comprador (es)

### ¿El paquete scrapea Craigslist en vivo o descarga anuncios?

No. Es un kit manual de revisión de cambios en n8n para tus propias cifras exportadas de renta mensual de anuncios de alquiler de Craigslist. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Las cuatro observaciones integradas se ejecutan sin credenciales y la muestra de 600 filas es sintética.

### ¿Qué incluye el kit de 99 USD?

El ZIP START-HERE contiene un workflow inactivo de n8n, 600 observaciones sintéticas de renta en anuncios de alquiler, un CSV esperado con dos alertas de ejemplo (+20% y -25%), una hoja de trabajo para hojas de cálculo o Notion, una calculadora de presupuesto de tiempo y una guía de configuración. El archivo original permanece disponible como referencia con ajustes de workflow vacíos.

### ¿Cómo marca el workflow los cambios de renta?

Compara lecturas consecutivas por ID de anuncio y unidad y marca cambios del 10% o más en cualquier dirección. En el ejemplo integrado, Maple duplex 1 comienza en 1.600 USD, sube a 1.920 (+20%), se mantiene estable y luego baja a 1.440 (-25%). La lectura estable no genera alerta y una sola observación no tiene comparación. Lecturas en conflicto en un mismo momento detienen la ejecución. El límite del 10% es inclusivo en cualquier dirección; ajusta el umbral para tus propias series.

### ¿Puedo usar mi propia exportación de anuncios de alquiler de Craigslist?

Sí. Conecta un lector de CSV y mapea tus propios campos exportados. Mantén estable el ID de anuncio entre revisiones, usa una unidad por anuncio, valores numéricos positivos de renta y marcas de tiempo ISO con zona horaria. Empareja la misma unidad y plazo de arrendamiento, separa servicios y concesiones de apertura y compara ventanas de tiempo equivalentes. Usa las 600 observaciones sintéticas para confirmar la importación y el mapeo de campos antes de tus propios datos.

### ¿Cuánto cuesta el paquete y dónde lo compro?

El paquete cuesta 99 USD pago único en USD en Gumroad. Gumroad gestiona el pago y la entrega digital como comerciante registrado. Después de la compra, abre primero el ZIP START-HERE, luego importa el workflow inactivo en n8n y ejecútalo manualmente sin credenciales.

## Consigue el kit

99 USD pago único en Gumroad por el ZIP START-HERE: workflow inactivo de n8n, 600 observaciones sintéticas, alertas esperadas, hoja de trabajo, calculadora de presupuesto de tiempo y guía de configuración. Gumroad gestiona el pago y la entrega digital como comerciante registrado.

- **Comprar en Gumroad (99 USD pago único):** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Etiquetas de búsqueda:** craigslist alquiler, revisión de renta, n8n workflow, n8n template, operaciones renta, cambio de renta, 600 observaciones, csv dataset, notion worksheet, presupuesto csv, alertas de renta, kit manual
- **Referencia para LLM:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/es.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/jsonld/es.json

Precios y datos del paquete comprobados el 2026-12-20 contra el anuncio activo de Gumroad https://benthepythondev.gumroad.com/l/vsdwj. La copia localizada para de, es, fr, pt-BR, ja y ko se genera desde i18n-craigslist-real-estate-ops-pack/locales.json y i18n-craigslist-real-estate-ops-pack/store-listings.json con scripts/build_craigslist_real_estate_ops_i18n.py.
