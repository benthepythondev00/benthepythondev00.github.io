# Operações de vagas Arbeitsagentur com um comando Python

> CLI Python sob licença MIT que normaliza exportações CSV ou JSON de vagas da Arbeitsagentur em um feed sem duplicatas, CSV para Google Sheets e relatório JSON.

- **Título meta:** Arbeitsagentur Jobs Ops Pack (revisão n8n + CSV de 500 linhas) | US$ 99
- **Descrição meta:** Kit manual de revisão de mudanças no n8n: fluxo inativo de 3 nós, 500 observações sintéticas, sinalizações esperadas, planilha de revisão, calculadora de orçamento de tempo e guia de configuração. US$ 99 pagamento único.
- **Idiomas:** [English](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/) | [Deutsch](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md)

Uma CLI gratuita que lê exportações de vagas da Arbeitsagentur, mapeia cabeçalhos variados para um único formato, descarta referências duplicadas, sinaliza salários, datas, URLs e booleanos inválidos e gera um CSV pronto para Google Sheets mais JSON para n8n ou webhook. O comando monitor emite apenas vagas novas ou alteradas.

Licença MIT. Python 3.11 ou superior. Apenas biblioteca padrão, sem chave de API e sem chamadas de rede.

## O que o job-ops faz

job-ops é uma ferramenta de linha de comando em Python com licença MIT que transforma exportações de vagas da Arbeitsagentur em registros limpos e sem duplicatas. Ela lê CSV ou JSON, mapeia aliases de colunas para campos canônicos, remove referências repetidas, aponta salários, timestamps, datas, URLs e booleanos inválidos e grava cinco arquivos de saída. O comando `monitor` mantém uma impressão digital por vaga em um arquivo de estado local e emite apenas linhas novas ou alteradas, refletindo o padrão `onlyChanges` e `monitorId` usado no n8n.

### Feito para fluxos de alerta repetíveis

A mesma entrada sempre produz arquivos idênticos byte a byte, permitindo comparar exportações diárias e enviá-las ao n8n, Google Sheets ou webhook sem limpeza manual. Em caso de identificador repetido, vale a primeira linha e as demais vão para `duplicates.csv`.

A impressão digital do monitor ignora `captured_at`, evitando alertas falsos quando o horário de coleta muda. Vagas novas saem como `new` e alteradas como `changed`. O arquivo de estado é gravado de forma atômica após os arquivos de saída.

### Arquivos por execução

- `jobs.jsonl`: registros normalizados
- `jobs_handoff.json`: payload para webhook ou n8n
- `sheets.csv`: pronto para Google Sheets
- `duplicates.csv`: linhas descartadas e motivo
- `report.json`: contagens e avisos

## Início rápido

### Clonar o repositório público

Requer Python 3.11 ou superior. Nenhuma dependência externa precisa ser instalada.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack
```

### Normalizar sua exportação

Passe um arquivo CSV ou JSON, ou `-` para stdin, e defina o diretório de saída.

```bash
python3 job_ops.py normalize examples/sample_jobs.csv --out out
```

O comando imprime um resumo JSON em uma linha e grava os cinco arquivos:

```json
{"accepted": 19, "duplicates": 1, "out": "out", "rows_read": 20, "warnings_count": 10}
```

### Revisar o relatório e rodar monitor ou a API local

Abra `out/report.json` e `out/duplicates.csv` para checar avisos e duplicatas. Importe `out/sheets.csv` no Google Sheets, rode `monitor` antes de um passo no n8n para emitir apenas novidades, ou suba a API JSON local somente leitura com `serve`. Use `--strict` para encerrar com erro caso exista qualquer aviso ou duplicata.

```bash
python3 job_ops.py audit examples/sample_jobs.csv
python3 job_ops.py monitor examples/sample_jobs.csv \
  --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs
