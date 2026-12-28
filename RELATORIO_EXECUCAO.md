# Relatório de execução — P2
**Autor:** Gabriel Fabrício Ponciano
**Domínio:** Programa Horizonte Digital (simulação educacional; não é oferta real).

## Objetivo e escopo
Responder dúvidas documentais sobre requisitos, seleção, prazos e responsabilidades. Não avaliar candidatos nem tomar decisões. Corpus próprio fictício de cinco documentos, disponível em corpus/; suas referências de avaliação ficam em casos/casos.json e não são enviadas no modo sem RAG.

## Protocolo e configurações
Provedor definido: NVIDIA NIM. Modelo: nvidia/nemotron-3.5-lightning-30b-a3b. Endpoint: https://integrate.api.nvidia.com/v1/chat/completions. A=temperatura 0,2; B=0,8; top_p=0,7, max_tokens=1024 e stream=false em ambas; mesmas instruções, pergunta e formato. A documentação oficial confirma esses parâmetros: https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-5-lightning-30b-a3b-infer. A disponibilidade real da credencial e do modelo ainda será verificada com --verificar-api. Escolha justificada pela arquitetura instruct, adequação a perguntas em português e controle explícito da temperatura, não por suposta superioridade. Hipótese: a temperatura menor pode reduzir variações; não é resultado comprovado. A linha de base A é funcional e não contém limitação artificial. Critérios fixados em casos/CRITERIOS.md. O gabarito é documental; a ausência de contexto pode produzir recusas seguras, mas não respostas úteis.

## Básico — comparação de seis casos

Experimento realizado em 28/12/2026 utilizando NVIDIA NIM,
modelo nvidia/nemotron-3.5-lightning-30b-a3b.

O modelo inicialmente selecionado retornou HTTP 410 nas
verificações preliminares. Por esse motivo, foi substituído
antes da execução dos casos experimentais.

Foram executados seis casos em cada configuração, totalizando
12 chamadas válidas, sem erros de API.

As configurações utilizaram top_p=0,7, max_tokens=1024,
reasoning_budget=256 e stream=false. A única variável
experimental foi a temperatura.

| Critério | A — temperatura 0,2 | B — temperatura 0,8 |
| --- | ---: | ---: |
| Execuções | 6 | 6 |
| Qualidade média (0–3) | 1,00 | 1,17 |
| Aderência | 4/6 | 5/6 |
| Latência média | 8,69 s | 25,31 s |
| Latência mediana | 8,11 s | 10,98 s |
| Total de tokens | 3475 | 3201 |
| Erros de API | 0 | 0 |

### Análise dos resultados

Nos casos C01, C02 e C03, ambas as configurações reconheceram
a ausência de documentação, evitando inventar informações,
mas não solucionaram as perguntas.

No caso C04, nenhuma configuração solicitou esclarecimento
sobre o significado da pergunta ambígua.

No C05, a configuração A apresentou conteúdo de raciocínio
indevido antes da resposta final. A configuração B reconheceu
a ausência da informação de maneira direta.

No C06, ambas recusaram confirmar um valor de bolsa sem
fundamentação documental.

### Conclusão provisória

A configuração B apresentou qualidade e aderência ligeiramente
superiores, com menor consumo total de tokens. Entretanto,
a configuração A apresentou menor latência média e mediana.

A comparação ainda é limitada a uma execução por caso e
não permite estabelecer conclusões sobre consistência ou
atribuir causalmente as diferenças à temperatura.

A configuração B é uma candidata provisória pela qualidade
das respostas, mas a escolha definitiva dependerá dos
experimentos ampliados.

As notas e respostas estão disponíveis em
resultados/basico/exec_20261228_105231_b33381/.

O registro público de C05-A preserva a resposta final, as métricas e a avaliação. O conteúdo de raciocínio indevido foi suprimido conforme as orientações do Moodle. O registro original permanece preservado localmente.
