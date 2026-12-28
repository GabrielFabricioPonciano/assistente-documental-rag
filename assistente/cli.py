import argparse, csv, datetime, hashlib, json, os, time, uuid
from pathlib import Path
from . import llm
from .fluxo import executar

def ler(nome): return json.loads(Path(nome).read_text(encoding="utf-8"))
def agora(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def salvar(f,obj):
    with f.open("a",encoding="utf-8") as h: h.write(json.dumps(obj,ensure_ascii=False)+"\n")
def main():
    ap=argparse.ArgumentParser(description="Experimento P2")
    ap.add_argument("--verificar-api",action="store_true",help="Verifica A e B com uma chamada de calibração por configuração, sem contar como experimento")
    ap.add_argument("--configs",nargs="+",default=["A","B"])
    ap.add_argument("--casos",nargs="+")
    ap.add_argument("--pergunta",help="Pergunta avulsa fictícia, sem gabarito")
    ap.add_argument("--repeticoes",type=int,default=1)
    ap.add_argument("--condicoes",nargs="+",choices=["sem_rag","com_rag"],default=["sem_rag"])
    ap.add_argument("--saida",default="resultados/basico")
    args=ap.parse_args()
    if args.repeticoes<1: ap.error("Repetições devem ser positivas.")
    cfg=ler("configs/configuracoes.json"); casos=ler("casos/casos.json")
    if any(c not in cfg for c in args.configs): ap.error("Configuração desconhecida.")
    if args.casos:
        if set(args.casos)-{c["id"] for c in casos}: ap.error("Caso desconhecido.")
        casos=[c for c in casos if c["id"] in args.casos]
    if args.pergunta is not None:
        if args.casos: ap.error("Use --pergunta ou --casos, não ambos.")
        casos=[{"id":"AVULSA","pergunta":args.pergunta}]
    llm.load_env()
    try: endpoint,_,modelo=llm.settings()
    except ValueError as e: ap.error(str(e))
    if args.verificar_api:
        sucesso=True
        for nome in ("A","B"):
            r=llm.enviar([{"role":"system","content":"Responda em português."},{"role":"user","content":"Diga apenas OK."}],cfg[nome])
            print(nome, "ERRO: "+r["erro"] if r.get("erro") else "OK: "+r["resposta"], flush=True)
            sucesso=sucesso and not r.get("erro") and not r.get("limitacao")
            if not sucesso: break
        return 0 if sucesso else 2
    prompt=Path("prompts/instrucoes.md").read_text(encoding="utf-8")
    pasta=Path(args.saida)/("exec_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S")+"_"+uuid.uuid4().hex[:6])
    pasta.mkdir(parents=True)
    arquivo=pasta/"execucoes.jsonl"
    recuperador=None
    if "com_rag" in args.condicoes:
        try:
            from .rag import Recuperador
            recuperador=Recuperador()
        except Exception as e:
            print("Falha de preparação do RAG:",type(e).__name__)
            salvar(arquivo,{"data":agora(),"etapa":"indexacao","situacao_final":"erro","erro":type(e).__name__})
            return 2
    with (pasta/"avaliacao.csv").open("w",encoding="utf-8-sig",newline="") as h:
        w=csv.writer(h,delimiter=";")
        w.writerow(["execucao_id","caso","config","condicao","repeticao","qualidade_0a3","aderencia_0a1","fontes_0a1_ou_NA","recuperacao","causa","observacao"])
        for cond in args.condicoes:
            for conf in args.configs:
                for c in casos:
                    for rep in range(1,args.repeticoes+1):
                        rid=f"{cond}-{conf}-{c['id']}-{rep}"
                        r=executar(c["pergunta"],prompt,cfg[conf],cond,recuperador)
                        row={"execucao_id":rid,"data":agora(),"caso":c["id"],"pergunta":c["pergunta"],"config":conf,"condicao":cond,
                             "repeticao":rep,"parametros":cfg[conf],"modelo_solicitado":modelo,"provedor":"NVIDIA NIM","endpoint":endpoint,
                             "prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest(),"rag_config":recuperador.cfg if cond=="com_rag" else None,**r}
                        salvar(arquivo,row); w.writerow([rid,c["id"],conf,cond,rep,"","","","","",""]); h.flush()
                        print(rid,"ERRO: "+r["erro"] if r.get("erro") else "OK",flush=True)
                        if args.pergunta is not None and r.get("resposta"): print(r["resposta"])
                        if (r.get("erro") or "").startswith(("HTTP 401 ","HTTP 403 ","HTTP 404 ","HTTP 422 ")):
                            print("Execução interrompida: corrija a configuração. Registros parciais:",pasta)
                            return 2
                        time.sleep(max(0,float(os.getenv("LLM_PAUSA","2"))))
    print("Registros:",pasta)
    print("Preencha avaliacao.csv consultando casos/casos.json e execucoes.jsonl.")
    return 0
