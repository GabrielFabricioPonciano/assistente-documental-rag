import time, re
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
        trechos=[]
        if condicao=="com_rag":
            if recuperador is None: raise ValueError("Recuperador ausente")
            trechos=etapa("recuperacao",lambda:recuperador.recuperar(q))
        contexto="\n\n".join(f"[{t['fonte']}]\n{t['texto']}" for t in trechos)
        entrada=q
        if condicao=="com_rag":
            entrada=q+"\n\nTrechos documentais recuperados:\n"+(contexto or "(nenhum trecho relevante recuperado)")
        msgs=etapa("preparacao",lambda:[{"role":"system","content":instrucoes},{"role":"user","content":entrada}])
        r=etapa("chamada_llm",lambda:enviar(msgs,config))
        if r.get("erro"): etapas[-1].update(situacao="erro",erro=r["erro"])
        else: etapa("validacao_resposta",lambda: bool(r["resposta"].strip()))
    except Exception as e:
        r["erro"]=str(e) if isinstance(e,ValueError) else "Falha de processamento ("+type(e).__name__+")"
    r["fontes_mencionadas"]=sorted(set(re.findall(r"[A-Z]+\.md#[A-Z][0-9]+",r.get("resposta") or "")))
    r.update(trechos=locals().get("trechos",[]),contexto_enviado=locals().get("contexto",""),fontes_recuperadas=[t["fonte"] for t in locals().get("trechos",[])],etapas=etapas,tempo_fluxo_s=round(time.perf_counter()-inicio,4),situacao_final="erro" if r.get("erro") else "ok")
    return r
