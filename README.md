# P2 — Assistente Documental Horizonte Digital

**Autor:** Gabriel Fabrício Ponciano

## Objetivo e domínio

Avaliar configurações de um mesmo modelo de linguagem e o efeito do RAG sobre respostas relacionadas aos documentos do Programa Horizonte Digital, uma iniciativa fictícia de formação profissional.

O assistente responde perguntas sobre inscrições, requisitos, prazos e certificação. Decisões sobre candidatos permanecem sob responsabilidade humana.

## Modelo utilizado

- Provedor: NVIDIA NIM.
- Modelo: `nvidia/nemotron-3.5-lightning-30b-a3b`.
- Endpoint: `https://integrate.api.nvidia.com/v1`.

| Parâmetro | A | B |
|---|---:|---:|
| Temperatura | 0,2 | 0,8 |
| top_p | 0,7 | 0,7 |
| max_tokens | 1024 | 1024 |
| reasoning_budget | 256 | 256 |
| stream | false | false |

A temperatura foi a variável experimental. As demais condições foram mantidas equivalentes.

## Corpus

Foram utilizados cinco documentos próprios e fictícios, da edição experimental 2026.1:

- [Edital](corpus/EDITAL.md)
- [Regulamento](corpus/REGULAMENTO.md)
- [Calendário](corpus/CALENDARIO.md)
- [Perguntas frequentes](corpus/FAQ.md)
- [Guia](corpus/GUIA.md)

O [catálogo documental](corpus/CATALOGO.md) registra a origem e a versão dos materiais e não faz parte do índice de recuperação.

Não foram utilizados dados pessoais reais.

## Arquitetura

```mermaid
flowchart TD
    A[Pergunta] --> B[Validação]
    B --> C{Condição}
    C -->|Sem RAG| D[Preparação do prompt]
    C -->|Com RAG| E[Recuperação documental]
    E --> D
    D --> F[NVIDIA NIM]
    F --> G[Validação da resposta]
    G --> H[Resposta e registros]
```

O RAG utiliza embeddings locais com o modelo `intfloat/multilingual-e5-small`, similaridade de cosseno, até quatro trechos recuperados e limiar de 0,72.

O particionamento preserva seções e referências documentais, com limite aproximado de 1.600 caracteres e sobreposição de 200 caracteres nos trechos longos. O índice local é armazenado em JSON.

## Instalação

Requisitos: Python 3.10 ou superior, conexão com a internet e credencial válida da NVIDIA NIM.

```powershell
git clone https://github.com/GabrielFabricioPonciano/assistente-documental-rag.git
cd assistente-documental-rag
git checkout p2-avancado
python -m pip install -r requirements.txt
```

O modelo de embeddings é baixado na primeira utilização do RAG.

## Configuração

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}
notepad .env
```

Informe uma chave válida no campo `NVIDIA_API_KEY`. O arquivo `.env` não deve ser publicado.

Verifique a integração:

```powershell
python -m assistente --verificar-api
```

As chamadas de verificação não integram os resultados experimentais.

## Reprodução dos experimentos

### Básico — Linha de base

Seis perguntas, duas configurações, sem RAG.

```powershell
python -m assistente --configs A B --casos C01 C02 C03 C04 C05 C06 --condicoes sem_rag --saida resultados/basico
```

### Intermediário — Comparação ampliada

Dez perguntas nas duas configurações.

```powershell
python -m assistente --configs A B --condicoes sem_rag --saida resultados/intermediario
```

### Comparação final das configurações

Três repetições dos casos C04, C05 e C10 por configuração.

```powershell
python -m assistente --configs A B --casos C04 C05 C10 --repeticoes 3 --condicoes sem_rag --saida resultados/configuracoes_final
```

### Comparação sem e com RAG

Dez casos em cada condição, mantendo a configuração A.

```powershell
python -m assistente --configs A --condicoes sem_rag com_rag --saida resultados/rag
```

### Avaliação de consistência

Três repetições dos casos C01, C03 e C05 em cada condição.

```powershell
python -m assistente --configs A --condicoes sem_rag com_rag --casos C01 C03 C05 --repeticoes 3 --saida resultados/rag_repeticoes
```

### Consulta individual

```powershell
python -m assistente --configs A --condicoes com_rag --pergunta "Qual é o prazo de inscrição?" --saida resultados/avulsa
```

Cada execução gera um novo diretório, preservando os resultados anteriores.

## Testes automatizados

```powershell
python -m unittest discover -s tests -v
```

Os testes verificam integração, configurações, tratamento de falhas, fluxo e recuperação documental. Os testes unitários com respostas simuladas são separados dos experimentos reais.

## Avaliação

A qualidade é avaliada em uma escala de zero a três. A aderência às instruções e a indicação de fontes são avaliadas separadamente.

Os registros incluem latência, tokens, respostas, referências recuperadas, etapas e falhas.

Consulte os [critérios](casos/CRITERIOS.md) e os [casos de teste](casos/casos.json).

Após uma nova execução, preencha `avaliacao.csv` utilizando as referências esperadas. A avaliação experimental original foi preparada com auxílio de IA a partir das respostas efetivamente registradas.

Para agregar os resultados:

```powershell
python -m assistente.resumo resultados/intermediario/PASTA_DA_EXECUCAO
```

Substitua `PASTA_DA_EXECUCAO` pelo nome real do diretório.

## Resultados

| Indicador | Sem RAG | Com RAG |
|---|---:|---:|
| Casos avaliados | 10 | 10 |
| Qualidade média (0 a 3) | 1,30 | 2,60 |
| Pontuação total (máximo de 30) | 13 | 26 |
| Latência média | 10,92 s | 12,88 s |
| Tokens totais | 5850 | 9698 |
| Aderência | 90% | 60% |

Foram avaliadas 88 execuções experimentais, excluindo rodadas preliminares e testes de conectividade.

## Limitações e recomendação

O corpus é fictício e reduzido. A amostra experimental é limitada.

Foram observadas falhas de recuperação, referências incompletas, respostas truncadas e aumento de latência e consumo com RAG. Novas execuções podem apresentar variações.

Recomenda-se a configuração A com RAG para um piloto interno e supervisionado. As respostas e referências devem passar por validação humana antes de qualquer implantação pública.

## Estrutura do repositório

| Caminho | Finalidade |
|---|---|
| `assistente/` | Código-fonte e fluxo de execução |
| `configs/` | Configurações do LLM e RAG |
| `corpus/` | Documentos utilizados |
| `casos/` | Perguntas e critérios |
| `prompts/` | Instruções do assistente |
| `resultados/` | Registros e avaliações |
| `tests/` | Testes automatizados |
| `.env.example` | Exemplo de configuração |
| `.gitignore` | Exclusão de credenciais e arquivos temporários |
| `requirements.txt` | Dependências |
| `RELATORIO_EXECUCAO.md` | Relatório técnico |
| `README.md` | Documentação do projeto |

## Marcos

- [p2-basico](../../tree/p2-basico)
- [p2-intermediario](../../tree/p2-intermediario)
- [p2-avancado](../../tree/p2-avancado)

## Relatório de execução

[RELATORIO_EXECUCAO.md](RELATORIO_EXECUCAO.md)

## Vídeo de apresentação

[Assistir ao vídeo no YouTube](https://www.youtube.com/watch?v=tNe5kdUkLV8)