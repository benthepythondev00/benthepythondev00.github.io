# Expired Domains Ops Pack: separación offline de vencimiento y estado de dominios en n8n

> Triaje offline de candidatos de dominio en n8n: divide 400 filas sintéticas en upcoming_expiry, status_changed y past_expiry_status_unconfirmed. 3 resultados de referencia, blueprint de Notion y calculadora. 59 USD.

- **Título meta:** Expired Domains Ops Pack: separación offline de vencimiento y estado en n8n | 59 USD
- **Descripción meta:** Triaje offline de candidatos de dominio en n8n: divide 400 filas sintéticas en upcoming_expiry, status_changed y past_expiry_status_unconfirmed. 3 resultados de referencia, blueprint de Notion y calculadora. 59 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ko.md)
- **Precio:** 59 USD (pago único)
- **URL del producto:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Ficha de tienda:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/store-listings/es.md
- **Referencia LLM:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/es.txt

Un kit offline para n8n que separa los vencimientos próximos de dominios de los cambios de estado confirmados en el registro. Incluye un flujo de 3 nodos, 400 filas sintéticas, 3 resultados de referencia verificados, un blueprint de Notion y una calculadora de hoja de cálculo por 59 USD una sola vez.

La fecha de vencimiento nunca confirma la disponibilidad para registrar. No se incluye herramienta de consulta WHOIS/RDAP, integración de compra en registradores ni fuente de datos en vivo. Creado con ayuda de IA y verificado en código.

## Qué separa el flujo V2

El flujo de 3 nodos agrupa las instantáneas por dominio, compara el último estado con la instantánea anterior y clasifica cada dominio en upcoming_expiry, status_changed o past_expiry_status_unconfirmed. Los vencimientos en 30 días o menos sin cambio de estado van a upcoming_expiry, un cambio de estado entre instantáneas va a status_changed y una fecha de vencimiento pasada sin cambio de estado confirmado va a past_expiry_status_unconfirmed. Si no se aplica ninguno, el dominio queda en monitored_unchanged.

Cada resultado conserva available_confirmed: false y la nota de que una fecha de vencimiento sola nunca establece la disponibilidad para registrar. La muestra sintética de 400 filas cubre 300 dominios únicos y se divide en 100 de upcoming_expiry, 99 de status_changed y 101 de past_expiry_status_unconfirmed.

## Qué incluye el ZIP V2 de 59 USD

- Flujo de n8n inactivo de 3 nodos expired-domains-ops-pack_workflow_v2.json para Domain Expiry and Status Split
- CSV de muestra sintética de 400 filas expired-domains-ops-pack_sample_400.csv con columnas domain, observed_date, status y expiry_date
- Salida esperada expired-domains-ops-pack_expected_output.json con 3 resultados de referencia verificados
- Blueprint de espacio de trabajo de Notion en NOTION_TEMPLATE.md con 3 vistas de revisión
- Calculadora de hoja de cálculo expired-domains-ops-pack_calculator.csv con fórmulas de horas ahorradas y ahorro neto
- Playbook de configuración y ZIP V2 V2-expired-domains-ops-pack.zip; el archivo original queda adjunto como referencia

## Ejecutar la muestra integrada sin credenciales

### Abre primero el ZIP V2

Usa V2-expired-domains-ops-pack.zip y su playbook de configuración. El archivo original queda adjunto solo como referencia.

### Importa expired-domains-ops-pack_workflow_v2.json en n8n

Deja el flujo inactivo. Usa solo nodos integrados de n8n y no necesita credenciales ni claves de API externas.

### Ejecuta la muestra integrada y revisa 3 resultados

Ejecuta Sample domain registry snapshots y luego Split upcoming expiry vs status changes. Compara la salida con expired-domains-ops-pack_expected_output.json: alpha.example es upcoming_expiry en 6 días, beta.example es status_changed a -9 días y gamma.example es past_expiry_status_unconfirmed a -18 días.

