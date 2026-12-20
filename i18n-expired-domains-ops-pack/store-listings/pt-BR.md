# Expired Domains Ops Pack: triagem offline de vencimento e status de domínios no n8n (pt-BR)

- **Idioma:** `pt-BR` (Português (Brasil))
- **URL do produto:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Preço:** 59 USD (pagamento único)
- **URL da documentação localizada:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/pt-br.md
- **Meta título:** Expired Domains Ops Pack: triagem offline de vencimento e status no n8n | 59 USD
- **Meta descrição:** Triagem offline de candidatos a domínio no n8n: divide 400 linhas sintéticas em upcoming_expiry, status_changed e past_expiry_status_unconfirmed. 3 resultados de referência, blueprint do Notion e calculadora. 59 USD.

## Subtítulo

Triagem offline de candidatos a domínio no n8n com um fluxo de 3 nós, 400 linhas sintéticas, 3 resultados de referência verificados, um blueprint do Notion e uma calculadora de planilha.

## Descrição do anúncio na loja

Kit offline de triagem de candidatos a domínio para n8n. Inclui um fluxo de 3 nós, 400 linhas sintéticas com domain, observed_date, status e expiry_date, 3 resultados de referência verificados, um blueprint do Notion e uma calculadora. Traga sua própria exportação autorizada de instantâneos.

### Incluído no download de 59 USD

- Fluxo n8n inativo de 3 nós expired-domains-ops-pack_workflow_v2.json para Domain Expiry and Status Split
- CSV de amostra sintética com 400 linhas expired-domains-ops-pack_sample_400.csv com as colunas domain, observed_date, status e expiry_date
- Saída esperada expired-domains-ops-pack_expected_output.json com 3 resultados de referência verificados
- Blueprint de espaço de trabalho no Notion em NOTION_TEMPLATE.md com 3 visualizações de revisão
- Calculadora de planilha expired-domains-ops-pack_calculator.csv com fórmulas de horas economizadas e economia líquida
- Playbook de configuração e ZIP V2 V2-expired-domains-ops-pack.zip; o arquivo original fica anexado como referência

### Limites e escopo

Todos os domínios e datas são sintéticos. Não há ferramenta de consulta WHOIS/RDAP, integração de compra em registradores, feed ao vivo, credenciais nem integração com fornecedores. O arquivo original fica anexado como referência; use o ZIP V2 e o fluxo V2. Criado com auxílio de IA e verificado no código.

## Obter o kit

[Obter o Expired Domains Ops Pack por 59 USD](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

## Termos de busca

domínios expirados, expiração domínio, status de domínio, fluxo n8n, modelo n8n, carteira domínios, seo ops, revisão csv, queda domínios, validação dados, notion blueprint, fluxo offline

## FAQ do comprador e AEO (pt-BR)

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
