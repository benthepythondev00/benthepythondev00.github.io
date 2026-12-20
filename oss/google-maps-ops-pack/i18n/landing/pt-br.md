# Audite um CSV de empresas do Google Maps com um comando Python

> Kit manual de revisão de mudanças no n8n: fluxo inativo de 3 nós, 450 observações sintéticas, alertas esperados, planilha de revisão, calculadora de tempo e guia de configuração. 79 USD em pagamento único.

- **Meta título:** Google Maps Ops Pack (revisão de mudanças n8n + CSV com 450 linhas) | 79 USD
- **Meta descrição:** Kit manual de revisão de mudanças no n8n: fluxo inativo de 3 nós, 450 observações sintéticas, alertas esperados, planilha de revisão, calculadora de tempo e guia de configuração. 79 USD em pagamento único.
- **Idiomas:** [English](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md) | [Deutsch](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md)

Uma CLI gratuita com licença MIT que lê uma exportação de empresas do Google Maps, valida cada linha, pontua a completude do perfil de 0 a 100, compara o número de avaliações e as estrelas com medianas por categoria e cidade, atribui uma pontuação de oportunidade e uma próxima ação, e escreve um CSV enriquecido, um resumo em Markdown e JSON. Ela também serve as mesmas linhas pontuadas por uma API JSON local somente leitura para n8n, Postman ou um script.

Licença MIT. Python 3.9 ou superior. Somente biblioteca padrão, sem chave de API e sem chamadas de rede.

## O que o mapsops faz

`mapsops.py` é uma ferramenta de linha de comando Python 3.9+ sem dependências que audita um CSV de empresas do Google Maps. Exige `place_id`, `name`, `city`, `category`, `rating` e `review_count`, aceita colunas opcionais de contato, horário, coordenadas, estado e `captured_at`, rejeita place IDs duplicados e números inválidos com o número da linha do CSV e mantém qualquer coluna extra na saída enriquecida. Cada linha recebe `profile_score`, `opportunity_score`, medianas por categoria e cidade, lacunas de avaliações e nota, um nível de avaliações, sinalizações e uma `next_action`.

### Feito para triagem de SEO local repetível

A mesma entrada produz os mesmos arquivos pontuados. Um perfil incompleto é sinalizado em vez de preenchido: telefone, site, endereço, horário, coordenada ou nota ausente permanece vazio. O exemplo `examples/businesses.csv` tem 14 empresas fictícias em 4 cidades e 3 categorias e aciona todos os tipos de sinalização na saída.

Use a API local com `python3 mapsops.py serve examples/businesses.csv --port 8765`. As rotas são `GET /businesses`, `GET /businesses/{place_id}`, `GET /summary`, `GET /schema` e `GET /health`. OpenAPI 3.1, Postman v2.1 e `SKILL.md` vêm no mesmo repositório.

### Arquivos por execução

- `reports/audit.csv`: linhas enriquecidas com todas as colunas calculadas
- `reports/summary.md`: medianas, sinalizações e principais oportunidades
- `reports/audit.json`: linhas pontuadas e resumo para scripts

## Início rápido

### Clone o repositório público

Python 3.9 ou superior. Não há nada para instalar.

```bash
git clone https://github.com/benthepythondev00/google-maps-ops-pack-starter.git
cd google-maps-ops-pack-starter
```

### Audite um CSV de instantâneo

Passe sua exportação ou a amostra fictícia incluída e escolha os caminhos de saída.

```bash
python3 mapsops.py examples/businesses.csv --csv reports/audit.csv --md reports/summary.md --json reports/audit.json
```

O comando imprime um resumo em Markdown. Na amostra incluída, informa 14 empresas, 4 cidades, nota média 4,47, 1.294 avaliações no total, mediana de 58 avaliações, pontuação média de perfil 91,1 e todos os tipos de sinalização.

### Sirva as linhas pontuadas localmente

Inicie a API JSON somente leitura em loopback para n8n, Postman ou um script. Sem chave de API e sem requisição de saída.