### Sustituye la muestra por tu propia exportación CSV

Asigna a tu exportación autorizada las columnas domain, observed_date, status y expiry_date y prueba primero con el CSV sintético de 400 filas. Después importa la calculadora CSV con evaluación de fórmulas activada y reemplaza C2 a C5 por tus cifras medidas.

## Los 3 resultados de referencia verificados

La muestra integrada tiene 5 filas de 3 dominios y genera estos 3 elementos de salida. Cada resultado mantiene available_confirmed en false.

| Dominio | Estado | Vencimiento | Bucket |
| --- | --- | --- | --- |
| alpha.example | active | 2026-12-25 | upcoming_expiry, 6 días |
| beta.example | pending_delete | 2026-12-10 | status_changed, -9 días |
| gamma.example | active | 2026-12-01 | past_expiry_status_unconfirmed, -18 días |

Una fecha de vencimiento sola nunca establece la disponibilidad para registrar. Verifica la disponibilidad actual en el registrador por separado antes de actuar sobre un dominio.

## Límites y alcance

Todos los dominios y fechas son sintéticos. No se incluye herramienta de consulta WHOIS/RDAP, integración de compra en registradores, fuente en vivo, credenciales ni integración con proveedores. El archivo original queda adjunto como referencia; usa el ZIP V2 y el flujo V2. Creado con ayuda de IA y verificado en código.

## Preguntas frecuentes para compradores y AEO

### ¿Qué incluye el kit V2 de 59 USD?

El ZIP V2 incluye un flujo de n8n inactivo de 3 nodos (expired-domains-ops-pack_workflow_v2.json), 400 filas sintéticas con domain, observed_date, status y expiry_date, una salida JSON esperada con 3 resultados de referencia verificados, un blueprint de Notion con 3 vistas, una calculadora de hoja de cálculo y un playbook de configuración. Abre primero el ZIP V2; el archivo original queda adjunto como referencia.

### ¿Cómo decide el flujo cada bucket?

Agrupa las filas por dominio y ordena las instantáneas por observed_date. Un cambio de estado entre las dos últimas instantáneas pasa a status_changed. Si no, un vencimiento anterior a la fecha observada pasa a past_expiry_status_unconfirmed, un vencimiento en 30 días o menos pasa a upcoming_expiry y los dominios posteriores sin cambios quedan en monitored_unchanged. Cada elemento conserva available_confirmed: false.

### ¿Una fecha de vencimiento significa que el dominio se puede registrar?

No. Una fecha de vencimiento sola nunca establece la disponibilidad para registrar. Cada salida pone available_confirmed en false y añade esa nota. Verifica la disponibilidad en vivo en el registrador por separado; no se incluye herramienta de consulta WHOIS/RDAP ni integración de compra en registradores.

### ¿Cómo ejecuto la muestra integrada sin credenciales?

Abre el ZIP V2, importa expired-domains-ops-pack_workflow_v2.json en n8n y déjalo inactivo. Ejecuta Sample domain registry snapshots y luego Split upcoming expiry vs status changes. Compara los 3 resultados con expired-domains-ops-pack_expected_output.json.

### ¿Cuáles son los límites y hay datos en vivo?

No se incluyen datos en vivo. Todos los dominios y fechas de la muestra son sintéticos; no hay consulta WHOIS/RDAP, integración de compra en registradores, scraper ni sincronización programada. Aporta tu propia exportación autorizada de instantáneas CSV y asigna sus columnas. Creado con ayuda de IA y verificado en código.

## Obtener el kit

[Obtener Expired Domains Ops Pack por 59 USD](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

- Términos de búsqueda: dominios expirados, vencimiento dominio, estado dominio, flujo n8n, plantilla n8n, cartera dominios, seo ops, revisión csv, caída dominios, validación datos, notion blueprint, flujo offline
- Referencia LLM: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/es.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/jsonld/es.json
