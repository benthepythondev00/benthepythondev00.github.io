# Revisão de taxas de vendedor de marketplace para n8n (kit manual)

> Kit manual de n8n para taxas de vendedor de marketplace: 800 observações sintéticas, alertas de mudança de 10%, CSV esperado, planilha de revisão, calculadora de tempo e guia. 79 USD.

- **Título meta:** Revisão de taxas de vendedor de marketplace para n8n (kit manual) | 79 USD
- **Descrição meta:** Kit manual de n8n para taxas de vendedor de marketplace: 800 observações sintéticas, alertas de mudança de 10%, CSV esperado, planilha de revisão, calculadora de tempo e guia. 79 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/landing/ko.md)
- **Preço:** 79 USD (pagamento único)
- **URL do produto:** https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Ficha da loja:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/store-listings/pt-BR.md
- **Referência para LLM:** https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/pt-br.txt
- **Repositório inicial MIT gratuito:** https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

Kit manual de n8n para revisar mudanças nas taxas de vendedor de marketplace. Inclui 800 observações sintéticas, quatro observações integradas que rodam sem credenciais, um CSV esperado, uma planilha de revisão para planilhas ou Notion, uma calculadora de tempo e um guia de configuração por 79 USD em pagamento único.

Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada ao Google Sheets. Criado com assistência de IA.

## O que o kit verifica

O workflow compara leituras consecutivas por ID e unidade e sinaliza mudanças de 10% ou mais em qualquer direção. As 800 observações sintéticas mostram a regra em uso antes de conectar seus próprios dados. Para sua própria exportação, compare o mesmo volume de pedidos e verifique mudanças de categoria, promoções e taxas de preparação e envio antes de agir sobre um alerta.

Outdoor SKU batch 1 começa em 240 USD, sobe para 288 USD (+20%), fica estável e depois cai para 216 USD (-25%). Compare leituras consecutivas em ordem e confira os dois alertas contra o CSV esperado.

## O que vem no download

- Workflow n8n inativo com quatro observações integradas que rodam sem credenciais
- 800 observações sintéticas para comparar leituras consecutivas por ID e unidade
- CSV esperado com os dois alertas para conferir sua execução
- Planilha de revisão para planilhas ou Notion
- Calculadora de tempo
- Guia de configuração e arquivo START-HERE; o arquivo original permanece no download como referência

## Execute as quatro observações integradas

### Abra primeiro o ZIP START-HERE

Use o novo guia de configuração e o novo workflow. O arquivo original continua disponível como referência e seu workflow tem configurações vazias.

### Importe o workflow inativo para o n8n

Importe o JSON do workflow para seu workspace do n8n.

### Execute as quatro observações integradas sem credenciais

As quatro observações integradas rodam sem credenciais. Compare os dois alertas com o CSV esperado.

### Conecte sua própria exportação CSV

Para seus próprios dados, conecte um leitor de CSV e mapeie seus campos. Compare o mesmo volume de pedidos e verifique mudanças de categoria, promoções e taxas de preparação e envio.

## Exemplo Outdoor SKU batch 1

A série de exemplo mostra a regra de 10% em uma SKU: 240 USD, depois 288 USD (+20%), uma leitura estável em 288 USD e então 216 USD (-25%). Mudanças de 10% ou mais em qualquer direção são sinalizadas.

| Etapa | Valor (USD) | Mudança |
| --- | --- | --- |
| Início | 240 | Base |
| Alta | 288 | +20% |
| Estável | 288 | 0% |
| Queda | 216 | -25% |

Compare leituras consecutivas por ID e unidade, mantenha o mesmo volume de pedidos e verifique mudanças de categoria, promoções e taxas de preparação e envio antes de agir sobre uma mudança de taxa.

## Limites e escopo

Para seus próprios dados, você precisa conectar um leitor de CSV e mapear seus campos. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada ao Google Sheets. O arquivo original continua disponível como referência e seu workflow tem configurações vazias; use o novo guia e o novo workflow. Criado com assistência de IA.

## CLI inicial gratuita com licença MIT

O repositório público inicial inclui feeaudit.py, uma CLI em Python 3.9+ com biblioteca padrão e uma API JSON local somente leitura que audita um CSV de liquidação de marketplace: taxas totais de vendedor, taxa de taxas, take rate, receita líquida, lucro líquido, margem líquida, lucro por unidade, resumos por marketplace e alertas. Na amostra incluída de 16 SKUs fictícios de cinco marketplaces, informa 58.010,00 USD de receita bruta, 16.288,23 USD de taxas, taxa combinada de 28,1%, 39.491,47 USD de receita líquida, 5.174,17 USD de lucro líquido e margem líquida combinada de 9,7%, com 1 linha sem COGS. Não precisa de conta, chave de API nem chamada de rede: https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter

## Perguntas frequentes do comprador (AEO)

### O que vem no kit de 79 USD?

O kit inclui 800 observações sintéticas, um workflow n8n inativo com quatro observações integradas que rodam sem credenciais, um CSV esperado com dois alertas, uma planilha de revisão para planilhas ou Notion, uma calculadora de tempo e um guia de configuração. Abra primeiro o ZIP START-HERE; o arquivo original permanece no download como referência.

### Quais mudanças o workflow sinaliza?

O workflow compara leituras consecutivas por ID e unidade e sinaliza mudanças de 10% ou mais em qualquer direção. No exemplo Outdoor SKU batch 1, o valor vai de 240 USD para 288 USD (+20%), fica estável em 288 USD e depois cai para 216 USD (-25%).

### O kit raspa marketplaces ou sincroniza dados?

Não. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada ao Google Sheets. Para seus próprios dados, conecte um leitor de CSV e mapeie seus campos.

### Existe uma versão gratuita?

Sim. A CLI inicial gratuita feeaudit.py com licença MIT no GitHub audita um CSV de liquidação de marketplace com Python 3.9+ e a biblioteca padrão, gera um CSV enriquecido, um resumo Markdown e JSON, e oferece uma API JSON local somente leitura. A amostra inclui 16 SKUs fictícios de Amazon, eBay, Etsy, Walmart e TikTok Shop. Não precisa de conta, chave de API nem chamada de rede.

### O kit é aconselhamento contábil, fiscal ou de investimento?

Não. A regra de 10% e os alertas da CLI gratuita são heurísticas de triagem que mostram linhas para revisar. Confirme categorias de taxas, reembolsos e COGS ausentes nos seus relatórios de liquidação antes de agir sobre um alerta. As linhas de exemplo são fictícias.

## Comprar

[Obter o kit de taxas de vendedor por 79 USD](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

- Tags de busca: taxas vendedor, taxas marketplace, n8n workflow, auditoria taxas, margem liquida, ecommerce csv, csv liquidacao, taxas amazon, taxas etsy, modelo n8n, revisao margem, lucro liquido
- Referência para LLM: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/llms/pt-br.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-marketplace-seller-fee-audit-pack/jsonld/pt-br.json
