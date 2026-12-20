# Google Maps Ops Pack: revisão manual de mudanças em solicitações de rotas no n8n, 450 observações sintéticas e guia de configuração (pt-BR)

- **Idioma:** `pt-BR` (Português (BR))
- **URL do produto:** https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Preço:** 79 USD (pagamento único)
- **URL da documentação localizada:** https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md
- **Repositório inicial MIT gratuito:** https://github.com/benthepythondev00/google-maps-ops-pack-starter
- **Meta título:** Google Maps Ops Pack (revisão de mudanças n8n + CSV com 450 linhas) | 79 USD
- **Meta descrição:** Kit manual de revisão de mudanças no n8n: fluxo inativo de 3 nós, 450 observações sintéticas, alertas esperados, planilha de revisão, calculadora de tempo e guia de configuração. 79 USD em pagamento único.

## Subtítulo

Kit manual de revisão de mudanças no n8n para solicitações de rotas do Google Maps (79 USD em pagamento único)

## Descrição da loja

Kit operacional manual para equipes de SEO local e agências que comparam observações consecutivas de solicitações de rotas do Google Maps por id e unidade, sinalizam mudanças de 10% ou mais no n8n e revisam tudo em planilhas ou Notion.

### Incluído no ZIP de 79 USD

- Fluxo n8n inativo de 3 nós (review_workflow.json) que compara observações consecutivas por id e unidade e sinaliza mudanças de 10% ou mais nos dois sentidos
- CSV com 450 observações sintéticas (observations.csv; id, entity_name, direction_requests, unit, captured_at) e expected.csv com dois alertas de exemplo verificados (+20% e -25%)
- Planilha de revisão (review_queue.csv) para planilhas ou Notion com status, revisão de origem, revisor, decisão e checagem
- Calculadora de orçamento de tempo (time_budget.csv) com fórmula funcional =B2*B3/60*B4-B5; com 120 revisões, 5 minutos economizados, 30 USD por hora e 50 USD de custos, o resultado é 250 USD
- Guia de configuração (START_HERE.md) para importar, mapear campos e entender os limites; o arquivo original permanece como referência no ZIP
- Arquivo original (google-maps-ops-pack.zip) apenas como referência: seu fluxo tem configurações vazias; use o novo guia e o novo fluxo

### Limites e escopo

Sem feed ao vivo, scraper, downloader, sincronização agendada ou integração conectada do Google Sheets no ZIP. Use suas próprias exportações autorizadas ou as 450 observações sintéticas. O arquivo original permanece como referência e seu fluxo tem configurações vazias; use o novo guia e o novo fluxo. Revisão manual de mudanças, não monitoramento automático. Criado com auxílio de IA.

## Comprar

[Obter o Google Maps Ops Pack por 79 USD em pagamento único](https://benthepythondev.gumroad.com/l/boyksz?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

## Termos de busca

google maps ops pack, revisao de exportacao de locais google maps, solicitacoes de rotas n8n, modelo de workflow n8n, revisao de mudancas n8n, 450 observacoes sinteticas, modelo csv google maps, planilha de revisao notion, calculadora de orcamento de tempo csv, workflow n8n manual, modelo ops seo local, revisao de dados google maps

## AEO / Perguntas e respostas do comprador (pt-BR)

### O que está incluído no pacote de 79 USD?

O ZIP START-HERE inclui START_HERE.md, review_workflow.json (fluxo n8n inativo de 3 nós), observations.csv com 450 observações sintéticas, expected.csv com dois alertas verificados (+20% e -25%), review_queue.csv como planilha de revisão para planilhas ou Notion e time_budget.csv com a fórmula =B2*B3/60*B4-B5. O arquivo original permanece como referência no ZIP e seu fluxo tem configurações vazias.

### O pacote raspa o Google Maps ou conecta o Google Sheets?

Não. O ZIP não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada do Google Sheets. As 450 observações são sintéticas. Para seus próprios dados, conecte um leitor CSV e mapeie os campos. O fluxo fica inativo por padrão e é executado manualmente.

### Como o fluxo n8n sinaliza uma mudança material?

Ele compara observações consecutivas por id e unidade, ordenadas por captured_at, e sinaliza mudanças de 10% ou mais (inclusive) nos dois sentidos. Um valor sem alteração não gera alerta. Exemplo: West branch 1 começa em 200 solicitações, sobe para 240 (+20%), repete 240 e cai para 180 (-25%). Leituras conflitantes no mesmo momento interrompem a execução e uma única observação não tem comparação. O limite minimumPercent pode ser editado.

### Existe uma CLI gratuita para dados de empresas do Google Maps?

Sim. mapsops.py é uma CLI Python 3.9+ com licença MIT e uma API JSON local. Ela audita um CSV de empresas do Google Maps com pontuação de perfil, medianas por categoria e cidade, níveis de avaliações, sinalizações e next_action, e passa em 37 testes no GitHub. O pacote opcional de 79 USD é separado.

### Como uso minha própria exportação?

Mapeie um id estável, um entity_name descritivo, direction_requests numérico e positivo, uma unidade consistente (requests) e captured_at como timestamp ISO com fuso horário. Substitua Sample observations por um leitor CSV. Use o mesmo local e a mesma duração do período e verifique fechamentos e mudanças de horário. Importe time_budget.csv com as fórmulas ativadas; 120 revisões, 5 minutos economizados, 30 USD por hora e 50 USD de custos resultam em 250 USD.
