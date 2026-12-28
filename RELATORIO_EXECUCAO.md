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