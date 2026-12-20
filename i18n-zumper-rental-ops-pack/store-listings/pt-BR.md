# Zumper Rental Ops Pack: revisão de mudanças de aluguel no n8n, 600 observações e guia de configuração (pt-BR)

- **Idioma:** `pt-BR` (Português (BR))
- **URL do produto:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Preço:** 99 USD (pagamento único)
- **Cópia de landing localizada:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/pt-br.md
- **Referência para LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/pt-br.txt
- **CLI inicial gratuita com licença MIT:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- **Título meta:** Zumper Rental Ops Pack (revisão de mudanças de aluguel no n8n + CSV com 600 linhas) | 99 USD
- **Descrição meta:** Kit manual de revisão de mudanças no n8n: fluxo inativo, 600 observações sintéticas de aluguel mensal, dois alertas esperados, planilha de revisão, calculadora de tempo e guia de configuração. 99 USD em pagamento único.

## Subtítulo

Kit manual de revisão de mudanças no n8n para observações de aluguel mensal (600 linhas sintéticas, alertas de 10%), 99 USD em pagamento único

## Descrição da loja

Kit operacional manual para gestores de imóveis e equipes de locação que comparam observações recorrentes de aluguel mensal por ID e unidade, marcam mudanças de 10% ou mais no n8n e as revisam em planilhas ou Notion.

### Incluído no ZIP de 99 USD

- Fluxo inativo do n8n que compara leituras consecutivas de aluguel mensal por ID e unidade e marca mudanças de 10% ou mais em qualquer direção
- observations.csv com 600 observações sintéticas de aluguel mensal e expected.csv com dois alertas de exemplo (+20% e -25%)
- Planilha de revisão (review_queue.csv) para triagem em planilhas ou Notion
- Calculadora de orçamento de tempo (time_budget.csv) com fórmula funcional para horas economizadas e economia líquida mensal
- Guia de configuração (START_HERE.md) para importação, mapeamento de campos e limites; o arquivo original permanece no ZIP como referência
- O arquivo original permanece disponível como referência; seu fluxo tem configurações vazias e você usa o novo guia e o novo fluxo

### Limites e escopo

Não inclui fonte ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets. Use sua própria exportação autorizada de aluguel mensal ou as 600 observações sintéticas. Este kit revisa linhas de mudanças de aluguel e não busca anúncios no Zumper, não chama API de dados e não lê bancos de dados. O arquivo original permanece no ZIP como referência e seu fluxo tem configurações vazias; use o novo guia e o novo fluxo. Kit independente, sem afiliação ou endosso do Zumper. Criado com auxílio de IA.

## Chamada para ação

[Obtenha o Zumper Rental Ops Pack por 99 USD em pagamento único](https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

## Tags de busca

zumper n8n, mudança aluguel, aluguel mensal, n8n workflow, n8n template, revisão aluguel, 600 observações, csv dados, notion worksheet, tempo csv, alertas 10%, kit manual

## Perguntas e respostas do comprador (pt-BR)

### O pacote busca anúncios ao vivo no Zumper ou dados de aluguel?

Não. É um kit manual de revisão de mudanças no n8n para suas próprias exportações autorizadas de aluguel mensal. Não inclui fonte ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets. As quatro observações integradas rodam sem credenciais e a amostra de 600 linhas é sintética.

### O que está incluído no kit de 99 USD?

O ZIP START-HERE contém um fluxo inativo do n8n (review_workflow.json), 600 observações sintéticas de aluguel mensal (observations.csv), um CSV esperado com dois alertas de exemplo (+20% e -25%), uma planilha de revisão (review_queue.csv) para planilhas ou Notion, uma calculadora de tempo (time_budget.csv) e um guia de configuração (START_HERE.md). O arquivo original permanece disponível como referência com configurações de fluxo vazias.

### Como o fluxo marca mudanças de aluguel?

Ele compara leituras consecutivas por ID e unidade e marca mudanças de 10% ou mais em qualquer direção. No exemplo integrado, Harbor studio 1 começa em 1.800 USD, sobe para 2.160 (+20%), fica estável e depois cai para 1.620 (-25%). A leitura estável não gera alerta e uma única observação não tem comparação. Leituras conflitantes no mesmo horário interrompem a execução. Em todo o observations.csv, 300 das 600 leituras sintéticas geram alertas. O limite de 10% inclui as extremidades nas duas direções; edite minimumPercent em Flag material changes para alterá-lo.

### Posso usar minha própria exportação de aluguel mensal?

Sim. Conecte um leitor CSV e mapeie sua própria exportação autorizada para as mesmas colunas: mantenha id estável entre revisões, entity_name descritivo, monthly_rent positivo e numérico, unit consistente (USD) e captured_at como carimbo de tempo ISO com fuso horário. Converta primeiro os valores para a mesma unidade. Compare a mesma unidade e duração de contrato, e separe o aluguel anunciado das concessões de mudança. Use as 600 observações sintéticas para confirmar a importação e o mapeamento de campos antes dos seus próprios dados.

### Quanto custa o pacote e onde eu compro?

O pacote custa 99 USD em pagamento único em USD no Gumroad. O Gumroad cuida do checkout e da entrega digital como comerciante registrado. Após a compra, abra primeiro o ZIP START-HERE, importe review_workflow.json no n8n e execute manualmente sem credenciais.
