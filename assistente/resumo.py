"""Agrega registros reais após avaliação humana; não atribui notas sozinho."""
import argparse,csv,json,statistics
from pathlib import Path
from collections import defaultdict

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("pasta"); args=ap.parse_args()
    p=Path(args.pasta)
    rows=[json.loads(l) for l in (p/"execucoes.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    with (p/"avaliacao.csv").open(encoding="utf-8-sig",newline="") as f:
        notas={r["execucao_id"]:r for r in csv.DictReader(f,delimiter=";")}
    grupos=defaultdict(list)
    for r in rows: grupos[(r["condicao"],r["config"])].append(r)
    def media(v): return round(statistics.mean(v),3) if v else None
    for (cond,cfg),rs in grupos.items():
        scores=[]; ader=[]; fontes=[]
        for r in rs:
            n=notas.get(r["execucao_id"],{})
            for campo,lista,allowed in [("qualidade_0a3",scores,range(4)),("aderencia_0a1",ader,range(2)),("fontes_0a1_ou_NA",fontes,range(2))]:
                v=n.get(campo,"").strip()
                if v and v.upper()!="NA":
                    if not v.isdigit() or int(v) not in allowed: raise ValueError("Nota inválida: "+campo)
                    lista.append(int(v))
        print(json.dumps({"condicao":cond,"config":cfg,"n":len(rs),"avaliadas":len(scores),"qualidade_media":media(scores),
           "aderencia_media":media(ader),"fontes_media":media(fontes),"latencia_media_s":media([r["latencia_s"] for r in rs if r.get("chamadas")]),
           "chamadas":sum(r.get("chamadas",0) for r in rs),"erros":sum(bool(r.get("erro")) for r in rs),
           "tokens_media":media([r["tokens_total"] for r in rs if r.get("tokens_total") is not None]),
           "n_com_tokens":sum(r.get("tokens_total") is not None for r in rs)},ensure_ascii=False))
if __name__=="__main__": main()
