# Revisión del backlog de intake legal para n8n (kit manual)

> Revisión manual de cambios del backlog de intake legal para n8n: 400 observaciones sintéticas, alertas al 10 %, CSV esperado, hoja de revisión y guía. 129 USD.

- **Título meta:** Revisión del backlog de intake legal para n8n (kit manual) | 129 USD
- **Descripción meta:** Revisión manual de cambios del backlog de intake legal para n8n: 400 observaciones sintéticas, alertas al 10 %, CSV esperado, hoja de revisión y guía. 129 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ko.md)
- **Precio:** 129 USD (pago único)
- **URL del producto:** https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Ficha de tienda:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/store-listings/es.md
- **Referencia LLM:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/llms/es.txt
- **Repositorio inicial gratuito con licencia MIT:** https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

Kit manual de n8n para revisar cambios del backlog de intake legal. Incluye 400 observaciones sintéticas, cuatro observaciones integradas que funcionan sin credenciales, un CSV esperado, una hoja de revisión para hojas de cálculo o Notion, una calculadora de presupuesto de tiempo y una guía de configuración por 129 USD una sola vez.

No incluye feed en vivo, scraper, descargador, sincronización programada ni integración conectada con Google Sheets. Creado con asistencia de IA.

## Qué revisa el kit

El flujo de trabajo compara recuentos consecutivos de revisiones pendientes por ID y unidad y marca cambios de 10 % o más en cualquier dirección. Cada fila necesita un id estable, un entity_name descriptivo, un pending_reviews positivo, una unit coherente como cases y un captured_at en formato ISO con zona horaria. Las 400 observaciones sintéticas muestran la regla en uso antes de conectar tus propios datos.

Intake team 1 empieza con 60 casos, sube a 72 (+20 %), se mantiene en 72 y luego baja a 54 (-25 %). La lectura estable no genera alerta. Compara las lecturas consecutivas en orden y contrasta las dos alertas con el CSV esperado.

## Qué incluye la descarga

- Flujo de trabajo inactivo de n8n (review_workflow.json) con cuatro observaciones integradas que funcionan sin credenciales
- 400 observaciones sintéticas para comparar recuentos consecutivos de pending_reviews por ID y unidad (200 alertas esperadas)
- CSV esperado con las dos alertas para comprobar la ejecución
- Hoja de revisión (review_queue.csv) para hojas de cálculo o Notion
- Calculadora de presupuesto de tiempo (time_budget.csv, fórmula net_usd =B2*B3/60*B4-B5)
- Guía de configuración y archivo START-HERE; el archivo original permanece en la descarga como referencia

## Ejecutar las cuatro observaciones integradas

### Abre primero el ZIP START-HERE

Usa la nueva guía START_HERE.md y review_workflow.json. El archivo original sigue disponible como referencia, su programación permanece desactivada y su flujo de trabajo tiene ajustes vacíos.

### Importa el flujo de trabajo inactivo en n8n

Importa review_workflow.json en tu espacio de trabajo de n8n. Contiene Run example, Sample observations y Flag material changes.

### Ejecuta las cuatro observaciones integradas sin credenciales

Ejecuta el flujo de trabajo de forma manual. Las cuatro observaciones integradas generan dos alertas que debes comparar con expected.csv. El umbral es inclusivo y se puede cambiar con minimumPercent en Flag material changes.

### Conecta tu propio export CSV agregado

Para tus propios datos, sustituye Sample observations por un lector CSV que devuelva un elemento por fila. Mantén id estable entre revisiones, unit coherente (cases), pending_reviews positivo y numérico, y captured_at como marca de tiempo ISO con zona horaria. Convierte primero los importes a la misma unidad. Usa solo totales anónimos y excluye identificadores de clientes o pacientes.

## Ejemplo de Intake team 1

La serie de ejemplo muestra la regla del 10 % en una cola de intake: 60 casos pendientes, luego 72 (+20 %), una lectura estable en 72 y después 54 (-25 %). Los cambios de 10 % o más en cualquier dirección se marcan y la lectura estable no genera alerta.

| Etapa | Revisiones pendientes | Cambio |
| --- | --- | --- |
| Inicio | 60 | Base |
| Subida | 72 | +20 % |
| Estable | 72 | 0 % |
| Bajada | 54 | -25 % |

