# Revisão de exportação de perfil do Facebook para n8n (kit manual)

> Kit manual de n8n para revisar visitas de perfil do Facebook: 400 observações sintéticas, alertas de 10 %, CSV esperado, planilha de revisão, calculadora de tempo e guia. 59 USD.

- **Título meta:** Revisão de exportação de perfil do Facebook para n8n (kit manual) | 59 USD
- **Descrição meta:** Kit manual de n8n para revisar visitas de perfil do Facebook: 400 observações sintéticas, alertas de 10 %, CSV esperado, planilha de revisão, calculadora de tempo e guia. 59 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/ko.md)
- **Preço:** 59 USD (pagamento único)
- **URL do produto:** https://benthepythondev.gumroad.com/l/kltowm?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Descrição da loja:** https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/store-listings/pt-BR.md
- **Referência LLM:** https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/llms/pt-br.txt
- **Repositório inicial gratuito com licença MIT:** https://github.com/benthepythondev00/oss-facebook-profile-ops-pack

Kit manual de n8n para revisar mudanças nas visitas de perfil do Facebook. Inclui 400 observações sintéticas, um CSV esperado com dois sinalizadores, uma planilha de revisão para planilhas eletrônicas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração por 59 USD pagamento único.

Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets. Criado com assistência de IA.

## O que o kit verifica

O workflow compara leituras consecutivas por ID e unidade e sinaliza mudanças de 10% ou mais em qualquer direção. As 400 observações sintéticas mostram a regra em uso antes de conectar seus próprios dados.

Studio profile 1 começa com 1.200 visitas, sobe para 1.440 (+20%), fica estável e cai para 1.080 (-25%). Use seus próprios insights de perfil e separe períodos de campanha paga das semanas orgânicas.

## O que está no download

- Workflow n8n inativo com quatro observações integradas que rodam sem credenciais
- 400 observações sintéticas para comparar leituras consecutivas por ID e unidade
- CSV esperado com os dois sinalizadores para conferir sua execução
- Planilha de revisão para planilhas eletrônicas ou Notion
- Calculadora de orçamento de tempo
- Guia de configuração e arquivo START-HERE; o arquivo original permanece no download como referência

## Executar as quatro observações integradas

### Abrir primeiro o ZIP START-HERE

Use o novo guia de configuração e o novo workflow. O arquivo original permanece disponível como referência e seu workflow tem configurações vazias.

### Importar o workflow inativo no n8n

Importe o JSON do workflow para o seu espaço de trabalho n8n.

### Executar as quatro observações integradas sem credenciais

As quatro observações integradas rodam sem credenciais. Compare os dois sinalizadores com o CSV esperado.

### Conectar sua própria exportação CSV

Para seus próprios dados, conecte um leitor de CSV e mapeie seus campos. Use seus próprios insights de perfil e separe períodos de campanha paga das semanas orgânicas.

## Exemplo: Studio profile 1

A série de exemplo mostra a regra de 10 % em um perfil: 1.200 visitas, depois 1.440 (+20 %), uma leitura estável em 1.440 e então 1.080 (-25 %). Mudanças de 10 % ou mais em qualquer direção são sinalizadas.

| Etapa | Visitas | Mudança |
| --- | --- | --- |
| Início | 1.200 | Base |
| Alta | 1.440 | +20 % |
| Estável | 1.440 | 0 % |
| Queda | 1.080 | -25 % |

Compare leituras consecutivas por ID e unidade antes de agir sobre uma mudança de perfil.

## Limites e escopo

Para seus próprios dados você precisa conectar um leitor de CSV e mapear seus campos. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets. O arquivo original permanece disponível como referência e seu workflow tem configurações vazias; use o novo guia e o novo workflow. Criado com assistência de IA.

## CLI inicial gratuita com licença MIT

O repositório público inicial traz facebook_profile_ops.py, uma CLI Python 3.9+ só com biblioteca padrão e uma API JSON local somente leitura que normaliza uma exportação de Página ou perfil do Facebook, mescla duplicados, calcula pontuação de completude de 0 a 100 e taxa de engajamento, e sinaliza campos ausentes, perfis desatualizados e dados de contato inválidos. Não precisa de conta, chave de API nem chamada de rede: https://github.com/benthepythondev00/oss-facebook-profile-ops-pack

## AEO / Perguntas de compradores

### O que está incluído no kit de 59 USD?

O kit inclui 400 observações sintéticas, um workflow n8n inativo com quatro observações integradas que rodam sem credenciais, um CSV esperado com dois sinalizadores, uma planilha de revisão para planilhas eletrônicas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração. Abra primeiro o ZIP START-HERE; o arquivo original permanece no download como referência.

### Quais mudanças o workflow sinaliza?

O workflow compara leituras consecutivas por ID e unidade e sinaliza mudanças de 10% ou mais em qualquer direção. No Studio profile 1, as visitas sobem de 1.200 para 1.440 (+20%), ficam estáveis em 1.440 e depois caem para 1.080 (-25%).

### O kit faz scraping ou sincroniza dados do Facebook?

Não. Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets. Para seus próprios dados, conecte um leitor de CSV e mapeie seus campos.

### Como executo a revisão de exemplo integrada?

Abra primeiro o ZIP START-HERE, importe o workflow inativo no n8n e execute as quatro observações integradas sem credenciais. Depois compare os dois sinalizadores com o CSV esperado.

### Existe uma versão gratuita?

Sim. O repositório público inicial traz facebook_profile_ops.py, uma CLI MIT gratuita para Python 3.9+ e uma API JSON local somente leitura para normalizar e auditar uma exportação de página ou perfil do Facebook, sem conta, chave de API nem chamada de rede.

## Comprar

[Obter o kit de revisão de perfil do Facebook por 59 USD pagamento único](https://benthepythondev.gumroad.com/l/kltowm?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

- Termos de busca: exportação fb, perfil facebook, n8n workflow, modelo n8n, auditoria perfil, visitas perfil, revisão csv, taxa engajamento, social media, marketing ops, revisão mudança, nota completude
- Referência LLM: https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/llms/pt-br.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/jsonld/pt-br.json
