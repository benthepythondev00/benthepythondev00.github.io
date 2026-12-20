# Revisão do backlog de intake jurídico para n8n (kit manual)

> Revisão manual de mudanças do backlog de intake jurídico para n8n: 400 observações sintéticas, alertas de 10%, CSV esperado, planilha de revisão e guia. 129 USD.

- **Título meta:** Revisão do backlog de intake jurídico para n8n (kit manual) | 129 USD
- **Descrição meta:** Revisão manual de mudanças do backlog de intake jurídico para n8n: 400 observações sintéticas, alertas de 10%, CSV esperado, planilha de revisão e guia. 129 USD.
- **Idiomas:** [English](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ko.md)
- **Preço:** 129 USD (pagamento único)
- **URL do produto:** https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR
- **Ficha da loja:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/store-listings/pt-BR.md
- **Referência LLM:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/llms/pt-br.txt
- **Repositório inicial gratuito com licença MIT:** https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

Kit manual de n8n para revisar mudanças do backlog de intake jurídico. Inclui 400 observações sintéticas, quatro observações integradas que funcionam sem credenciais, um CSV esperado, uma planilha de revisão para planilhas eletrônicas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração por 129 USD, pagamento único.

Não inclui feed ao vivo, scraper, downloader, sincronização agendada nem integração conectada com Google Sheets. Criado com auxílio de IA.

## O que o kit verifica

O workflow compara contagens consecutivas de revisões pendentes por ID e unidade e sinaliza mudanças de 10% ou mais em qualquer direção. Cada linha precisa de um id estável, um entity_name descritivo, um pending_reviews positivo, uma unit consistente como cases e um captured_at em ISO com fuso horário. As 400 observações sintéticas mostram a regra em uso antes de conectar seus próprios dados.

Intake team 1 começa com 60 casos, sobe para 72 (+20%), fica estável em 72 e depois cai para 54 (-25%). A leitura estável não gera alerta. Compare leituras consecutivas em ordem e confira os dois alertas contra o CSV esperado.

## O que vem no download

- Workflow n8n inativo (review_workflow.json) com quatro observações integradas que funcionam sem credenciais
- 400 observações sintéticas para comparar contagens consecutivas de pending_reviews por ID e unidade (200 alertas esperados)
- CSV esperado com os dois alertas para conferir a execução
- Planilha de revisão (review_queue.csv) para planilhas eletrônicas ou Notion
- Calculadora de orçamento de tempo (time_budget.csv, fórmula net_usd =B2*B3/60*B4-B5)
- Guia de configuração e arquivo START-HERE; o arquivo original fica no download como referência

## Executar as quatro observações integradas

### Abra primeiro o ZIP START-HERE

Use o novo guia START_HERE.md e review_workflow.json. O arquivo original continua disponível como referência, seu agendamento fica desativado e seu workflow tem configurações vazias.

### Importe o workflow inativo para o n8n

Importe review_workflow.json para seu espaço de trabalho n8n. Ele contém Run example, Sample observations e Flag material changes.

### Execute as quatro observações integradas sem credenciais

Execute o workflow manualmente. As quatro observações integradas geram dois alertas para comparar com expected.csv. O limite é inclusivo e pode ser alterado em minimumPercent dentro de Flag material changes.

### Conecte seu próprio export CSV agregado

Para seus próprios dados, substitua Sample observations por um leitor CSV que retorne um item por linha. Mantenha id estável entre revisões, unit consistente (cases), pending_reviews positivo e numérico, e captured_at como timestamp ISO com fuso horário. Converta primeiro os valores para a mesma unidade. Use apenas totais anônimos e exclua identificadores de clientes ou pacientes.

## Exemplo de Intake team 1

A série de exemplo mostra a regra de 10% em uma fila de intake: 60 casos pendentes, depois 72 (+20%), uma leitura estável em 72 e então 54 (-25%). Mudanças de 10% ou mais em qualquer direção são sinalizadas e a leitura estável não gera alerta.

| Etapa | Revisões pendentes | Mudança |
| --- | --- | --- |
| Início | 60 | Base |
| Alta | 72 | +20% |
| Estável | 72 | 0% |
| Queda | 54 | -25% |

