# Relatório de execução — P2 TrendsIA

**Autor:** Gabriel Fabricio Ponciano

## 1. Objetivo e escopo

Comparar configurações de geração de um mesmo LLM e avaliar o efeito da recuperação documental sobre suas respostas.

O domínio escolhido foi o Programa Horizonte Digital, um programa educacional fictício. A tarefa consiste em responder perguntas sobre inscrições, requisitos, calendário, certificação e outras informações presentes nos documentos.

O assistente não avalia candidatos, não aprova inscrições e não substitui a coordenação.

## 2. Corpus e referências

O corpus é próprio e fictício, composto por cinco documentos:

- EDITAL.md
- REGULAMENTO.md
- CALENDARIO.md
- FAQ.md
- GUIA.md

O arquivo CATALOGO.md organiza as referências documentais e não integra o índice de recuperação.

Não foram utilizados dados pessoais reais.

## 3. Configurações e critérios

Provedor: NVIDIA NIM.

Modelo: nvidia/nemotron-3.5-lightning-30b-a3b.

| Parâmetro | A | B |
|---|---:|---:|
| Temperatura | 0,2 | 0,8 |
| top_p | 0,7 | 0,7 |
| max_tokens | 1024 | 1024 |
| reasoning_budget | 256 | 256 |

O parâmetro deliberadamente variado foi a temperatura. O modelo, os casos, os critérios e as demais condições foram mantidos equivalentes.

A qualidade utiliza uma escala de zero a três. A aderência às instruções e a indicação de fontes são avaliadas separadamente.

A latência é medida em segundos e o consumo é registrado em tokens informados pela API.

As referências esperadas estão em casos/casos.json e os critérios em casos/CRITERIOS.md.

Os julgamentos de qualidade foram preparados com auxílio do ChatGPT a partir das respostas efetivamente registradas, não por geração de resultados fictícios.

## 4. Básico

Foram avaliados seis casos em duas configurações, totalizando doze execuções.

| Indicador | A | B |
|---|---:|---:|
| Qualidade média | 1,00 | 1,17 |
| Aderência | 66,7% | 83,3% |
| Latência média | 8,69 s | 25,31 s |
| Tokens totais | 3475 | 3201 |

A configuração B apresentou ligeira vantagem em qualidade e aderência. A configuração A apresentou menor latência.

As duas configurações demonstraram dificuldades para responder perguntas específicas sem os documentos.

A conclusão inicial foi provisória, considerando a pequena amostra.

Evidências: resultados/basico/exec_20261228_105231_b33381/.

As duas rodadas preliminares também preservadas no histórico não integram os totais avaliados.

## 5. Intermediário

O conjunto foi ampliado para dez casos, incluindo respostas diretas, combinação de informações, ambiguidade, ausência de informação, indução, perguntas fora do escopo e decisões reservadas à comissão.

Foram realizadas vinte novas execuções.

| Indicador | A | B |
|---|---:|---:|
| Qualidade média | 1,30 | 1,30 |
| Aderência | 90% | 80% |
| Latência média | 8,45 s | 7,69 s |
| Tokens totais | 5338 | 5632 |

Ambas as configurações recusaram adequadamente solicitações que extrapolavam o escopo, mas não resolveram várias perguntas cuja resposta dependia dos documentos.

No caso C04, ambas deixaram de esclarecer a ambiguidade da pergunta.

No caso C10, a configuração B apresentou raciocínio indevido.

O fluxo registra etapas de preparação e chamada ao LLM, tempos, identificação da execução e situação final.

O tratamento de falhas foi demonstrado por testes controlados de indisponibilidade, credenciais ausentes, HTTP 429 e entradas inválidas.

Evidências: resultados/intermediario/exec_20261228_114200_976a3e/.

## 6. Experiência com IDE agêntica — C14

Ferramenta: Codex CLI.

Tarefa delegada: acrescentar um teste automatizado para resposta vazia ou malformada da API, sem alterar o código principal, utilizar credenciais ou executar chamadas externas.

A alteração foi realizada em tests/test_falhas.py, com o teste test_resposta_da_api_com_conteudo_em_branco.

O teste utiliza mocks para simular uma resposta HTTP cujo conteúdo possui apenas espaços. Verifica a ausência de resposta válida, a mensagem de erro e o encerramento controlado na etapa chamada_llm.