```bash
python3 mapsops.py serve examples/businesses.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

Executar os testes com `python3 -m unittest discover -s tests -v`. O starter inclui 37 testes de fórmulas, validação, saída CLI e rotas HTTP.

## O que a amostra produz

O arquivo [businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv) incluído tem 14 empresas fictícias. O resumo informa 4 cidades e 3 categorias, nota média 4,47, 1.294 avaliações no total, mediana de 58 avaliações por empresa e pontuação média de perfil 91,1.

- **14** empresas pontuadas
- **4** cidades cobertas
- **3** categorias cobertas
- **91,1** pontuação média de perfil
- **13** tipos de sinalização acionados

### Sinalizações na amostra de 14 linhas

A amostra aciona missing_phone (1), missing_website (1), missing_address (1), missing_hours (2), missing_coordinates (2), missing_rating (2), low_reviews (3), no_reviews (2), below_market_reviews (7), rating_risk (2), below_market_rating (5), duplicate_phone (2) e duplicate_website (2). As sinalizações são heurísticas de triagem, não rankings nem avaliações.

## Comandos e saídas

| Comando | O que escreve ou retorna |
| --- | --- |
| `python3 mapsops.py INPUT --csv audit.csv --md summary.md --json audit.json` | CSV enriquecido, resumo Markdown e JSON do instantâneo pontuado |
| `python3 mapsops.py serve INPUT --port 8765` | API JSON local somente leitura em 127.0.0.1 com /businesses, /businesses/{place_id}, /summary, /schema e /health |
| `--low-reviews N` (padrão 10) | número de avaliações abaixo do qual uma linha recebe `low_reviews` |
| `--rating-risk N` (padrão 4.0) | nota abaixo da qual uma linha avaliada com 5 ou mais avaliações recebe `rating_risk` |

Números inválidos interrompem a execução com o número da linha do CSV e código de saída 2 antes de escrever qualquer arquivo. Valores duplicados de `place_id` são rejeitados. O OpenAPI 3.1 está em `openapi-3.1.json` e a Coleção Postman v2.1 em `postman_collection.json`.

## O que a CLI gratuita não faz

- Não busca anúncios, não raspa o Google Maps, não chama API de dados e não lê banco de dados. Calcula apenas a partir do CSV fornecido.
- As sinalizações e pontuações são heurísticas de triagem, não rankings, avaliações nem promessa de que uma mudança de perfil aumentará a visibilidade. Um número baixo de avaliações pode refletir uma empresa mais nova ou uma categoria pequena.
- As 14 linhas da amostra são fictícias. Substitua-as pela sua própria exportação antes de agir sobre uma sinalização.
- O Google Maps Ops Pack pago é um kit manual separado de revisão de mudanças no n8n para solicitações de rotas. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada do Google Sheets.

## Perguntas frequentes

### A CLI mapsops é realmente gratuita?

Sim. A CLI e a API JSON local têm licença MIT e funcionam sem conta, chave de API, cota ou chamada de rede. O Google Maps Ops Pack opcional no Gumroad é uma compra única separada de 79 USD com um fluxo n8n inativo de 3 nós para revisar mudanças, 450 observações sintéticas, expected.csv, uma planilha de revisão, uma calculadora de orçamento de tempo e um guia de configuração.

### Quais colunas CSV o mapsops precisa?

As colunas obrigatórias são place_id, name, city, category, rating e review_count. As opcionais são state, phone, website, address, has_hours, latitude, longitude e captured_at (YYYY-MM-DD). Qualquer coluna extra é preservada no CSV enriquecido.

### Como as pontuações e sinalizações são calculadas?

profile_score soma categoria 10, telefone 15, site 15, endereço 15, horário 10, coordenadas 10, estado 5, nota presente 10 e pelo menos uma avaliação 10, até 100. opportunity_score soma missing_phone 15, missing_website 15, missing_address 5, missing_hours 5, missing_coordinates 5, no_reviews 15, low_reviews 10, below_market_reviews 10, rating_risk 15 e below_market_rating 5, limitado a 100. As medianas são agrupadas por categoria e cidade.

### O mapsops raspa o Google Maps ou envia meus dados?

Não. Ele lê apenas o CSV informado, grava apenas nos caminhos de saída escolhidos e inicia um servidor HTTP local apenas ao executar serve. Não chama Google, Apify nem outro serviço.

### O que inclui o Google Maps Ops Pack de 79 USD?

A listagem atual do Gumroad inclui um ZIP START-HERE com START_HERE.md, review_workflow.json (fluxo n8n inativo de 3 nós), observations.csv (450 observações sintéticas), expected.csv (duas sinalizações verificadas, +20% e -25%), review_queue.csv (planilha para planilhas ou Notion) e time_budget.csv (fórmula =B2*B3/60*B4-B5). O arquivo original permanece como referência com configurações de fluxo vazias. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada do Google Sheets. Criado com auxílio de IA.

## Google Maps Ops Pack, 79 USD em pagamento único

O pacote pago adiciona um fluxo n8n inativo de 3 nós para revisar mudanças em solicitações de rotas, 450 observações sintéticas com sinalizações esperadas, uma planilha de revisão para planilhas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração. A CLI MIT gratuita e a API JSON local continuam gratuitas no GitHub.

- **Obter o pacote de 79 USD:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Ler o repositório inicial:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md
- **Repositório inicial MIT gratuito:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **URL da documentação localizada:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md
- **Descrição da loja:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/store-listings/pt-BR.md

## Arquivos do repositório

- [mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/mapsops.py)
- [README.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md)
- [SKILL.md](https://benthepythondev00.github.io/oss/google-maps-ops-pack/SKILL.md)
- [llms.txt](https://benthepythondev00.github.io/oss/google-maps-ops-pack/llms.txt)
- [openapi-3.1.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/openapi-3.1.json)
- [postman_collection.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/postman_collection.json)
- [apis.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/apis.json)
- [context7.json](https://benthepythondev00.github.io/oss/google-maps-ops-pack/context7.json)
- [examples/businesses.csv](https://benthepythondev00.github.io/oss/google-maps-ops-pack/examples/businesses.csv)
- [tests/test_mapsops.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/tests/test_mapsops.py)
- [scripts/build_i18n_docs.py](https://benthepythondev00.github.io/oss/google-maps-ops-pack/scripts/build_i18n_docs.py)
- [LICENSE](https://benthepythondev00.github.io/oss/google-maps-ops-pack/LICENSE)

Publicado em 2026-12-20 por benthepythondev. Starter gratuito para Google Maps Ops Pack.
