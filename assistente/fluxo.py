import time
from .llm import enviar

def executar(pergunta,instrucoes,config,condicao="sem_rag",recuperador=None):
    inicio=time.perf_counter(); etapas=[]
    def etapa(nome,fn):
        t=time.perf_counter()
        try:
            r=fn()
            etapas.append({"etapa":nome,"situacao":"ok","tempo_s":round(time.perf_counter()-t,4)})
            return r
        except Exception as e:
            etapas.append({"etapa":nome,"situacao":"erro","tempo_s":round(time.perf_counter()-t,4),"erro":type(e).__name__})
            raise
    def validar():
        if not isinstance(pergunta,str) or not pergunta.strip(): raise ValueError("Entrada vazia")
        return pergunta.strip()
    r={"resposta":None,"chamadas":0,"latencia_s":0,"erro":None}
    try:
        q=etapa("validacao",validar)
        if condicao!="sem_rag": raise ValueError("Condição indisponível")
        msgs=etapa("preparacao",lambda:[{"role":"system","content":instrucoes},{"role":"user","content":q}])
        r=etapa("chamada_llm",lambda:enviar(msgs,config))
        if r.get("erro"): etapas[-1].update(situacao="erro",erro=r["erro"])
        else: etapa("validacao_resposta",lambda: bool(r["resposta"].strip()))
    except (ValueError,OSError,KeyError,TypeError) as e:
        r["erro"]=str(e)
    r.update(etapas=etapas,tempo_fluxo_s=round(time.perf_counter()-inicio,4),situacao_final="erro" if r.get("erro") else "ok")
    return r