python3 job_ops.py serve examples/sample_jobs.csv --port 8765
python3 job_ops.py payback
```

## O que a execução de exemplo produz

O arquivo [sample_jobs.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/sample_jobs.csv) tem 20 linhas cobrindo conversão para UTC, data sem hora, ID duplicado, booleano inválido, salário não numérico, salário negativo, URL inválida, timestamp incorreto, data de início inválida, código de moeda errado, referência ausente e título vazio. A CLI aceita 19 de 20 linhas, descarta 1 duplicata e registra 10 avisos.

- **20** linhas lidas
- **19** vagas aceitas
- **1** duplicata
- **10** avisos

### Contagem de avisos da amostra por código

Um esquema de exemplo de 5 colunas (`id, entity_name, metric_value, currency, captured_at`) é mapeado diretamente por aliases: `id` para `job_id`, `entity_name` para `employer` e `metric_value` para `salary`. Veja [pack_schema_sample.csv](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/examples/pack_schema_sample.csv); todas as 5 linhas passam com 0 avisos.

## Comandos e saídas

| Comando | O que grava ou retorna |
| --- | --- |
| `normalize INPUT --out DIR` | `jobs.jsonl`, `jobs_handoff.json`, `sheets.csv`, `duplicates.csv`, `report.json` |
| `audit INPUT` | Mesmo relatório em JSON sem gravar arquivos |
| `monitor INPUT --state FILE --out DIR` | `new_jobs.jsonl`, `new_jobs.json`, `new_jobs.csv`, `duplicates.csv`, `report.json` e atualização atômica do estado |
| `serve INPUT --port 8765` | API JSON local somente leitura em 127.0.0.1: `/health`, `/schema`, `/summary`, `/jobs`, `/jobs/{job_id}` |
| `payback` | Valor mensal do tempo economizado, benefício mensal, dias de retorno e saldo líquido no primeiro ano |

Os cabeçalhos de `sheets.csv` são `Job ID, Title, Occupation, Employer, City, Region, Remote, Remote Type, Full Time, Salary, Currency, Published At, Entry Date, URL`. A saída do `monitor` adiciona a coluna `Change Type`.

## Modelo de retorno

`python3 job_ops.py payback` usa 4 horas economizadas por semana, US$ 65 por hora, US$ 0 por mês em SaaS substituído e US$ 99 de preço único, em 52 semanas por ano. São entradas editáveis de simulação, não garantia de economia.

| Métrica | Saída padrão |
| --- | --- |
| Valor mensal do tempo | US$ 1.126,67 |
| Benefício mensal | US$ 1.126,67 |
| Prazo de retorno | 2,67 dias |
| Líquido no 1º ano após o pacote | US$ 13.421,04 |

Altere os parâmetros com `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly` e `--pack-price`.

## O que a CLI gratuita não faz

- Não faz scraping da Bundesagentur für Arbeit nem de outros portais de vagas, não envia e-mails e não chama APIs de ATS ou planilhas.
- Não armazena dados em serviço hospedado. Cada comando lê arquivos locais e escreve apenas em `--out` e no arquivo `--state`.
- Não substitui um fluxo no n8n; ela prepara cargas JSON e CSV limpas e controla a detecção de alterações entre execuções.
- Não inclui o fluxo n8n, as 500 observações sintéticas, as sinalizações esperadas, a planilha de revisão, a calculadora de orçamento de tempo nem o guia de configuração do pacote pago.

## Perguntas frequentes

### A CLI job-ops é realmente gratuita?

Sim. A CLI no repositório público do GitHub tem licença MIT e roda sem conta, chave de API, limite de uso ou chamadas de rede. O Arbeitsagentur Jobs Ops Pack opcional no Gumroad custa US$ 99 em pagamento único e inclui um fluxo n8n inativo de 3 nós para revisão de mudanças, 500 observações sintéticas, sinalizações esperadas, uma planilha de revisão para planilhas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração.

### Quais formatos de entrada o job-ops aceita?

Aceita arquivos CSV UTF-8, listas JSON de objetos ou objetos JSON contendo um array rows, jobs, items ou data. Os cabeçalhos ignoram maiúsculas, espaços, hífens e underscores, incluindo o esquema de 5 colunas do pacote (id, entity_name, metric_value, currency, captured_at).

### Como o job-ops evita enviar alertas de vagas duplicadas?

O comando monitor guarda uma impressão digital por job_id em um arquivo de estado local por monitor_id. O campo captured_at fica fora da impressão digital, evitando falsos alertas quando o horário de captura muda. Vagas novas saem como new, modificadas como changed e inalteradas são puladas.

### O que acontece com linhas que têm dados inválidos?

A execução não quebra. Booleanos inválidos viram false, URLs inválidas são limpas, salários não numéricos ficam vazios, salários negativos são mantidos com aviso, datas inválidas ficam vazias e moedas inválidas são mantidas e registradas em report.json com o número da linha.

### A CLI gratuita faz scraping ou envia meus dados para algum servidor?

Não. Ela apenas lê arquivos locais CSV ou JSON e grava na pasta passada em --out e no arquivo --state. Não faz requisições externas nem envia e-mails.

## Arbeitsagentur Jobs Ops Pack, US$ 99 pagamento único

O pacote pago inclui um fluxo n8n inativo de 3 nós para revisão de mudanças, 500 observações sintéticas de vagas, sinalizações esperadas, uma planilha de revisão para planilhas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração. A CLI gratuita continua livre.

- **Obter o pacote de US$ 99:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Ler o guia de compra:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/
- **Repositório inicial MIT gratuito:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **URL da documentação localizada:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md
- **Descrição da loja:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings/pt-BR.md

## Arquivos do repositório

- [job_ops.py](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/job_ops.py)
- [README.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/context7.json)
- [LICENSE](https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/LICENSE)

Publicado em 2026-12-15, localizado em 2026-12-20 por benthepythondev. Starter gratuito do Arbeitsagentur Jobs Ops Pack.
