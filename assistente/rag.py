"""RAG local: embeddings E5 e similaridade cosseno. Sem dependência de API externa de embeddings."""
import json, math, hashlib, re
from pathlib import Path

def ler_corpus(pasta=Path("corpus"),max_chars=1600,overlap=200):
    chunks=[]
    for path in sorted(pasta.glob("*.md")):
        if path.name=="CATALOGO.md": continue
        texto=path.read_text(encoding="utf-8")
        titulo=texto.splitlines()[0].lstrip("# ")
        partes=re.split(r"(?m)^##\s+",texto)[1:]
        for parte in partes:
            cab,_,conteudo=parte.partition("\n")
            sid=cab.split()[0]
            corpo=conteudo.strip()
            if not corpo: continue
            if max_chars<=overlap or overlap<0: raise ValueError("Particionamento inválido")
            pos=0; i=0
            while pos<len(corpo):
                fim=min(pos+max_chars,len(corpo))
                if fim<len(corpo):
                    espaco=corpo.rfind(" ",pos+max_chars//2,fim)
                    if espaco>pos: fim=espaco
                ref=f"{path.name}#{sid}"
                chunks.append({"id":ref+f":{i+1}","fonte":ref,"titulo":titulo,"secao":cab,"texto":f"{titulo}\n{cab}\n{corpo[pos:fim].strip()}"})
                i+=1
                if fim==len(corpo):break
                pos=max(pos+1,fim-overlap)
    if not chunks: raise ValueError("Corpus sem seções indexáveis")
    return chunks

def cosine(a,b):
    na=math.sqrt(sum(x*x for x in a)); nb=math.sqrt(sum(x*x for x in b))
    return sum(x*y for x,y in zip(a,b))/(na*nb) if na and nb else 0.0

class Recuperador:
    def __init__(self,config=None,encoder=None):
        self.cfg=config or json.loads(Path("configs/rag.json").read_text(encoding="utf-8"))
        if encoder is None:
            from sentence_transformers import SentenceTransformer
            encoder=SentenceTransformer(self.cfg["embedding_model"])
        self.encoder=encoder
        self.chunks=ler_corpus(max_chars=self.cfg["max_chars"],overlap=self.cfg["overlap_chars"])
        self._indexar()
    def _encode(self, textos):
        return [list(map(float,v)) for v in self.encoder.encode(textos,normalize_embeddings=True)]
    def _indexar(self):
        assinatura=hashlib.sha256(json.dumps([self.cfg,self.chunks],ensure_ascii=False,sort_keys=True).encode()).hexdigest()
        path=Path("indice/indice.json")
        if path.exists():
            try:
                d=json.loads(path.read_text(encoding="utf-8"))
                if d["sha256"]==assinatura and len(d["vetores"])==len(self.chunks):
                    self.vetores=d["vetores"]; return
            except (ValueError,KeyError,TypeError): pass
        self.vetores=self._encode(["passage: "+c["texto"] for c in self.chunks])
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({"sha256":assinatura,"modelo":self.cfg["embedding_model"],"chunks":self.chunks,"vetores":self.vetores},ensure_ascii=False),encoding="utf-8")
    def recuperar(self,pergunta):
        v=self._encode(["query: "+pergunta])[0]
        scores=[dict(c,score=round(cosine(v,e),6)) for c,e in zip(self.chunks,self.vetores)]
        scores.sort(key=lambda x:(-x["score"],x["id"]))
        return [s for s in scores if s["score"]>=self.cfg["min_score"]][:self.cfg["top_k"]]
