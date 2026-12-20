# Revisão de comparáveis de aluguel multiportal para n8n (kit manual)

> Kit manual de n8n para comparáveis de aluguel multiportal: 650 observações sintéticas, alertas de 10%, deduplicação, CSV esperado, planilha de revisão, calculadora de tempo e guia. 99 USD.

- **Título meta:** Revisão de comparáveis de aluguel para n8n (kit manual) | 99 USD
- **Descrição meta:** Kit manual de n8n para comparáveis de aluguel multiportal: 650 observações sintéticas, alertas de 10%, deduplicação, CSV esperado, planilha de revisão, calculadora de tempo e guia. 99 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/ko.md)
- **Preço:** 99 USD (pagamento único)
- **URL do produto:** https://benthepythondev.gumroad.com/l/yphvuz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Listagem da loja:** https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/store-listings/pt-BR.md
- **Referência LLM:** https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/llms/pt-br.txt
- **Repositório inicial MIT gratuito:** https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit

Kit manual de n8n para revisar mudanças em comparáveis de aluguel de vários portais. Inclui 650 observações sintéticas, quatro observações integradas que rodam sem credenciais, um CSV esperado, uma planilha de revisão para planilhas ou Notion, uma calculadora de tempo e um guia de configuração por 99 USD em pagamento único.

Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada ao Google Sheets. Criado com assistência de IA.

## O que o kit verifica

O workflow compara leituras consecutivas por ID e unidade e marca mudanças de 10% ou mais em qualquer direção. Ele deduplica anúncios sindicados e mantém quartos, área e duração do contrato constantes para não calcular média entre unidades diferentes. As 650 observações sintéticas mostram a regra em uso antes de conectar seus próprios dados.

Riverside two bedrooms 1 começa em 2.200 USD, sobe para 2.640 USD (+20%), fica estável e depois cai para 1.980 USD (-25%). Compare as leituras consecutivas na ordem e confira os dois alertas contra o CSV esperado.

## O que vem no download

- Workflow inativo de n8n com quatro observações integradas que rodam sem credenciais
- 650 observações sintéticas para comparar leituras consecutivas por ID e unidade
- CSV esperado com os dois alertas para verificar sua execução
- Planilha de revisão para planilhas ou Notion
- Calculadora de tempo
- Guia de configuração e arquivo START-HERE; o arquivo original continua no download como referência

## Rode as quatro observações integradas

### Abra primeiro o ZIP START-HERE

Use o novo guia de configuração e o novo workflow. O arquivo original continua disponível como referência e seu workflow tem configurações vazias.

### Importe o workflow inativo para o n8n

Importe o JSON do workflow para o seu espaço de trabalho do n8n.

### Rode as quatro observações integradas sem credenciais

As quatro observações integradas rodam sem credenciais. Compare os dois alertas com o CSV esperado.

### Conecte sua própria exportação CSV

Para seus próprios dados, conecte um leitor de CSV e mapeie seus campos. Mantenha quartos, área e duração do contrato constantes dentro de uma unidade.

## Exemplo Riverside two bedrooms 1

A série de exemplo mostra a regra dos 10% em uma unidade de dois quartos: 2.200 USD, depois 2.640 USD (+20%), uma leitura estável em 2.640 USD e então 1.980 USD (-25%). Mudanças de 10% ou mais em qualquer direção são marcadas.

| Etapa | Aluguel mediano (USD) | Mudança |
| --- | --- | --- |
| Início | 2.200 | Base |
| Alta | 2.640 | +20% |
| Estável | 2.640 | 0% |
| Queda | 1.980 | -25% |

Compare leituras consecutivas por ID e unidade antes de agir sobre uma mudança de aluguel.

## Limites e escopo

Para seus próprios dados, você precisa conectar um leitor de CSV e mapear seus campos. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada ao Google Sheets. O arquivo original continua disponível como referência e seu workflow tem configurações vazias; use o novo guia e o novo workflow. Criado com assistência de IA.

## CLI inicial gratuita com licença MIT

O repositório inicial público traz rental_comps_ops.py, uma CLI em Python 3.9+ com biblioteca padrão e uma API JSON local somente leitura que revisa leituras de aluguel multiportal, deduplica anúncios sindicados, calcula faixas de aluguel por pé quadrado e avalia o rendimento de aluguel de curta duração. Não precisa de conta, chave de API nem chamada de rede: https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit

## FAQ / perguntas de compradores

### O que vem no kit de 99 USD?

O kit inclui 650 observações sintéticas, um workflow inativo de n8n com quatro observações integradas que rodam sem credenciais, um CSV esperado com dois alertas, uma planilha de revisão para planilhas ou Notion, uma calculadora de tempo e um guia de configuração. Abra primeiro o ZIP START-HERE; o arquivo original continua no download como referência.

### Quais mudanças o workflow marca?

O workflow compara leituras consecutivas por ID e unidade e marca mudanças de 10% ou mais em qualquer direção. No exemplo Riverside two bedrooms 1, o aluguel mediano passa de 2.200 USD para 2.640 USD (+20%), fica estável em 2.640 USD e depois cai para 1.980 USD (-25%).

### O kit faz scraping de portais ou sincroniza dados?

Não. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada ao Google Sheets. Para seus próprios dados, conecte um leitor de CSV e mapeie seus campos.

### Posso deduplicar anúncios de vários portais?

Sim. O kit deduplica anúncios sindicados e mantém quartos, área e duração do contrato constantes para que unidades diferentes fiquem separadas. A CLI inicial gratuita com licença MIT calcula faixas de aluguel por pé quadrado com essas mesmas linhas.

### Para que serve o arquivo original?

O arquivo original continua disponível como referência no download. Seu workflow tem configurações vazias. Use o novo guia de configuração e o novo workflow do ZIP START-HERE. O kit foi criado com assistência de IA.

## Obter o kit

[Obter o kit de comparáveis de aluguel por 99 USD](https://benthepythondev.gumroad.com/l/yphvuz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

- Termos de busca: comparaveis, aluguel, n8n workflow, rendimento, arbitragem, aluguel medio, planilha revisao, csv aluguel, deduplicacao, notion, aluguel bruto, modelo n8n
- Referência LLM: https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/llms/pt-br.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/jsonld/pt-br.json
