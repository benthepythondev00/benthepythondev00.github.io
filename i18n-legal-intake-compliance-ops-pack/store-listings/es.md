# Revisión del backlog de intake legal para n8n (kit manual): 400 observaciones y alertas al 10 % (es)

- **Locale:** `es` (Español)
- **URL del producto:** https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Precio:** 129 USD (pago único)
- **URL de documentación localizada:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/es.md
- **Repositorio inicial gratuito con licencia MIT:** https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack
- **Título meta:** Revisión del backlog de intake legal para n8n (kit manual) | 129 USD
- **Descripción meta:** Revisión manual de cambios del backlog de intake legal para n8n: 400 observaciones sintéticas, alertas al 10 %, CSV esperado, hoja de revisión y guía. 129 USD.

## Subtítulo

Kit manual de n8n para revisar cambios del backlog de intake legal con 400 observaciones sintéticas, cuatro observaciones integradas sin credenciales, un CSV esperado, una hoja de revisión, una calculadora de presupuesto de tiempo y una guía de configuración.

## Descripción de la ficha de tienda

Kit manual para revisar el backlog de intake legal en n8n. Incluye 400 observaciones sintéticas, un flujo de trabajo inactivo de revisión de cambios, un CSV esperado, una hoja de revisión para hojas de cálculo o Notion, una calculadora de presupuesto de tiempo y una guía de configuración. Tú aportas tus propios totales agregados.

### Incluido en la descarga por 129 USD

- Flujo de trabajo inactivo de n8n (review_workflow.json) con cuatro observaciones integradas que funcionan sin credenciales
- 400 observaciones sintéticas para comparar recuentos consecutivos de pending_reviews por ID y unidad (200 alertas esperadas)
- CSV esperado con las dos alertas para comprobar la ejecución
- Hoja de revisión (review_queue.csv) para hojas de cálculo o Notion
- Calculadora de presupuesto de tiempo (time_budget.csv, fórmula net_usd =B2*B3/60*B4-B5)
- Guía de configuración y archivo START-HERE; el archivo original permanece en la descarga como referencia

### Límites y alcance

Para tus propios datos debes conectar un lector CSV y mapear tus campos. No se incluye feed en vivo, descargador de terceros, sincronización programada ni escritura en hojas de cálculo. Una sola observación no tiene comparación y las lecturas contradictorias en el mismo momento detienen la ejecución. El archivo original sigue disponible como referencia y su flujo de trabajo tiene ajustes vacíos; usa la nueva guía y el nuevo flujo de trabajo. Usa solo totales agregados anónimos y excluye identificadores de clientes o pacientes. Creado con asistencia de IA.

## Obtener el kit

[Obtén el kit de revisión del backlog de intake legal por 129 USD una sola vez](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es)

## Etiquetas de búsqueda

intake legal, intake despacho, n8n workflow, legal ops, csv dataset, revisión de intake, operaciones legales, revisión de datos, plantilla n8n, kit automatización, plantilla de datos, pack ops b2b

## FAQ de AEO / comprador (es)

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