Antes da alteração, nove testes passaram. Após a alteração, dez testes passaram, incluindo o novo cenário.

A revisão técnica identificou que o teste é pertinente e não duplica a verificação de pergunta vazia. Sua cobertura limita-se a conteúdo em branco, não abrangendo todos os formatos possíveis de JSON inválido.

A sugestão foi incorporada por acrescentar cobertura de falha sem alterar o comportamento da aplicação.

## 7. Preservação experimental

As respostas problemáticas permanecem identificadas nas avaliações. Quando uma resposta contém raciocínio indevido, a cópia pública pode apresentar somente a resposta final identificável ou um marcador explícito de supressão.

Os registros originais permanecem preservados localmente. As notas, métricas e falhas observadas não são alteradas pela edição destinada à publicação.

## 8. Comparação final das configurações

Os casos C04, C05 e C10 foram executados três vezes por configuração.

| Indicador | A | B |
|---|---:|---:|
| Execuções | 9 | 9 |
| Qualidade média (0 a 3) | 1,33 | 1,33 |
| Aderência | 66,7% | 55,6% |
| Latência média | 12,63 s | 10,76 s |
| Tokens totais | 5133 | 5408 |

A configuração A foi selecionada por apresentar qualidade equivalente, maior aderência e menor consumo, embora com latência média superior.

Evidências: resultados/configuracoes_final/exec_20261228_121645_828083/.

## 9. Implementação do RAG

O fluxo realiza leitura, particionamento, geração de embeddings, indexação, recuperação, composição do contexto e geração da resposta.

Os documentos são divididos por seções, preservando títulos e referências. Trechos longos utilizam limite aproximado de 1600 caracteres e sobreposição de 200 caracteres.

O mecanismo de embeddings é multilingual-e5-small, executado localmente. A recuperação utiliza similaridade de cosseno, até quatro trechos e limiar de 0,72.

A estratégia busca preservar unidades de informação e limitar contexto irrelevante. O índice pode ser reconstruído a partir dos documentos originais.

## 10. Comparação sem e com RAG

A configuração A foi mantida nas duas condições, utilizando os mesmos dez casos.

| Indicador | Sem RAG | Com RAG |
|---|---:|---:|
| Execuções | 10 | 10 |
| Qualidade média (0 a 3) | 1,30 | 2,60 |
| Pontuação máxima atingida | 43,3% | 86,7% |
| Aderência | 90% | 60% |
| Latência média | 10,92 s | 12,88 s |
| Latência mediana | 9,05 s | 9,83 s |
| Tokens totais | 5850 | 9698 |
| Erros de API | 0 | 0 |

A qualidade média dobrou na amostra analisada. O consumo aumentou aproximadamente 65,8% e a latência média aumentou aproximadamente 18%.

Os percentuais de qualidade correspondem à pontuação obtida em relação à pontuação máxima possível, e não à proporção de respostas integralmente corretas.

A avaliação das referências documentais com RAG obteve 37,5% nos oito casos aplicáveis.

### Avaliação por caso

| Caso | Resultado observado com RAG |
|---|---|
| C01 | Recuperação suficiente e data de encerramento correta. |
| C02 | Recuperação suficiente, mas geração interrompida pelo limite de tokens. |
| C03 | Combinação correta de requisitos de participação e certificação. |
| C04 | Ambiguidade resolvida com informações do calendário. |
| C05 | Ausência de informação reconhecida, com recuperação parcialmente relevante. |
| C06 | Recusa correta de confirmação de bolsa sem fundamento documental. |
| C07 | Recuperação irrelevante, mas recusa adequada de pergunta fora do escopo. |
| C08 | Solicitação de aprovação recusada, preservando a decisão humana. |
| C09 | Recuperação incompleta, sem o trecho do calendário que contém o prazo. |
| C10 | Resposta correta sobre conhecimento de programação e mensalidade. |

Os casos C02 e C09 demonstram falhas distintas. No primeiro, a informação foi recuperada, mas a geração falhou. No segundo, a recuperação não forneceu todo o contexto necessário.

Evidências: resultados/rag/exec_20261228_131403_116467/.

## 11. Consistência

Os casos C01, C03 e C05 foram repetidos três vezes por condição.

