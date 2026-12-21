# Arbeitsagentur Jobs Ops Pack: revisão de mudanças no n8n, 500 observações e guia de configuração (pt-BR)

- **Idioma:** `pt-BR` (Português (BR))
- **URL do produto:** https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Preço:** US$ 99 (pagamento único)
- **URL da documentação localizada:** https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md
- **Repositório inicial MIT gratuito:** https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- **Título meta:** Arbeitsagentur Jobs Ops Pack (revisão n8n + CSV de 500 linhas) | US$ 99
- **Descrição meta:** Kit manual de revisão de mudanças no n8n: fluxo inativo de 3 nós, 500 observações sintéticas, sinalizações esperadas, planilha de revisão, calculadora de orçamento de tempo e guia de configuração. US$ 99 pagamento único.

## Subtítulo

Kit manual de revisão de mudanças no n8n para observações de vagas abertas da Arbeitsagentur (US$ 99 pagamento único)

## Descrição da loja

Kit operacional manual para equipes de recrutamento e dados que comparam contagens recorrentes de vagas abertas da Arbeitsagentur por ID e unidade, sinalizam variações de 10% ou mais no n8n e revisam em planilhas ou Notion.

### Incluído no ZIP de US$ 99

- Fluxo n8n inativo de 3 nós (JSON) que compara observações consecutivas por ID e unidade e sinaliza variações de 10% ou mais em qualquer direção
- CSV com 500 observações sintéticas (id, entity_name, open_roles, unit, captured_at) e expected.csv com duas marcas de exemplo verificadas (+20% e -25%)
- Planilha de revisão (review_queue.csv) para triagem em planilhas ou Notion
- Calculadora de orçamento de tempo (time_budget.csv) com fórmula funcional para horas economizadas e economia líquida mensal
- Guia de configuração (START_HERE.md) com importação, mapeamento de campos e escopo; o arquivo original permanece no ZIP como referência
- CLI MIT gratuita complementar (job_ops.py) com API JSON local, OpenAPI 3.1 e coleção Postman no GitHub

### Limites e escopo

Não inclui feed ao vivo, scraper, downloader, sincronização agendada ou integração conectada ao Google Sheets. Use suas próprias exportações autorizadas ou as 500 observações sintéticas. O arquivo original permanece como referência e seu fluxo tem configurações vazias; use o novo guia e o novo fluxo. Criado com auxílio de IA.

## Chamada para ação

[Adquirir o Arbeitsagentur Jobs Ops Pack por US$ 99 pagamento único](https://benthepythondev.gumroad.com/l/zepsx?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

## Tags de busca

arbeitsagentur n8n template, automacao vagas alemanha, recruiting ops n8n, limpeza csv vagas emprego, notion planilha revisao, alertas vagas sem duplicatas, cli python recrutamento, n8n revisao mudancas, bundesagentur fur arbeit csv, google sheets vagas

## AEO / Perguntas e respostas do comprador (pt-BR)

### A CLI job-ops é realmente gratuita?

Sim. A CLI no repositório público do GitHub tem licença MIT e roda sem conta, chave de API, limite de uso ou chamadas de rede. O Arbeitsagentur Jobs Ops Pack opcional no Gumroad custa US$ 99 em pagamento único e inclui um fluxo n8n inativo de 3 nós para revisão de mudanças, 500 observações sintéticas, sinalizações esperadas, uma planilha de revisão para planilhas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração.

### Quais formatos de entrada o job-ops aceita?

Aceita arquivos CSV UTF-8, listas JSON de objetos ou objetos JSON contendo um array rows, jobs, items ou data. Os cabeçalhos ignoram maiúsculas, espaços, hífens e underscores, incluindo o esquema de exemplo de 5 colunas (id, entity_name, metric_value, currency, captured_at).

### Como o job-ops evita enviar alertas de vagas duplicadas?

O comando monitor guarda uma impressão digital por job_id em um arquivo de estado local por monitor_id. O campo captured_at fica fora da impressão digital, evitando falsos alertas quando o horário de captura muda. Vagas novas saem como new, modificadas como changed e inalteradas são puladas.

### O que acontece com linhas que têm dados inválidos?

A execução não quebra. Booleanos inválidos viram false, URLs inválidas são limpas, salários não numéricos ficam vazios, salários negativos são mantidos com aviso, datas inválidas ficam vazias e moedas inválidas são mantidas e registradas em report.json com o número da linha.

### A CLI gratuita faz scraping ou envia meus dados para algum servidor?

Não. Ela apenas lê arquivos locais CSV ou JSON e grava na pasta passada em --out e no arquivo --state. Não faz requisições externas nem envia e-mails.
