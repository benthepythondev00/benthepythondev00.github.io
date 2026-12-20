# Operaciones de empleo Arbeitsagentur con un solo comando Python

> CLI de Python con licencia MIT que normaliza exportaciones CSV o JSON de empleo de Arbeitsagentur en un feed sin duplicados, CSV para Google Sheets e informe JSON.

- **Título meta:** Arbeitsagentur Jobs Ops Pack (revisión n8n + CSV de 500 filas) | 99 USD
- **Descripción meta:** Kit manual de revisión de cambios en n8n: flujo inactivo de 3 nodos, 500 observaciones sintéticas, marcas esperadas, hoja de revisión, calculadora de presupuesto de tiempo y guía de configuración. 99 USD pago único.
- **Idiomas:** [English](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/) | [Deutsch](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md)

Una CLI gratuita que toma cualquier exportación de ofertas de Arbeitsagentur, unifica encabezados distintos en un solo esquema, descarta referencias repetidas, señala salarios, fechas, URLs y booleanos inválidos, y genera un CSV listo para Google Sheets más JSON para n8n o webhooks. El comando monitor emite solo vacantes nuevas o modificadas.

Licencia MIT. Python 3.11 o superior. Solo biblioteca estándar, sin claves API ni llamadas externas.

## Qué hace job-ops

job-ops es una herramienta de línea de comandos en Python bajo licencia MIT que convierte exportaciones de ofertas de Arbeitsagentur en registros limpios y sin duplicados. Lee CSV o JSON, asigna alias de columnas comunes a campos canónicos, elimina referencias repetidas, señala salarios, marcas de tiempo, fechas, URLs y booleanos incorrectos, y escribe cinco archivos de salida. El comando `monitor` guarda una huella por identificador en un archivo de estado local y solo emite filas nuevas o modificadas, replicando el patrón `onlyChanges` más `monitorId` de n8n.

### Pensada para alertas repetibles sin ruido

La misma entrada siempre genera archivos idénticos byte por byte, de modo que una exportación diaria puede compararse y cargarse en n8n, Google Sheets o un webhook sin limpieza manual. Ante un identificador repetido gana la primera fila y las siguientes pasan a `duplicates.csv`.

La huella de `monitor` excluye `captured_at` para que una nueva marca de captura no genere falsas alertas. Las vacantes nuevas salen como `new` y las modificadas como `changed`. El archivo de estado se escribe de forma atómica tras guardar las salidas.

### Archivos generados por ejecución

- `jobs.jsonl`: registros normalizados
- `jobs_handoff.json`: carga para webhook o n8n
- `sheets.csv`: listo para Google Sheets
- `duplicates.csv`: filas descartadas y motivo
- `report.json`: conteos y advertencias

## Inicio rápido

### Clonar el repositorio público

Requiere Python 3.11 o superior. No necesita instalar dependencias.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack
```

### Normalizar tu exportación

Indica un archivo CSV o JSON, o `-` para leer de stdin, junto con una carpeta de salida.

```bash
python3 job_ops.py normalize examples/sample_jobs.csv --out out
```

El comando imprime un resumen JSON de una línea y crea los cinco archivos:

```json
{"accepted": 19, "duplicates": 1, "out": "out", "rows_read": 20, "warnings_count": 10}
```

### Revisar el informe y ejecutar monitor o la API local

Abre `out/report.json` y `out/duplicates.csv` para inspeccionar advertencias y filas repetidas. Importa `out/sheets.csv` en Google Sheets, ejecuta `monitor` antes de un flujo n8n para emitir solo cambios, o levanta la API JSON local de solo lectura con `serve`. Añade `--strict` para fallar si existe cualquier advertencia o duplicado.

```bash
python3 job_ops.py audit examples/sample_jobs.csv
python3 job_ops.py monitor examples/sample_jobs.csv \
  --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs
