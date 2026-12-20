# Craigslist Real Estate Ops Pack: revisão de anúncios de aluguel no n8n, 600 observações e guia de configuração | 99 USD

> Kit manual de revisão de mudanças no n8n: workflow inativo, 600 observações sintéticas de aluguel mensal em anúncios de locação do Craigslist, dois alertas esperados, planilha de revisão, calculadora de orçamento de tempo e guia de configuração. 99 USD em pagamento único.

- **Título meta:** Craigslist Real Estate Ops Pack (revisão de aluguel no n8n + CSV de 600 linhas) | 99 USD
- **Descrição meta:** Kit manual de revisão de mudanças no n8n: workflow inativo, 600 observações sintéticas de aluguel mensal em anúncios de locação do Craigslist, dois alertas esperados, planilha de revisão, calculadora de orçamento de tempo e guia de configuração. 99 USD em pagamento único.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ko.md)
- **Preço:** 99 USD (pagamento único)
- **URL do produto:** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Rascunho de listagem da loja:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/store-listings/pt-BR.md
- **Referência para LLM:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/pt-br.txt

Um kit manual para proprietários, gestores de imóveis e analistas do setor imobiliário: importe o workflow inativo do n8n, compare leituras consecutivas de aluguel mensal por ID do anúncio e unidade, sinalize mudanças de 10% ou mais e faça a triagem em planilhas ou no Notion. A amostra de 600 linhas é sintética. Use sua própria exportação autorizada para revisões reais.

**99 USD em pagamento único no Gumroad. As quatro observações integradas rodam sem credenciais nem conexão ao vivo com o Craigslist. Não inclui feed ao vivo, scraper, downloader, sincronização agendada ou integração conectada com o Google Sheets.**

## O que o kit faz

Este kit manual revisa valores exportados de aluguel mensal de anúncios de locação do Craigslist. O workflow inativo do n8n compara leituras consecutivas por ID do anúncio e unidade e sinaliza mudanças de 10% ou mais em qualquer direção. O ZIP inclui uma amostra sintética de 600 linhas, dois alertas esperados, uma planilha de revisão, uma calculadora de orçamento de tempo e um guia de configuração. Para exportações reais, conecte seu próprio leitor de CSV e mapeie seus campos.

### Arquivos no ZIP START-HERE

- Workflow inativo do n8n que compara leituras consecutivas de aluguel mensal em anúncios de locação do Craigslist por ID do anúncio e unidade e sinaliza mudanças de 10% ou mais em qualquer direção
- CSV com 600 observações sintéticas de aluguel em anúncios de locação e um CSV esperado com dois alertas de exemplo (+20% e -25%)
- Planilha de revisão para triagem em planilhas eletrônicas ou no Notion
- Calculadora de orçamento de tempo com fórmula funcional para horas economizadas e economia líquida mensal
- Guia de configuração para importação, mapeamento de campos e limites; o arquivo original fica no ZIP como referência
- O arquivo original permanece disponível como referência; seu workflow tem configurações vazias e você usa o novo guia e o novo workflow

## Exemplo calculado: Maple duplex 1

Maple duplex 1 começa em 1.600 USD, sobe para 1.920 (+20%), fica estável e depois cai para 1.440 (-25%). As quatro observações integradas geram esses dois alertas, e o CSV esperado lista os mesmos dois alertas para comparação.

Use os arquivos CSV incluídos com a amostra sintética de 600 linhas para confirmar a importação e o mapeamento de campos. Para trabalho real, use suas próprias exportações de anúncios, relacione a mesma unidade e prazo de locação, separe contas de consumo e concessões de entrada e compare janelas de tempo equivalentes.

## Configure o workflow

### Abra o ZIP START-HERE e importe o workflow

Abra primeiro o ZIP START-HERE e leia o guia de configuração. Importe o workflow inativo no n8n e execute manualmente. As quatro observações integradas rodam sem credenciais, sem conexão ao vivo com o Craigslist e sem chamada de rede.

### Compare os dois alertas integrados

Execute o workflow e compare os dois itens de saída com o CSV esperado: +20% e -25% para Maple duplex 1. A leitura estável não gera alerta e o limite é inclusivo em 10% em qualquer direção.

### Teste as 600 observações sintéticas

Substitua a amostra integrada por um leitor de CSV que retorne um item por linha das 600 observações sintéticas. As 600 observações são sintéticas; use-as para confirmar a importação e o mapeamento de campos antes dos seus próprios dados.

### Mapeie sua própria exportação de aluguéis

