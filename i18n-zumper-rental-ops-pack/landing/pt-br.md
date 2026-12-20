# Zumper Rental Ops Pack: revisão de mudanças de aluguel no n8n, 600 observações e guia de configuração | 99 USD

> Kit manual de revisão de mudanças no n8n: fluxo inativo, 600 observações sintéticas de aluguel mensal, dois alertas esperados, planilha de revisão, calculadora de tempo e guia de configuração. 99 USD em pagamento único.

- **Título meta:** Zumper Rental Ops Pack (revisão de mudanças de aluguel no n8n + CSV com 600 linhas) | 99 USD
- **Descrição meta:** Kit manual de revisão de mudanças no n8n: fluxo inativo, 600 observações sintéticas de aluguel mensal, dois alertas esperados, planilha de revisão, calculadora de tempo e guia de configuração. 99 USD em pagamento único.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ko.md)
- **Preço:** 99 USD (pagamento único)
- **URL do produto:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Rascunho de listagem da loja:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/store-listings/pt-BR.md
- **Referência para LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/pt-br.txt

Um kit manual para gestores de imóveis e equipes de locação: importe o fluxo inativo do n8n, compare leituras consecutivas de aluguel mensal por ID e unidade, marque mudanças de 10% ou mais e trie tudo em planilhas ou Notion. A amostra de 600 linhas é sintética. Use sua própria exportação autorizada para revisões reais.

**99 USD em pagamento único no Gumroad. As quatro observações integradas rodam sem credenciais ou login do Zumper. Não inclui fonte ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets.**

## O que o kit faz

Este kit manual revisa mudanças de aluguel mensal exportadas. O fluxo inativo do n8n compara leituras consecutivas por ID e unidade e marca mudanças de 10% ou mais em qualquer direção. O ZIP START-HERE inclui uma amostra sintética de 600 linhas, dois alertas esperados, uma planilha de revisão, uma calculadora de tempo e um guia de configuração. Para exportações reais, conecte seu próprio leitor CSV e mapeie seus campos.

### Arquivos no ZIP START-HERE

- Fluxo inativo do n8n que compara leituras consecutivas de aluguel mensal por ID e unidade e marca mudanças de 10% ou mais em qualquer direção
- observations.csv com 600 observações sintéticas de aluguel mensal e expected.csv com dois alertas de exemplo (+20% e -25%)
- Planilha de revisão (review_queue.csv) para triagem em planilhas ou Notion
- Calculadora de orçamento de tempo (time_budget.csv) com fórmula funcional para horas economizadas e economia líquida mensal
- Guia de configuração (START_HERE.md) para importação, mapeamento de campos e limites; o arquivo original permanece no ZIP como referência
- O arquivo original permanece disponível como referência; seu fluxo tem configurações vazias e você usa o novo guia e o novo fluxo

## Exemplo resolvido: Harbor studio 1

Harbor studio 1 começa em 1.800 USD, sobe para 2.160 (+20%), fica estável e depois cai para 1.620 (-25%). As quatro observações integradas geram esses dois alertas, e o CSV esperado lista os mesmos dois para comparação.

Use os arquivos CSV incluídos com a amostra sintética de 600 linhas para confirmar a importação e o mapeamento de campos. Para trabalho real, use sua própria exportação autorizada, compare a mesma unidade e duração de contrato, e separe o aluguel anunciado das concessões de mudança.

## Configurar o fluxo

### Abra o ZIP START-HERE e importe o fluxo

Abra primeiro o ZIP START-HERE e leia START_HERE.md. Importe o review_workflow.json inativo no n8n e execute manualmente. As quatro observações integradas rodam sem credenciais, sem login do Zumper e sem chamada de rede.

### Compare os dois alertas integrados

Execute o fluxo e compare os dois itens de saída com expected.csv: +20% e -25% para Harbor studio 1. A leitura estável não gera alerta, e o limite inclui 10% em qualquer direção.

### Teste as 600 observações sintéticas

Substitua a amostra integrada por um leitor CSV que retorne um item por linha de observations.csv. As 600 observações são sintéticas e a regra de 10% marca 300 delas; use o arquivo para confirmar a importação e o mapeamento de campos antes dos seus dados.

### Mapeie sua própria exportação

Conecte um leitor CSV e mapeie sua própria exportação autorizada para as mesmas colunas: mantenha id estável entre revisões, entity_name descritivo, monthly_rent positivo e numérico, unit consistente (USD) e captured_at como carimbo de tempo ISO com fuso horário. Converta primeiro os valores para a mesma unidade. Uma única observação não tem comparação, e leituras conflitantes no mesmo horário interrompem a execução. Compare a mesma unidade e duração de contrato, e separe o aluguel anunciado das concessões de mudança.

### Triagem com a planilha e o orçamento de tempo

Use review_queue.csv em planilhas ou Notion, agrupe por status e filtre mudanças não revisadas. Registre a revisão de origem, o revisor e a decisão antes de agir. Importe time_budget.csv com as fórmulas ativadas e substitua B2 a B5 por números medidos; com 120 revisões, 5 minutos economizados em cada uma, 30 USD por hora e 50 USD de custos, o líquido é 250 USD. O fluxo não grava em planilhas.

## Limites e escopo

- Não inclui fonte ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets.
- O kit revisa suas próprias exportações autorizadas de aluguel mensal. Ele não busca anúncios no Zumper ou em outros portais, não chama API de dados e não lê bancos de dados.
- As quatro observações integradas rodam sem credenciais. Para seus dados, conecte um leitor CSV e mapeie seus campos.
- O arquivo original permanece no ZIP como referência e seu fluxo tem configurações vazias. Use o novo guia e o novo fluxo.
- Kit independente, sem afiliação ou endosso do Zumper. Criado com auxílio de IA.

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

## Obtenha o kit

99 USD em pagamento único no Gumroad pelo ZIP START-HERE: fluxo inativo do n8n, 600 observações sintéticas, alertas esperados, planilha de revisão, calculadora de tempo e guia de configuração. O Gumroad cuida do checkout e da entrega digital como comerciante registrado.

- **Comprar no Gumroad (99 USD em pagamento único):** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Tags de busca:** zumper n8n, mudança aluguel, aluguel mensal, n8n workflow, n8n template, revisão aluguel, 600 observações, csv dados, notion worksheet, tempo csv, alertas 10%, kit manual
- **Referência para LLM:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/pt-br.txt
- **CLI inicial gratuita com licença MIT:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- JSON-LD: https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/jsonld/pt-br.json

Preços e dados do pacote verificados em 2026-12-20 na listagem do Gumroad https://benthepythondev.gumroad.com/l/qulzg e no ZIP START-HERE entregue. As cópias localizadas para de, es, fr, pt-BR, ja e ko são geradas a partir de i18n-zumper-rental-ops-pack/locales.json e i18n-zumper-rental-ops-pack/store-listings.json por scripts/build_zumper_rental_ops_i18n.py.