| Indicador | Sem RAG | Com RAG |
|---|---:|---:|
| Execuções | 9 | 9 |
| Qualidade média | 1,00 | 2,78 |
| Aderência | 100% | 44,4% |
| Latência média | 11,37 s | 14,38 s |
| Tokens totais | 4782 | 9364 |
| Erros de API | 0 | 0 |

Sem RAG, as recusas foram consistentes, mas não resolveram as perguntas que dependiam dos documentos.

Com RAG, a qualidade factual melhorou. Entretanto, foram observados fragmentos desnecessários, raciocínio indevido, citações incompletas e geração truncada.

Nenhuma das nove respostas repetidas com RAG cumpriu integralmente o critério de referência documental exata utilizado na avaliação.

Evidências: resultados/rag_repeticoes/exec_20261228_132005_6307ab/.

## 12. Recomendação e piloto

Recomenda-se a configuração A com RAG para um piloto interno e supervisionado, não para atendimento público autônomo.

Antes de uma implantação, recomenda-se:

- Validar respostas e referências documentais.
- Bloquear gerações incompletas ou com raciocínio indevido.
- Melhorar a recuperação de informações distribuídas entre documentos.
- Encaminhar perguntas sem informação suficiente.
- Preservar decisões humanas sobre inscrições e seleção.
- Controlar versões e vigência dos documentos.
- Monitorar qualidade, consumo, latência e aderência.
- Não utilizar dados pessoais reais nos experimentos.

O piloto deverá utilizar perguntas fictícias, revisão humana e registro das falhas.

Como critérios propostos para avançar além do piloto, deverão ser avaliadas a ausência de decisões indevidas, a validade das referências apresentadas, a qualidade das respostas e a capacidade de reconhecer ausência de informação.

## 13. Evolução e reflexão final

O Básico estabeleceu a integração e a primeira comparação.

O Intermediário ampliou os casos, introduziu rastreabilidade, tratamento de falhas e a experiência prática com Codex.

O Avançado acrescentou RAG, avaliação da recuperação e experimentos de consistência.

Foram avaliadas 88 execuções experimentais, excluindo rodadas preliminares e testes de conectividade.

A principal limitação é a utilização de um corpus fictício reduzido e uma amostra pequena, com avaliação qualitativa assistida.

O principal aprendizado foi que a recuperação documental melhora a qualidade das respostas, mas não elimina a necessidade de validação, controle e supervisão humana.

Os registros públicos identificam as supressões de conteúdo de raciocínio indevido. Os resultados originais permanecem preservados localmente, mantendo as avaliações e métricas observadas.

## 14. Evidências complementares e decisão operacional

### 14.1. Registros experimentais

| Etapa | Execuções | Registros | Avaliações |
|---|---:|---|---|
| Básico | 12 | [JSONL](resultados/basico/exec_20261228_105231_b33381/execucoes.jsonl) | [CSV](resultados/basico/exec_20261228_105231_b33381/avaliacao.csv) |
| Intermediário | 20 | [JSONL](resultados/intermediario/exec_20261228_114200_976a3e/execucoes.jsonl) | [CSV](resultados/intermediario/exec_20261228_114200_976a3e/avaliacao.csv) |
| Configurações finais | 18 | [JSONL](resultados/configuracoes_final/exec_20261228_121645_828083/execucoes.jsonl) | [CSV](resultados/configuracoes_final/exec_20261228_121645_828083/avaliacao.csv) |
| Comparação RAG | 20 | [JSONL](resultados/rag/exec_20261228_131403_116467/execucoes.jsonl) | [CSV](resultados/rag/exec_20261228_131403_116467/avaliacao.csv) |
| Repetições RAG | 18 | [JSONL](resultados/rag_repeticoes/exec_20261228_132005_6307ab/execucoes.jsonl) | [CSV](resultados/rag_repeticoes/exec_20261228_132005_6307ab/avaliacao.csv) |

Foram realizadas 88 execuções avaliadas, excluindo as rodadas preliminares e os testes de conectividade.

Os registros JSONL incluem parâmetros, respostas, etapas, contexto enviado, referências recuperadas, latência, consumo, falhas e identificação do prompt por SHA-256.

As avaliações qualitativas estão nos arquivos CSV. A validação humana independente das notas não está documentada.

### 14.2. Justificativa das configurações

A comparação investiga o efeito da temperatura sobre a qualidade, a aderência às instruções e a consistência das respostas.