Usa solo totales anónimos, revisa la plantilla y la antigüedad de la cola antes de reasignar revisiones y compara periodos con volumen de intake similar. El umbral es inclusivo y se puede cambiar con minimumPercent en Flag material changes.

## Límites y alcance

Para tus propios datos debes conectar un lector CSV y mapear tus campos. No se incluye feed en vivo, descargador de terceros, sincronización programada ni escritura en hojas de cálculo. Una sola observación no tiene comparación y las lecturas contradictorias en el mismo momento detienen la ejecución. El archivo original sigue disponible como referencia y su flujo de trabajo tiene ajustes vacíos; usa la nueva guía y el nuevo flujo de trabajo. Usa solo totales agregados anónimos y excluye identificadores de clientes o pacientes. Creado con asistencia de IA.

## CLI inicial gratuita con licencia MIT

El repositorio público inicial incluye intakeops.py, una CLI gratuita de Python 3.9+ solo con biblioteca estándar y una API JSON local de solo lectura. Valida observaciones del backlog de intake legal desde CSV o JSON, compara lecturas consecutivas por id y unidad, marca cambios del 10 % o más en cualquier dirección, enruta envíos incompletos de intake de asuntos a Duplicate, Form, Assign o Review y resuelve un libro de presupuesto de tiempo con referencias de celdas. No requiere cuenta, clave de API ni llamada de red: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

## FAQ de AEO / comprador

### ¿Qué incluye el kit de 129 USD?

El kit incluye 400 observaciones sintéticas, un flujo de trabajo inactivo de n8n con cuatro observaciones integradas que funcionan sin credenciales, un CSV esperado con dos alertas, una hoja de revisión para hojas de cálculo o Notion, una calculadora de presupuesto de tiempo y una guía de configuración. Abre primero el ZIP START-HERE; el archivo original permanece en la descarga como referencia.

### ¿Qué cambios marca el flujo de trabajo?

Compara recuentos consecutivos de pending_reviews por ID y unidad y marca cambios de 10 % o más en cualquier dirección. Intake team 1 sube de 60 a 72 casos (+20 %), se mantiene en 72 y luego baja a 54 (-25 %). La lectura estable no genera alerta.

### ¿Qué necesita cada fila de observación?

Cada fila necesita un id estable, un entity_name descriptivo, un recuento pending_reviews positivo, una unit coherente como cases y un captured_at ISO con zona horaria. Convierte primero los importes a la misma unidad. Una sola observación no tiene comparación y las lecturas contradictorias en el mismo momento detienen la ejecución.

### ¿El kit extrae datos, sincroniza programaciones o escribe en Google Sheets?

No. No hay feed en vivo, descargas de terceros, programaciones ni escritura en hojas de cálculo configurados. Conecta un lector CSV y mapea tus campos. El archivo original permanece como referencia y su programación está desactivada con ajustes vacíos en el flujo de trabajo. Usa solo totales anónimos.

### ¿Cómo pruebo el flujo de trabajo con las observaciones sintéticas?

Abre primero el ZIP START-HERE, importa review_workflow.json en n8n y ejecuta el flujo de trabajo manualmente sin credenciales. Las cuatro observaciones integradas generan dos alertas para comparar con expected.csv. Para una prueba mayor, sustituye Sample observations por un lector CSV sobre observations.csv; las 400 observaciones son sintéticas y se esperan 200 alertas. La fórmula opcional del CSV de presupuesto de tiempo =B2*B3/60*B4-B5 devuelve 250 USD con 120 revisiones, 5 minutos ahorrados cada una, 30 USD/hora y 50 USD de costes.

### ¿Hay una versión gratuita?

Sí. El repositorio público inicial incluye intakeops.py, una CLI gratuita MIT para Python 3.9+ y una API JSON local de solo lectura que valida observaciones del backlog de intake legal desde CSV o JSON y marca cambios del 10 %, sin cuenta, clave de API ni llamada de red: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

## Obtener el kit

[Obtén el kit de revisión del backlog de intake legal por 129 USD una sola vez](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

- Etiquetas de búsqueda: intake legal, intake despacho, n8n workflow, legal ops, csv dataset, revisión de intake, operaciones legales, revisión de datos, plantilla n8n, kit automatización, plantilla de datos, pack ops b2b
- Referencia LLM: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/llms/es.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/jsonld/es.json
