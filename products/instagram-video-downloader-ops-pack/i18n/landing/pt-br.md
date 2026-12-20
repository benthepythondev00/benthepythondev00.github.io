# Revise mudanças nas reproduções de vídeo do Instagram no n8n sem feed ao vivo

> Compare leituras consecutivas de reproduções de vídeo do Instagram por ID e unidade no n8n. 400 observações sintéticas, marcações esperadas, planilha de revisão, calculadora de orçamento de tempo e guia de configuração por 59 USD pagamento único.

- **Idioma:** `pt-BR` (Português (BR))
- **URL do produto:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Preço:** 59 USD (pagamento único)
- **Cópia de destino localizada:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/pt-br.md
- **Cópia de destino em inglês:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **Rascunho da listagem:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/store-listings/pt-BR.md
- **Referência LLM:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/pt-br.txt
- **Idiomas:** [English](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ko.md)

Um kit manual para equipes de redes sociais e analytics: importe o fluxo inativo de 3 nós no n8n, compare leituras consecutivas de reproduções de vídeo por ID e unidade, marque mudanças de 10% ou mais e trie em planilhas ou no Notion. A amostra de 400 linhas é sintética. Use sua própria exportação autorizada para revisões reais.

**59 USD pagamento único no Gumroad. As quatro observações integradas rodam sem credenciais e sem login no Instagram. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets.**

## O que o kit faz

Este kit manual revisa contagens exportadas de reproduções de vídeo do Instagram. O fluxo inativo do n8n compara leituras consecutivas por ID e unidade e marca mudanças de 10% ou mais em qualquer direção. O ZIP inclui uma amostra sintética de 400 linhas, duas marcações esperadas, uma planilha de revisão, uma calculadora de orçamento de tempo e um guia de configuração. Para exportações reais, conecte seu próprio leitor CSV e mapeie seus campos.

### Arquivos do ZIP START-HERE

- Fluxo n8n inativo de 3 nós (review_workflow.json) que compara leituras consecutivas por ID e unidade e marca mudanças de 10% ou mais em qualquer direção
- CSV com 400 observações sintéticas (observations.csv; id, entity_name, video_plays, unit, captured_at) e expected.csv com duas marcações de exemplo verificadas (+20% e -25%)
- Planilha de revisão (review_queue.csv) para triagem em planilhas ou no Notion
- Calculadora de orçamento de tempo (time_budget.csv) com fórmula funcional para horas economizadas e economia líquida mensal
- Guia de configuração (START_HERE.md) para importar, mapear campos e revisar limites; o arquivo original permanece no ZIP como referência
- O arquivo original permanece como referência; seu fluxo tem configurações vazias e você usa o novo guia e o novo fluxo em vez dele

## Exemplo resolvido: Studio reel 1

Studio reel 1 começa com 5.000 reproduções, sobe para 6.000 (+20%), fica estável e depois cai para 4.500 (-25%). As quatro observações integradas em review_workflow.json geram essas duas marcações, e expected.csv lista as mesmas duas marcações para comparação.

Para o observations.csv sintético completo de 400 linhas, espere 200 marcações em 100 séries com quatro leituras cada. Use seus próprios insights exportados no trabalho real, compare janelas de tempo iguais e separe as reproduções promovidas.

## Configure o fluxo

### Abra o ZIP START-HERE e importe o fluxo

Abra START_HERE.md primeiro. Importe review_workflow.json no n8n e execute o fluxo inativo manualmente. As quatro observações integradas rodam sem credenciais, sem login no Instagram e sem chamada de rede.

### Compare as duas marcações integradas

Execute o fluxo e abra o nó Flag material changes. Compare os dois itens de saída com expected.csv: +20% e -25% para Studio reel 1. A leitura estável não gera alerta, e o limite inclui 10% em qualquer direção. Edite minimumPercent no nó Code para mudar.

### Teste todas as 400 observações sintéticas

Substitua Sample observations por um leitor CSV que devolva um item por linha de observations.csv. Todas as 400 observações são sintéticas. Espere 200 marcações: duas por série em 100 séries com quatro leituras cada.

### Mapeie sua própria exportação

Conecte um leitor CSV e mapeie seus campos: id estável entre revisões, entity_name descritivo, video_plays positivo e numérico, unit consistente (plays) e captured_at um carimbo ISO com fuso horário. Converta antes os valores para a mesma unidade. Uma única observação não tem comparação e leituras conflitantes no mesmo instante param a execução. Compare janelas iguais e separe as reproduções promovidas.