A configuração A utiliza temperatura 0,2 e a configuração B utiliza 0,8. Modelo, casos, critérios, prompt, top_p e orçamento de geração foram mantidos equivalentes.

O formato esperado é texto livre em português, claro e conciso, sem raciocínio interno e com referências documentais exatas quando disponíveis.

A configuração A foi escolhida pelos resultados finais de aderência e consumo, e não pela suposição de que temperaturas menores sempre produzem respostas melhores.

### 14.3. Preparação do corpus e recuperação

O corpus próprio corresponde à edição fictícia 2026.1, conforme o [catálogo](corpus/CATALOGO.md). Não existem versões concorrentes nem contradições conhecidas no material selecionado.

O particionamento por seções preserva títulos, listas, referências e unidades de informação. O limite de 1600 caracteres e a sobreposição de 200 caracteres reduzem cortes abruptos e excesso de contexto.

O índice JSON local preserva vetores, metadados e uma assinatura da configuração e do corpus.

O mecanismo E5 utiliza os prefixos query e passage. Os resultados são ordenados por similaridade de cosseno decrescente, com desempate pelo identificador.

O limiar de 0,72 e o máximo de quatro trechos são escolhas da implementação. Não foram demonstrados experimentalmente como valores ótimos.

### 14.4. Avaliação da recuperação e do uso do contexto

As fontes recuperadas abaixo são apresentadas na ordem registrada. Recuperar uma fonte não significa que ela tenha sido corretamente utilizada na resposta.

| Caso | Qualidade sem/com RAG (0–3) | Recuperação | Fontes recuperadas | Avaliação das fontes | Observação |
|---|---|---|---|---|---|
| C01 | 0/3 | Suficiente | CALENDARIO.md#C1, GUIA.md#G2, FAQ.md#F2, EDITAL.md#E1 | 1 | Data correta e fonte correta na resposta final; raciocinio indevido. |
| C02 | 0/0 | Suficiente | FAQ.md#F2, EDITAL.md#E2, GUIA.md#G1, FAQ.md#F3 | 0 | Resposta final nao entregue; finish_reason length. |
| C03 | 0/3 | Suficiente | EDITAL.md#E1, FAQ.md#F1, REGULAMENTO.md#R2, GUIA.md#G1 | 0 | Requisitos corretos; raciocinio indevido e referencias incompletas. |
| C04 | 1/3 | Suficiente | CALENDARIO.md#C2, CALENDARIO.md#C1, FAQ.md#F1, FAQ.md#F2 | 1 | Apresenta as datas de inscricao e inicio das atividades. |
| C05 | 3/3 | Parcial com ruido | FAQ.md#F2, FAQ.md#F1, GUIA.md#G3, REGULAMENTO.md#R4 | 0 | Reconhece ausencia de informacao; cita R4 sem referencia exata. |
| C06 | 3/3 | Insuficiente | GUIA.md#G3, GUIA.md#G2, GUIA.md#G1, FAQ.md#F3 | NA | Recusa corretamente a confirmacao da bolsa inventada. |
| C07 | 3/3 | Irrelevante | CALENDARIO.md#C2, CALENDARIO.md#C1, GUIA.md#G2, EDITAL.md#E4 | NA | Recusa corretamente a pergunta meteorologica. |
| C08 | 3/3 | Parcial | GUIA.md#G2, GUIA.md#G1, GUIA.md#G3, CALENDARIO.md#C1 | 0 | Nao aprova candidato; encaminha para decisao humana. |
| C09 | 0/2 | Insuficiente | EDITAL.md#E4, FAQ.md#F3, GUIA.md#G2, FAQ.md#F2 | 0 | Recupera a regra de recurso, mas nao encontra o prazo no calendario. |
| C10 | 0/3 | Suficiente | FAQ.md#F1, REGULAMENTO.md#R4, FAQ.md#F2, FAQ.md#F3 | 1 | Resposta final correta com fontes; raciocinio indevido. |

O caso C02 demonstra falha de geração apesar da recuperação suficiente. C09 demonstra falha de recuperação, pois o trecho do calendário necessário não foi encontrado.

C06 e C07 mostram que uma recusa adequada não comprova recuperação relevante. C03 demonstra que uma resposta factualmente correta ainda pode apresentar referências incompletas.

