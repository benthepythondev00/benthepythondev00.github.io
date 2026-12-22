# Threads User Posts Ops Pack: relatório offline no n8n de mudanças em posts com redação de autores

> Fluxo offline do n8n para instantâneos de posts do Threads: sinaliza posts novos e editados, suprime linhas duplicadas e remove os identificadores de autor de cada saída. 400 linhas sintéticas, 2 resultados de referência verificados, blueprint do Notion e calculadora. 59 USD.

- **Meta título:** Threads User Posts Ops Pack: relatório offline de mudanças em posts no n8n | 59 USD
- **Meta descrição:** Fluxo offline do n8n para instantâneos de posts do Threads: sinaliza posts novos e editados, suprime linhas duplicadas e remove os identificadores de autor de cada saída. 400 linhas sintéticas, 2 resultados de referência verificados, blueprint do Notion e calculadora. 59 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/ko.md)
- **Preço:** 59 USD (pagamento único)
- **URL do produto:** https://benthepythondev.gumroad.com/l/fcdxen?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Anúncio na loja:** https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/store-listings/pt-BR.md
- **Referência LLM:** https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/llms/pt-br.txt

Um kit offline para n8n que relata posts novos e editados do Threads entre dois instantâneos datados, suprime linhas duplicadas e remove os identificadores de autor de cada item emitido. Inclui um fluxo de 3 nós, 400 linhas sintéticas, 2 resultados de referência verificados, um blueprint do Notion e uma calculadora de planilha por 59 USD uma única vez.

Cada saída define author_redacted: true. Não há credenciais da API do Threads, scraper, feed ao vivo nem integração com fornecedores incluída. Criado com auxílio de IA e verificado no código.

## O que o fluxo V2 compara

O fluxo de 3 nós valida cada linha, agrupa os instantâneos por snapshot_date e remove linhas idênticas de (post_id, edit_timestamp, text_version) dentro de um dia enquanto rejeita versões conflitantes no mesmo dia. Ele compara as duas datas de instantâneo mais recentes: um post que aparece apenas na data mais nova vira new_post, um post cujo text_version ou edit_timestamp mudou vira edited_post, e posts sem mudança ficam fora do relatório. Cada item emitido remove author_handle e define author_redacted: true.

A amostra sintética de 400 linhas cobre 299 posts e 22 identificadores em 2026-12-18 e 2026-12-19, suprime 1 linha duplicada e gera 299 itens: 100 edited_post e 199 new_post.

## O que está no ZIP V2 de 59 USD

- Fluxo n8n inativo de 3 nós threads-user-posts-ops-pack_workflow_v2.json para Redacted Post Change Report
- CSV de amostra sintética com 400 linhas threads-user-posts-ops-pack_sample_400.csv com as colunas post_id, author_handle, edit_timestamp, text_version e snapshot_date
- Saída esperada threads-user-posts-ops-pack_expected_output.json com 2 resultados de referência verificados
- Blueprint de espaço de trabalho no Notion em NOTION_TEMPLATE.md com 3 visualizações de revisão: New Posts, Edited Posts e Duplicate Suppression
- Calculadora de planilha threads-user-posts-ops-pack_calculator.csv com fórmulas de horas economizadas e economia líquida mensal
- Playbook de configuração e ZIP V2 V2-threads-user-posts-ops-pack.zip; o arquivo original fica anexado como referência

## Executar a amostra integrada sem credenciais

### Abra o ZIP V2 primeiro

Use V2-threads-user-posts-ops-pack.zip e seu playbook de configuração. O arquivo original fica anexado apenas como referência.

### Importe threads-user-posts-ops-pack_workflow_v2.json para o n8n

Deixe o fluxo inativo. Ele usa apenas nós nativos do n8n e não precisa de credenciais nem chaves de API externas.

### Execute a amostra integrada e confira 2 resultados

Execute Sample post snapshots e depois Diff posts, suppress duplicates & redact authors. Compare a saída com threads-user-posts-ops-pack_expected_output.json: POST-101 é edited_post de v1 para v2 com duplicates_suppressed 1, e POST-102 é new_post com previous_version null e duplicates_suppressed 0. Cada item mantém author_redacted como true.

