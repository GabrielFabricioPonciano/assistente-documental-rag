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