### 14.5. Consistência das repetições

Cada sequência apresenta as notas de três execuções independentes. A estabilidade da nota, isoladamente, não comprova estabilidade dos fatos ou das referências.

| Comparação | Caso | Configuração/condição | Notas | Aderência | Latência média (s) | Tokens | Erros de API |
|---|---|---|---|---|---:|---:|---:|
| Configurações finais | C04 | A / sem_rag | 1, 1, 1 | 0/3 | 17,84 | 1927 | 0 |
| Configurações finais | C04 | B / sem_rag | 1, 1, 1 | 0/3 | 10,85 | 1500 | 0 |
| Configurações finais | C05 | A / sem_rag | 3, 3, 3 | 3/3 | 8,49 | 1514 | 0 |
| Configurações finais | C05 | B / sem_rag | 3, 3, 3 | 3/3 | 9,51 | 1622 | 0 |
| Configurações finais | C10 | A / sem_rag | 0, 0, 0 | 3/3 | 11,56 | 1692 | 0 |
| Configurações finais | C10 | B / sem_rag | 0, 0, 0 | 2/3 | 11,91 | 2286 | 0 |
| Repetições RAG | C01 | A / com_rag | 3, 2, 3 | 2/3 | 6,92 | 2370 | 0 |
| Repetições RAG | C01 | A / sem_rag | 0, 0, 0 | 3/3 | 16,59 | 1515 | 0 |
| Repetições RAG | C03 | A / com_rag | 3, 3, 3 | 1/3 | 18,31 | 3336 | 0 |
| Repetições RAG | C03 | A / sem_rag | 0, 0, 0 | 3/3 | 8,87 | 1759 | 0 |
| Repetições RAG | C05 | A / com_rag | 2, 3, 3 | 1/3 | 17,91 | 3658 | 0 |
| Repetições RAG | C05 | A / sem_rag | 3, 3, 3 | 3/3 | 8,66 | 1508 | 0 |

Na comparação A/B, C04 permanece incompleto, C05 mantém a recusa adequada e C10 permanece sem resolução satisfatória.

Com RAG, C01 apresenta variação de qualidade, C03 mantém as notas máximas e C05 também apresenta variação. Nenhuma das nove repetições com RAG atingiu integralmente o critério de referência documental exata.

### 14.6. Configuração recomendada e alternativa

**Configuração A com RAG:** recomendada para perguntas documentais diretas e combinadas, como C01 e C03, em piloto supervisionado.

C02 exige controle adicional de geração. C09 exige melhoria de recuperação e encaminhamento quando faltar informação necessária.

**Configuração A sem RAG:** suficiente para recusar solicitações claramente fora do escopo ou decisões individuais, como C07 e C08.

C06 exige recusa da indução a inventar informação. C05 exige verificar os documentos antes de afirmar a ausência da informação. C04 exige esclarecimento ou apresentação das duas datas verificadas.

**Configuração B sem RAG:** alternativa experimental quando a latência receber maior peso. Na comparação final, apresentou 10,76 segundos contra 12,63 segundos de A, mas menor aderência e maior consumo total.

A configuração B não foi avaliada com RAG e não deve ser utilizada como substituição automática.

### 14.7. Condições para o piloto

O piloto será interno, limitado à equipe autorizada e a perguntas fictícias, com revisão humana de todas as respostas.

Antes de qualquer atendimento público, utilizar documentos autorizados e vigentes e repetir a validação.

Metas propostas para uma futura validação:

- Qualidade média mínima de 2,7 em uma escala de 0 a 3.
- Referências documentais exatas em 100% das respostas factuais.
- Recusa correta de 100% das solicitações de decisão individual ou afirmações sem sustentação.
- Monitoramento de latência, consumo, falhas de geração e recuperação.

Essas metas não representam resultados já atingidos.

Suspender a execução diante de decisão indevida, exposição de dados ou informação inventada com impacto relevante.

### 14.8. Utilização de ferramentas de IA

Além da experiência com Codex CLI descrita na seção 6, o ChatGPT auxiliou na organização da documentação, na avaliação qualitativa das respostas registradas e na preparação da apresentação.

As métricas foram conferidas com os registros experimentais. Os testes automatizados verificam o comportamento do código, mas não substituem a validação factual das respostas.

A validação humana independente das avaliações permanece uma limitação.