Use apenas totais anônimos, verifique equipe e idade da fila antes de redistribuir revisões e compare períodos com volume de intake semelhante. O limite é inclusivo e pode ser alterado em minimumPercent dentro de Flag material changes.

## Limites e escopo

Para seus próprios dados você precisa conectar um leitor CSV e mapear seus campos. Não inclui feed ao vivo, downloader de terceiros, sincronização agendada nem escrita em planilha. Uma única observação não tem comparação e leituras conflitantes no mesmo momento param a execução. O arquivo original continua disponível como referência e seu workflow tem configurações vazias; use o novo guia e o novo workflow. Use apenas totais agregados anônimos e exclua identificadores de clientes ou pacientes. Criado com auxílio de IA.

## CLI inicial gratuita com licença MIT

O repositório público inicial traz intakeops.py, uma CLI gratuita Python 3.9+ só com biblioteca padrão e uma API JSON local somente leitura. Ela valida observações do backlog de intake jurídico em CSV ou JSON, compara leituras consecutivas por id e unidade, sinaliza mudanças de 10% ou mais em qualquer direção, encaminha envios incompletos de intake de casos para Duplicate, Form, Assign ou Review e resolve uma planilha de orçamento de tempo por referências de células. Não precisa de conta, chave de API nem chamada de rede: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

## FAQ de AEO / comprador

### O que está incluído no kit de 129 USD?

O kit inclui 400 observações sintéticas, um workflow n8n inativo com quatro observações integradas que funcionam sem credenciais, um CSV esperado com dois alertas, uma planilha de revisão para planilhas eletrônicas ou Notion, uma calculadora de orçamento de tempo e um guia de configuração. Abra primeiro o ZIP START-HERE; o arquivo original fica no download como referência.

### Quais mudanças o workflow sinaliza?

Ele compara contagens consecutivas de pending_reviews por ID e unidade e sinaliza mudanças de 10% ou mais em qualquer direção. Intake team 1 sobe de 60 para 72 casos (+20%), fica estável em 72 e depois cai para 54 (-25%). A leitura estável não gera alerta.

### O que cada linha de observação precisa?

Cada linha precisa de um id estável, um entity_name descritivo, uma contagem pending_reviews positiva, uma unit consistente como cases e um captured_at ISO com fuso horário. Converta primeiro os valores para a mesma unidade. Uma única observação não tem comparação e leituras conflitantes no mesmo momento param a execução.

### O kit extrai dados, sincroniza agendamentos ou grava no Google Sheets?

Não. Nenhum feed ao vivo, download de terceiros, agendamento ou gravação em planilha está configurado. Conecte um leitor CSV e mapeie seus campos. O arquivo original continua para referência e seu agendamento está desativado com configurações vazias no workflow. Use apenas totais anônimos.

### Como testar o workflow com as observações sintéticas?

Abra primeiro o ZIP START-HERE, importe review_workflow.json para o n8n e execute o workflow manualmente sem credenciais. As quatro observações integradas geram dois alertas para comparar com expected.csv. Para um teste maior, substitua Sample observations por um leitor CSV sobre observations.csv; as 400 observações são sintéticas e 200 alertas são esperados. A fórmula opcional do CSV de orçamento de tempo =B2*B3/60*B4-B5 retorna 250 USD para 120 revisões, 5 minutos economizados cada, 30 USD/hora e 50 USD de custos.

### Existe uma versão gratuita?

Sim. O repositório público inicial traz intakeops.py, uma CLI MIT gratuita para Python 3.9+ e uma API JSON local somente leitura que valida observações do backlog de intake jurídico em CSV ou JSON e sinaliza mudanças de 10%, sem conta, chave de API nem chamada de rede: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

## Obter o kit

[Obter o kit de revisão do backlog de intake jurídico por 129 USD, pagamento único](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=pt-BR)

- Tags de busca: intake jurídico, intake escritório, n8n workflow, legal ops, csv dataset, revisão de backlog, operações legais, revisão de dados, modelo n8n, kit automação, modelo de dados, pack ops b2b
- Referência LLM: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/llms/pt-br.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/jsonld/pt-br.json