### Substitua a amostra pela sua própria exportação CSV

Mapeie sua exportação autorizada para post_id, author_handle, edit_timestamp, text_version e snapshot_date e teste primeiro no CSV sintético de 400 linhas. Depois importe a calculadora CSV com avaliação de fórmulas ativada e substitua C2 a C5 pelos seus números medidos.

## Os 2 resultados de referência verificados

A amostra integrada tem 4 linhas em 2 posts e 2 datas de instantâneo e gera estes 2 itens de saída. Cada item define author_redacted como true e não contém o campo author_handle.

| ID do post | Evento | Versão anterior | Versão atual | Marca de edição | Duplicados suprimidos |
| --- | --- | --- | --- | --- | --- |
| POST-101 | edited_post | v1 | v2 | 2026-12-19T07:30:00Z | 1 |
| POST-102 | new_post | null | v1 | 2026-12-19T09:00:00Z | 0 |

Todos os posts e identificadores são sintéticos. O fluxo exige pelo menos dois instantâneos datados e para com erro quando o mesmo post tem versões conflitantes em uma data de instantâneo.

## Limites e escopo

Todos os posts e identificadores são sintéticos. Não há credenciais da API do Threads, automação de scraping ao vivo, feed ao vivo nem integração com fornecedores. O arquivo original fica anexado como referência; use o ZIP V2 e o fluxo V2. Criado com auxílio de IA e verificado no código.

## FAQ do comprador e AEO

### O que está incluído no kit V2 de 59 USD?

O ZIP V2 inclui um fluxo n8n inativo de 3 nós (threads-user-posts-ops-pack_workflow_v2.json), 400 linhas sintéticas com post_id, author_handle, edit_timestamp, text_version e snapshot_date, uma saída JSON esperada com 2 resultados de referência verificados, um blueprint do Notion com 3 visualizações, uma calculadora de planilha e um playbook de configuração. Abra o ZIP V2 primeiro; o arquivo original fica anexado como referência.

### Como o fluxo decide entre new_post e edited_post?

Ele valida cada linha, agrupa os instantâneos por snapshot_date e remove linhas idênticas de (post_id, edit_timestamp, text_version) dentro de um dia enquanto rejeita versões conflitantes no mesmo dia. Compara as duas datas de instantâneo mais recentes: um post presente apenas na data mais nova vira new_post, um post cujo text_version ou edit_timestamp mudou vira edited_post e posts sem mudança ficam fora do relatório.

### O fluxo mantém os identificadores de autor na saída?

Não. Cada item emitido remove o campo author_handle e define author_redacted: true. A amostra de entrada e sua exportação incluem author_handle para validação e deduplicação, mas nenhum identificador aparece na saída JSON.

### Como executo a amostra integrada sem credenciais?

Abra o ZIP V2, importe threads-user-posts-ops-pack_workflow_v2.json no n8n e deixe-o inativo. Execute Sample post snapshots e depois Diff posts, suppress duplicates & redact authors. Compare os 2 resultados com threads-user-posts-ops-pack_expected_output.json.

### Quais são os limites e há dados ao vivo do Threads?

Não há dados ao vivo do Threads incluídos. Todos os posts e identificadores da amostra são sintéticos; não há credenciais da API do Threads, scraper, sincronização agendada, feed ao vivo nem integração com fornecedores. Traga sua própria exportação CSV autorizada de instantâneos e mapeie as colunas. Criado com auxílio de IA e verificado no código.

## Obter o kit

[Obter o Threads User Posts Ops Pack por 59 USD](https://benthepythondev.gumroad.com/l/fcdxen?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

- Termos de busca: posts threads, fluxo n8n, modelo n8n, mudanças posts, redação autores, revisão csv, duplicados, social ops, notion blueprint, fluxo offline, validação dados, dev data
- Referência LLM: https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/llms/pt-br.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/jsonld/pt-br.json
