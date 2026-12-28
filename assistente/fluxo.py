import time
from .llm import enviar

def executar(pergunta,instrucoes,config,condicao="sem_rag",recuperador=None):
    inicio=time.perf_counter()
    if not isinstance(pergunta,str) or not pergunta.strip():
        return {"resposta":None,"erro":"Entrada vazia","chamadas":0,"latencia_s":0,"etapas":[]}
    try:
        resultado=enviar([{"role":"system","content":instrucoes},{"role":"user","content":pergunta}],config)
    except (ValueError,OSError) as e:
        resultado={"resposta":None,"erro":str(e),"chamadas":0,"latencia_s":0}
    resultado["tempo_fluxo_s"]=round(time.perf_counter()-inicio,4)
    return resultado
