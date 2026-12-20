# Expired Domains Ops Pack: separación offline de vencimiento y estado de dominios en n8n (es)

- **Configuración regional:** `es` (Español)
- **URL del producto:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Precio:** 59 USD (pago único)
- **URL de documentación localizada:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/es.md
- **Título meta:** Expired Domains Ops Pack: separación offline de vencimiento y estado en n8n | 59 USD
- **Descripción meta:** Triaje offline de candidatos de dominio en n8n: divide 400 filas sintéticas en upcoming_expiry, status_changed y past_expiry_status_unconfirmed. 3 resultados de referencia, blueprint de Notion y calculadora. 59 USD.

## Subtítulo

Triaje offline de candidatos de dominio en n8n con un flujo de 3 nodos, 400 filas sintéticas, 3 resultados de referencia verificados, un blueprint de Notion y una calculadora de hoja de cálculo.

## Descripción de la ficha de tienda

Kit offline de triaje de candidatos de dominio para n8n. Incluye un flujo de 3 nodos, 400 filas sintéticas con domain, observed_date, status y expiry_date, 3 resultados de referencia verificados, un blueprint de Notion y una calculadora. Aporta tu propia exportación autorizada de instantáneas.

### Incluido en la descarga de 59 USD

- Flujo de n8n inactivo de 3 nodos expired-domains-ops-pack_workflow_v2.json para Domain Expiry and Status Split
- CSV de muestra sintética de 400 filas expired-domains-ops-pack_sample_400.csv con columnas domain, observed_date, status y expiry_date
- Salida esperada expired-domains-ops-pack_expected_output.json con 3 resultados de referencia verificados
- Blueprint de espacio de trabajo de Notion en NOTION_TEMPLATE.md con 3 vistas de revisión
- Calculadora de hoja de cálculo expired-domains-ops-pack_calculator.csv con fórmulas de horas ahorradas y ahorro neto
- Playbook de configuración y ZIP V2 V2-expired-domains-ops-pack.zip; el archivo original queda adjunto como referencia

### Límites y alcance

Todos los dominios y fechas son sintéticos. No se incluye herramienta de consulta WHOIS/RDAP, integración de compra en registradores, fuente en vivo, credenciales ni integración con proveedores. El archivo original queda adjunto como referencia; usa el ZIP V2 y el flujo V2. Creado con ayuda de IA y verificado en código.

## Obtener el kit

[Obtener Expired Domains Ops Pack por 59 USD](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

## Términos de búsqueda

dominios expirados, vencimiento dominio, estado dominio, flujo n8n, plantilla n8n, cartera dominios, seo ops, revisión csv, caída dominios, validación datos, notion blueprint, flujo offline

## Preguntas frecuentes para compradores y AEO (es)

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
