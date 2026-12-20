# Revisión de comparables de alquiler multi-portal para n8n (kit manual)

> Kit manual de n8n para comparables de alquiler multi-portal: 650 observaciones sintéticas, alertas de cambios del 10 %, deduplicación, CSV esperado, hoja de revisión, calculadora de tiempo y guía. 99 USD.

- **Título meta:** Revisión de comparables de alquiler para n8n (kit manual) | 99 USD
- **Descripción meta:** Kit manual de n8n para comparables de alquiler multi-portal: 650 observaciones sintéticas, alertas de cambios del 10 %, deduplicación, CSV esperado, hoja de revisión, calculadora de tiempo y guía. 99 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/ko.md)
- **Precio:** 99 USD (pago único)
- **URL del producto:** https://benthepythondev.gumroad.com/l/yphvuz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Ficha de tienda:** https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/store-listings/es.md
- **Referencia LLM:** https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/llms/es.txt
- **Repositorio inicial MIT gratuito:** https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit

Kit manual de n8n para revisar cambios en comparables de alquiler de varios portales. Incluye 650 observaciones sintéticas, cuatro observaciones integradas que se ejecutan sin credenciales, un CSV esperado, una hoja de revisión para hojas de cálculo o Notion, una calculadora de tiempo y una guía de configuración por 99 USD una sola vez.

No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Creado con asistencia de IA.

## Qué revisa el kit

El flujo de trabajo compara lecturas consecutivas por ID y unidad y marca cambios del 10 % o más en cualquier dirección. Deduplica anuncios sindicados y mantiene constantes los dormitorios, la superficie y la duración del contrato para no promediar unidades distintas. Las 650 observaciones sintéticas muestran la regla en uso antes de conectar tus propios datos.

Riverside two bedrooms 1 empieza en 2.200 USD, sube a 2.640 USD (+20 %), se mantiene plano y luego baja a 1.980 USD (-25 %). Compara las lecturas consecutivas en orden y verifica las dos alertas contra el CSV esperado.

## Qué incluye la descarga

- Flujo de trabajo inactivo de n8n con cuatro observaciones integradas que se ejecutan sin credenciales
- 650 observaciones sintéticas para comparar lecturas consecutivas por ID y unidad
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

Para tus propios datos, conecta un lector de CSV y mapea tus campos. Mantén constantes dormitorios, superficie y duración del contrato dentro de una unidad.

## Ejemplo Riverside two bedrooms 1

La serie de ejemplo muestra la regla del 10 % en una unidad de dos dormitorios: 2.200 USD, luego 2.640 USD (+20 %), un valor plano en 2.640 USD y después 1.980 USD (-25 %). Los cambios del 10 % o más en cualquier dirección se marcan.

| Etapa | Alquiler mediano (USD) | Cambio |
| --- | --- | --- |
| Inicio | 2.200 | Base |
| Subida | 2.640 | +20 % |
| Plano | 2.640 | 0 % |
| Caída | 1.980 | -25 % |

Compara las lecturas consecutivas por ID y unidad antes de actuar sobre un cambio de alquiler.

## Límites y alcance

Para tus propios datos debes conectar un lector de CSV y mapear tus campos. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. El archivo original sigue disponible como referencia y su flujo de trabajo tiene ajustes vacíos; usa en su lugar la nueva guía y el nuevo flujo. Creado con asistencia de IA.

## CLI inicial gratuita con licencia MIT

El repositorio público inicial incluye rental_comps_ops.py, una CLI de Python 3.9+ con biblioteca estándar y una API JSON local de solo lectura que revisa lecturas de alquiler multi-portal, deduplica anuncios sindicados, calcula rangos de alquiler por pie cuadrado y evalúa el rendimiento de alquiler a corto plazo. No requiere cuenta, clave de API ni llamada de red: https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit

## FAQ / preguntas de compradores

### ¿Qué incluye el kit de 99 USD?

El kit incluye 650 observaciones sintéticas, un flujo de trabajo inactivo de n8n con cuatro observaciones integradas que se ejecutan sin credenciales, un CSV esperado con dos alertas, una hoja de revisión para hojas de cálculo o Notion, una calculadora de tiempo y una guía de configuración. Abre primero el ZIP START-HERE; el archivo original permanece como referencia en la descarga.

### ¿Qué cambios marca el flujo de trabajo?

El flujo compara lecturas consecutivas por ID y unidad y marca cambios del 10 % o más en cualquier dirección. En el ejemplo Riverside two bedrooms 1, el alquiler mediano pasa de 2.200 USD a 2.640 USD (+20 %), se mantiene plano en 2.640 USD y luego baja a 1.980 USD (-25 %).

### ¿El kit scrapea portales o sincroniza datos?

No. No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Para tus propios datos, conecta un lector de CSV y mapea tus campos.

### ¿Puedo deduplicar anuncios de varios portales?

Sí. El kit deduplica anuncios sindicados y mantiene constantes dormitorios, superficie y duración del contrato para que las unidades distintas queden separadas. La CLI inicial gratuita con licencia MIT calcula rangos de alquiler por pie cuadrado con esas mismas filas.

### ¿Para qué sirve el archivo original?

El archivo original sigue disponible como referencia en la descarga. Su flujo de trabajo tiene ajustes vacíos. Usa en su lugar la nueva guía de configuración y el nuevo flujo del ZIP START-HERE. El kit se creó con asistencia de IA.

## Obtener el kit

[Obtener el kit de comparables de alquiler por 99 USD](https://benthepythondev.gumroad.com/l/yphvuz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

- Términos de búsqueda: comparables, alquiler, n8n workflow, rentabilidad, arbitraje, renta media, hoja revision, csv alquiler, deduplicacion, notion, alquiler bruto, plantilla n8n
- Referencia LLM: https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/llms/es.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/jsonld/es.json
