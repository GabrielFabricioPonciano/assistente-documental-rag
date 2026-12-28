# P2 — Assistente documental Horizonte Digital
**Autor:** Gabriel Fabrício Ponciano

Estudo de configuração de um mesmo LLM para dúvidas sobre documentos próprios e fictícios de formação profissional. O assistente não avalia candidatos, não decide aprovação e não inventa informações oficiais.

## Nível Básico
As configurações A (temperatura 0,2) e B (0,8) usam o mesmo LLM, prompt, top_p=0,7, limite de 1.024 tokens de saída, seis perguntas e critérios. Provedor: NVIDIA NIM, modelo `nvidia/nemotron-3.5-lightning-30b-a3b`, endpoint `https://integrate.api.nvidia.com/v1`. A referência da API documenta temperatura de 0 a 1 e max_tokens de 1 a 32.768. A única variável experimental é a temperatura. A disponibilidade para a credencial do autor será verificada antes dos experimentos.

Referência: https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-5-lightning-30b-a3b-infer
Python 3.10+ com biblioteca padrão. No PowerShell, dentro da pasta do projeto:
```powershell
if (-not $env:NVIDIA_API_KEY) {
    $env:NVIDIA_API_KEY = [Environment]::GetEnvironmentVariable("NVIDIA_API_KEY", "User")
}
if (-not $env:NVIDIA_API_KEY -and -not (Test-Path .env)) {
    Copy-Item .env.example .env
    notepad .env
}
python -m assistente --verificar-api
python -m unittest discover -s tests -v
python -m assistente --saida resultados/basico
```
A URL e o modelo já estão definidos em configs/provedor.json. Informe apenas NVIDIA_API_KEY, ou use uma variável já existente. A checagem de API utiliza duas chamadas de calibração, não incluídas no experimento. Use o mesmo modelo em todas as etapas. Não use dados reais. O modo sem RAG não lê nenhum documento nem gabarito para a chamada. Avalie os resultados com os critérios de `casos/CRITERIOS.md` e o gabarito em `casos/casos.json`. Atualize o relatório somente após a execução.

## Nível Intermediário
Dez casos, mesmas configurações. O fluxo registra etapa, resultado, duração e situação final. Falhas são registradas sem repetição automática indefinida. Execute:
```powershell
python -m unittest discover -s tests -v
python -m assistente --saida resultados/intermediario
python -m assistente.resumo resultados/intermediario/PASTA_DA_EXECUCAO
```
O último comando agrega a planilha preenchida; troque PASTA_DA_EXECUCAO pelo nome real. A experiência de IDE agêntica deve ser revisada, testada e registrada pelo autor antes de declarar o nível concluído.

Consulta avulsa (sem gabarito, não inclua nos experimentos):

```powershell
python -m assistente --configs A --pergunta "Qual é o prazo de inscrição?" --saida resultados/avulsa
```