Conecte um leitor de CSV e mapeie seus próprios campos exportados: mantenha o ID do anúncio estável entre revisões, use uma unidade por anúncio, valores numéricos positivos de aluguel e um timestamp ISO com fuso horário. Relacione a mesma unidade e prazo de locação, separe contas de consumo e concessões de entrada e compare janelas de tempo equivalentes. Uma única observação não tem comparação e leituras conflitantes no mesmo momento param a execução.

### Faça a triagem com a planilha e o orçamento de tempo

Use a planilha de revisão em planilhas eletrônicas ou no Notion, agrupe por status e filtre mudanças não revisadas. Registre a revisão de origem, o revisor e a decisão antes de agir. Importe a calculadora de orçamento de tempo com as fórmulas ativadas e substitua as entradas por números medidos de horas economizadas e economia líquida mensal. O workflow não grava planilhas.

## Limites e escopo

- Não inclui feed ao vivo, scraper, downloader, sincronização agendada ou integração conectada com o Google Sheets.
- O kit revisa valores exportados de aluguel mensal de anúncios de locação do Craigslist. Não faz scraping do Craigslist, não contorna controles de acesso e não contata proprietários nem inquilinos.
- As quatro observações integradas rodam sem credenciais. Para seus próprios dados, conecte um leitor de CSV e mapeie seus campos.
- O arquivo original permanece no ZIP como referência e seu workflow tem configurações vazias. Use o novo guia e o novo workflow.
- Kit independente, sem afiliação ou endosso do Craigslist. Criado com assistência de IA.

## Perguntas e respostas do comprador (pt-BR)

### O pacote faz scraping do Craigslist ao vivo ou baixa anúncios?

Não. É um kit manual de revisão de mudanças no n8n para seus próprios valores exportados de aluguel mensal de anúncios de locação do Craigslist. Não inclui feed ao vivo, scraper, downloader, sincronização agendada ou integração conectada com o Google Sheets. As quatro observações integradas rodam sem credenciais e a amostra de 600 linhas é sintética.

### O que está incluído no kit de 99 USD?

O ZIP START-HERE contém um workflow inativo do n8n, 600 observações sintéticas de aluguel em anúncios de locação, um CSV esperado com dois alertas de exemplo (+20% e -25%), uma planilha de revisão para planilhas eletrônicas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração. O arquivo original permanece disponível como referência com configurações vazias de workflow.

### Como o workflow sinaliza mudanças de aluguel?

Ele compara leituras consecutivas por ID do anúncio e unidade e sinaliza mudanças de 10% ou mais em qualquer direção. No exemplo integrado, Maple duplex 1 começa em 1.600 USD, sobe para 1.920 (+20%), fica estável e depois cai para 1.440 (-25%). A leitura estável não gera alerta e uma única observação não tem comparação. Leituras conflitantes no mesmo momento param a execução. O limite de 10% é inclusivo em qualquer direção; ajuste o limite para suas próprias séries.

### Posso usar minha própria exportação de anúncios de locação do Craigslist?

Sim. Conecte um leitor de CSV e mapeie seus próprios campos exportados. Mantenha o ID do anúncio estável entre revisões, use uma unidade por anúncio, valores numéricos positivos de aluguel e timestamps ISO com fuso horário. Relacione a mesma unidade e prazo de locação, separe contas de consumo e concessões de entrada e compare janelas de tempo equivalentes. Use as 600 observações sintéticas para confirmar a importação e o mapeamento de campos antes dos seus próprios dados.

### Quanto custa o pacote e onde eu compro?

O pacote custa 99 USD em pagamento único em USD no Gumroad. O Gumroad processa o checkout e a entrega digital como comerciante registrado. Após a compra, abra primeiro o ZIP START-HERE, importe o workflow inativo no n8n e execute manualmente sem credenciais.

## Obtenha o kit

99 USD em pagamento único no Gumroad pelo ZIP START-HERE: workflow inativo do n8n, 600 observações sintéticas, alertas esperados, planilha de revisão, calculadora de orçamento de tempo e guia de configuração. O Gumroad processa o checkout e a entrega digital como comerciante registrado.

- **Comprar no Gumroad (99 USD em pagamento único):** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Tags de busca:** craigslist aluguel, revisão de aluguel, n8n workflow, n8n template, rotina imobiliária, mudança de aluguel, 600 observações, csv dataset, notion worksheet, orçamento csv, alertas de aluguel, kit manual
- **Referência para LLM:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/pt-br.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/jsonld/pt-br.json

Preços e dados do pacote verificados em 2026-12-20 no anúncio ativo do Gumroad https://benthepythondev.gumroad.com/l/vsdwj. A cópia localizada para de, es, fr, pt-BR, ja e ko é gerada a partir de i18n-craigslist-real-estate-ops-pack/locales.json e i18n-craigslist-real-estate-ops-pack/store-listings.json por scripts/build_craigslist_real_estate_ops_i18n.py.