### Trie com a planilha e o orçamento de tempo

Use review_queue.csv em planilhas ou no Notion, agrupe por status e filtre mudanças unreviewed. Registre a revisão de origem, o revisor e a decisão antes de agir. Importe time_budget.csv com as fórmulas ativadas e substitua B2 a B5 por dados medidos: 120 revisões, 5 minutos economizados cada, 30 USD por hora e 50 USD de custos retornam 250 USD. O fluxo não grava planilhas.

## Limites e escopo

- Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets.
- O kit revisa contagens exportadas de reproduções de vídeo. Não baixa vídeos do Instagram, não lê contas privadas e não contorna controles de acesso.
- As quatro observações integradas rodam sem credenciais. Para seus próprios dados, conecte um leitor CSV e mapeie seus campos.
- O arquivo original permanece no ZIP como referência e seu fluxo tem configurações vazias. Use o novo guia e o novo fluxo.
- Kit independente, sem afiliação ou endosso do Instagram ou da Meta. Criado com assistência de IA.

## Perguntas e respostas do comprador (pt-BR)

### O pacote baixa vídeos do Instagram ou coleta dados ao vivo?

Não. É um kit manual de revisão de mudanças no n8n para seus próprios insights exportados de reproduções de vídeo do Instagram. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets. As quatro observações integradas rodam sem credenciais e a amostra de 400 linhas é sintética.

### O que vem no kit de 59 USD?

O ZIP START-HERE contém um fluxo n8n inativo de 3 nós (review_workflow.json), 400 observações sintéticas (observations.csv), expected.csv com duas marcações de exemplo (+20% e -25%), uma planilha de revisão (review_queue.csv), uma calculadora de orçamento de tempo (time_budget.csv) e um guia de configuração (START_HERE.md). O arquivo original permanece disponível como referência com seu fluxo de configurações vazias.

### Como o fluxo marca mudanças?

Ele compara leituras consecutivas por ID e unidade e marca mudanças de 10% ou mais em qualquer direção. No exemplo integrado, Studio reel 1 começa com 5.000 reproduções, sobe para 6.000 (+20%), fica estável e depois cai para 4.500 (-25%). A leitura estável não gera alerta e uma única observação não tem comparação. Leituras conflitantes no mesmo instante param a execução. Edite minimumPercent no nó Flag material changes para mudar o limite inclusivo.

### Posso usar minha própria exportação de insights de vídeo do Instagram?

Sim. Conecte um leitor CSV e mapeie seus campos para id, entity_name, video_plays, unit e captured_at. Mantenha id estável entre revisões, entity_name descritivo, video_plays positivo e numérico, unit consistente (plays) e captured_at um carimbo ISO com fuso horário. Compare janelas de tempo iguais e separe as reproduções promovidas. Para o teste sintético completo de 400 linhas, espere 200 marcações. A calculadora de orçamento de tempo começa em 120 revisões, 0 minutos economizados, 30 USD por hora e 0 USD de despesas com a fórmula =B2*B3/60*B4-B5; com 5 minutos economizados e 50 USD de custos, retorna 250 USD.

### Quanto custa o pacote e onde comprar?

O pacote custa 59 USD pagamento único no Gumroad. O Gumroad cuida do pagamento e da entrega digital como merchant of record. Após a compra, abra primeiro o ZIP START-HERE, importe review_workflow.json no n8n e execute manualmente sem credenciais.

## Obtenha o kit

59 USD pagamento único no Gumroad pelo ZIP START-HERE: fluxo inativo de 3 nós no n8n, 400 observações sintéticas, marcações esperadas, planilha de revisão, calculadora de orçamento de tempo e guia de configuração. O Gumroad cuida do pagamento e da entrega digital como merchant of record.

- **Comprar no Gumroad (59 USD pagamento único):** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Ler a versão em inglês:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md

Preços e dados do pacote verificados em 2026-12-20 na listagem ativa do Gumroad https://benthepythondev.gumroad.com/l/hngpcu. As cópias localizadas para de, es, fr, pt-BR, ja e ko são geradas de i18n/locales.json e i18n/store-listings.json por scripts/build_i18n_docs.py.