python3 job_ops.py serve examples/sample_jobs.csv --port 8765
python3 job_ops.py payback
```

## Qué produce la ejecución de muestra

El archivo incluido [sample_jobs.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/sample_jobs.csv) contiene 20 filas con conversión de zona horaria a UTC, fechas sin hora, una referencia repetida, un booleano inválido, un salario no numérico, un salario negativo, una URL incorrecta, un timestamp inválido, una fecha de inicio errónea, un código de moneda inválido, un id ausente y un título vacío. La CLI acepta 19 de 20 filas, descarta 1 duplicado y registra 10 advertencias.

- **20** filas leídas
- **19** ofertas aceptadas
- **1** duplicado
- **10** advertencias

### Conteo de advertencias de muestra por código

Un esquema de ejemplo de 5 columnas (`id, entity_name, metric_value, currency, captured_at`) se asigna directamente mediante alias: `id` a `job_id`, `entity_name` a `employer` y `metric_value` a `salary`. Consulta [pack_schema_sample.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/pack_schema_sample.csv); las 5 filas pasan con 0 advertencias.

## Comandos y salidas

| Comando | Qué escribe o devuelve |
| --- | --- |
| `normalize INPUT --out DIR` | `jobs.jsonl`, `jobs_handoff.json`, `sheets.csv`, `duplicates.csv`, `report.json` |
| `audit INPUT` | El mismo informe en JSON sin crear archivos |
| `monitor INPUT --state FILE --out DIR` | `new_jobs.jsonl`, `new_jobs.json`, `new_jobs.csv`, `duplicates.csv`, `report.json` y actualización atómica del estado |
| `serve INPUT --port 8765` | API JSON local de solo lectura en 127.0.0.1: `/health`, `/schema`, `/summary`, `/jobs`, `/jobs/{job_id}` |
| `payback` | Valor mensual del tiempo ahorrado, beneficio mensual, días de retorno y neto del primer año |

Los encabezados de `sheets.csv` son `Job ID, Title, Occupation, Employer, City, Region, Remote, Remote Type, Full Time, Salary, Currency, Published At, Entry Date, URL`. La salida de `monitor` añade la columna `Change Type`.

## Modelo de retorno

`python3 job_ops.py payback` parte de 4 horas ahorradas por semana, 65 USD por hora, 0 USD al mes en SaaS reemplazado y 99 USD de pago único, sobre 52 semanas al año. Son parámetros editables del modelo, no una garantía de ahorro.

| Métrica | Salida por defecto |
| --- | --- |
| Valor mensual del tiempo | 1.126,67 USD |
| Beneficio mensual | 1.126,67 USD |
| Periodo de retorno | 2,67 días |
| Neto del primer año tras el pack | 13.421,04 USD |

Ajusta los supuestos con `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly` y `--pack-price`.

## Qué no hace la CLI gratuita

- No realiza scraping de Bundesagentur für Arbeit ni de portales de empleo, ni envía correos ni llama a APIs de ATS o hojas de cálculo.
- No guarda datos en ningún servicio alojado. Lee archivos locales y solo escribe en `--out` y en el archivo de estado `--state`.
- No sustituye a un flujo de n8n; prepara cargas JSON y CSV limpias y gestiona la detección de cambios entre ejecuciones.
- No incluye el flujo n8n, las 500 observaciones sintéticas, las marcas esperadas, la hoja de revisión, la calculadora de presupuesto de tiempo ni la guía de configuración del pack de pago.

## Preguntas frecuentes

### ¿La CLI job-ops es realmente gratuita?

Sí. La CLI publicada en GitHub tiene licencia MIT y funciona sin cuenta, clave API, límite de uso ni llamadas de red. El Arbeitsagentur Jobs Ops Pack opcional en Gumroad cuesta 99 USD en pago único e incluye un flujo n8n inactivo de 3 nodos para revisar cambios, 500 observaciones sintéticas, marcas esperadas, una hoja de revisión para hojas de cálculo o Notion, una calculadora de presupuesto de tiempo y una guía de configuración.

### ¿Qué formatos de entrada acepta job-ops?

Acepta archivos CSV UTF-8, arreglos JSON de objetos u objetos JSON con una clave rows, jobs, items o data. Los nombres de columna se reconocen sin distinguir mayúsculas, espacios, guiones ni guiones bajos, incluido el esquema de 5 columnas del pack (id, entity_name, metric_value, currency, captured_at).

### ¿Cómo evita job-ops enviar alertas de empleo duplicadas?

El comando monitor guarda una huella por job_id en un archivo de estado local asociado al monitor_id. La huella omite captured_at para que una descarga reciente no dispare cambios falsos. Las ofertas desconocidas salen como new, las modificadas como changed y las iguales se omiten.

### ¿Qué ocurre con las filas que contienen datos inválidos?

La ejecución no se detiene. Los booleanos inválidos pasan a false, una URL inválida se vacía, un salario no numérico queda vacío, un salario negativo se conserva y se marca, las fechas inválidas quedan vacías y las divisas erróneas se conservan con advertencia en report.json junto al número de fila.

### ¿La CLI gratuita hace scraping o envía datos fuera de mi equipo?

No. Solo lee archivos CSV o JSON locales y escribe en la carpeta indicada en --out y el archivo --state. No realiza peticiones externas ni almacena información en servidores.

## Arbeitsagentur Jobs Ops Pack, 99 USD pago único

El pack de pago añade un flujo n8n inactivo de 3 nodos para revisar cambios, 500 observaciones sintéticas de vacantes, marcas esperadas, una hoja de revisión para hojas de cálculo o Notion, una calculadora de presupuesto de tiempo y una guía de configuración. La CLI gratuita sigue libre.

- **Obtener el pack de 99 USD:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=es
- **Leer la guía de compra:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/
- **Repositorio inicial MIT gratuito:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **URL de documentación localizada:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md
- **Descripción de la tienda:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings/es.md

## Archivos del repositorio

- [job_ops.py](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/job_ops.py)
- [README.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/context7.json)
- [LICENSE](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/LICENSE)

Publicado 2026-12-15, localizado 2026-12-20 por benthepythondev. Starter gratuito para Arbeitsagentur Jobs Ops Pack.
