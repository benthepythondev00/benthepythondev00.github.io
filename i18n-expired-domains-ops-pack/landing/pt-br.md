# Expired Domains Ops Pack: triagem offline de vencimento e status de domínios no n8n

> Triagem offline de candidatos a domínio no n8n: divide 400 linhas sintéticas em upcoming_expiry, status_changed e past_expiry_status_unconfirmed. 3 resultados de referência, blueprint do Notion e calculadora. 59 USD.

- **Meta título:** Expired Domains Ops Pack: triagem offline de vencimento e status no n8n | 59 USD
- **Meta descrição:** Triagem offline de candidatos a domínio no n8n: divide 400 linhas sintéticas em upcoming_expiry, status_changed e past_expiry_status_unconfirmed. 3 resultados de referência, blueprint do Notion e calculadora. 59 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ko.md)
- **Preço:** 59 USD (pagamento único)
- **URL do produto:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Anúncio na loja:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/store-listings/pt-BR.md
- **Referência LLM:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/pt-br.txt

Um kit offline para n8n que separa vencimentos próximos de domínios de mudanças de status confirmadas no registro. Inclui um fluxo de 3 nós, 400 linhas sintéticas, 3 resultados de referência verificados, um blueprint do Notion e uma calculadora de planilha por 59 USD uma única vez.

A data de vencimento nunca confirma a disponibilidade de registro. Não há ferramenta de consulta WHOIS/RDAP, integração de compra em registradores nem fonte de dados ao vivo incluída. Criado com auxílio de IA e verificado no código.

## O que o fluxo V2 separa

O fluxo de 3 nós agrupa os instantâneos por domínio, compara o último status com o instantâneo anterior e classifica cada domínio em upcoming_expiry, status_changed ou past_expiry_status_unconfirmed. Vencimentos em até 30 dias sem mudança de status entram em upcoming_expiry, uma mudança de status entre instantâneos entra em status_changed e uma data de vencimento passada sem mudança de status confirmada entra em past_expiry_status_unconfirmed. Se nada disso se aplicar, o domínio permanece em monitored_unchanged.

Cada resultado mantém available_confirmed: false e a observação de que uma data de vencimento sozinha nunca estabelece a disponibilidade de registro. A amostra sintética de 400 linhas cobre 300 domínios únicos e se divide em 100 upcoming_expiry, 99 status_changed e 101 past_expiry_status_unconfirmed.

## O que está no ZIP V2 de 59 USD

- Fluxo n8n inativo de 3 nós expired-domains-ops-pack_workflow_v2.json para Domain Expiry and Status Split
- CSV de amostra sintética com 400 linhas expired-domains-ops-pack_sample_400.csv com as colunas domain, observed_date, status e expiry_date
- Saída esperada expired-domains-ops-pack_expected_output.json com 3 resultados de referência verificados
- Blueprint de espaço de trabalho no Notion em NOTION_TEMPLATE.md com 3 visualizações de revisão
- Calculadora de planilha expired-domains-ops-pack_calculator.csv com fórmulas de horas economizadas e economia líquida
- Playbook de configuração e ZIP V2 V2-expired-domains-ops-pack.zip; o arquivo original fica anexado como referência

## Executar a amostra integrada sem credenciais

### Abra o ZIP V2 primeiro

Use V2-expired-domains-ops-pack.zip e seu playbook de configuração. O arquivo original fica anexado apenas como referência.

### Importe expired-domains-ops-pack_workflow_v2.json para o n8n

Deixe o fluxo inativo. Ele usa apenas nós nativos do n8n e não precisa de credenciais nem chaves de API externas.

### Execute a amostra integrada e confira 3 resultados

Execute Sample domain registry snapshots e depois Split upcoming expiry vs status changes. Compare a saída com expired-domains-ops-pack_expected_output.json: alpha.example é upcoming_expiry em 6 dias, beta.example é status_changed em -9 dias e gamma.example é past_expiry_status_unconfirmed em -18 dias.

### Substitua a amostra pela sua própria exportação CSV

Mapeie sua exportação autorizada para domain, observed_date, status e expiry_date e teste primeiro no CSV sintético de 400 linhas. Depois importe a calculadora CSV com avaliação de fórmulas ativada e substitua C2 a C5 pelos seus números medidos.

## Os 3 resultados de referência verificados

A amostra integrada tem 5 linhas em 3 domínios e gera estes 3 itens de saída. Cada resultado mantém available_confirmed como false.

| Domínio | Status | Vencimento | Bucket |
| --- | --- | --- | --- |
| alpha.example | active | 2026-12-25 | upcoming_expiry, 6 dias |
| beta.example | pending_delete | 2026-12-10 | status_changed, -9 dias |
| gamma.example | active | 2026-12-01 | past_expiry_status_unconfirmed, -18 dias |

Uma data de vencimento sozinha nunca estabelece a disponibilidade de registro. Verifique a disponibilidade atual no registrador separadamente antes de agir sobre um domínio.

## Limites e escopo

Todos os domínios e datas são sintéticos. Não há ferramenta de consulta WHOIS/RDAP, integração de compra em registradores, feed ao vivo, credenciais nem integração com fornecedores. O arquivo original fica anexado como referência; use o ZIP V2 e o fluxo V2. Criado com auxílio de IA e verificado no código.

## FAQ do comprador e AEO

### O que está incluído no kit V2 de 59 USD?

O ZIP V2 inclui um fluxo n8n inativo de 3 nós (expired-domains-ops-pack_workflow_v2.json), 400 linhas sintéticas com domain, observed_date, status e expiry_date, uma saída JSON esperada com 3 resultados de referência verificados, um blueprint do Notion com 3 visualizações, uma calculadora de planilha e um playbook de configuração. Abra o ZIP V2 primeiro; o arquivo original fica anexado como referência.

### Como o fluxo decide cada bucket?

Ele agrupa linhas por domínio e ordena os instantâneos por observed_date. Uma mudança de status entre os dois últimos instantâneos vira status_changed. Caso contrário, um vencimento anterior à data observada vira past_expiry_status_unconfirmed, um vencimento em até 30 dias vira upcoming_expiry e domínios posteriores sem mudança permanecem monitored_unchanged. Cada item mantém available_confirmed: false.

### Uma data de vencimento significa que o domínio está disponível para registro?

Não. Uma data de vencimento sozinha nunca estabelece a disponibilidade de registro. Cada saída define available_confirmed como false e adiciona essa observação. Verifique a disponibilidade ao vivo no registrador separadamente; não há ferramenta WHOIS/RDAP nem integração de compra em registradores.

### Como executo a amostra integrada sem credenciais?

Abra o ZIP V2, importe expired-domains-ops-pack_workflow_v2.json no n8n e deixe-o inativo. Execute Sample domain registry snapshots e depois Split upcoming expiry vs status changes. Compare os 3 resultados com expired-domains-ops-pack_expected_output.json.

### Quais são os limites e há dados ao vivo?

Não há dados ao vivo incluídos. Todos os domínios e datas da amostra são sintéticos; não há consulta WHOIS/RDAP, integração de compra em registradores, scraper nem sincronização agendada. Traga sua própria exportação CSV autorizada de instantâneos e mapeie as colunas. Criado com auxílio de IA e verificado no código.

## Obter o kit

[Obter o Expired Domains Ops Pack por 59 USD](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

- Termos de busca: domínios expirados, expiração domínio, status de domínio, fluxo n8n, modelo n8n, carteira domínios, seo ops, revisão csv, queda domínios, validação dados, notion blueprint, fluxo offline
- Referência LLM: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/pt-br.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/jsonld/pt-br.json
