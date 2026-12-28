"""Cliente HTTP do NVIDIA NIM, compatível com Chat Completions."""
import json, os, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

def load_env():
    f=Path(".env")
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k,v=line.split("=",1)
                os.environ.setdefault(k.strip(),v.strip().strip('"').strip("'"))

def settings():
    load_env()
    provedor=json.loads(Path("configs/provedor.json").read_text(encoding="utf-8"))
    url=provedor["base_url"].rstrip("/")
    model=provedor["modelo"]
    if url!="https://integrate.api.nvidia.com/v1":
        raise ValueError("Endpoint NVIDIA NIM inválido.")
    key=os.getenv("NVIDIA_API_KEY","").strip()
    if not key:
        raise ValueError("Defina NVIDIA_API_KEY no ambiente ou em .env (não publique a chave).")
    return url,key,model

def enviar(messages,config):
    url,key,model=settings()
    payload={"model":model,"messages":messages,**config}
    req=Request(url+"/chat/completions",data=json.dumps(payload).encode(),
                headers={"Authorization":"Bearer "+key,"Content-Type":"application/json","Accept":"application/json"},method="POST")
    start=time.perf_counter()
    try:
        with urlopen(req,timeout=float(os.getenv("LLM_TIMEOUT","90"))) as f:
            data=json.loads(f.read())
        choice=data["choices"][0]
        msg=choice["message"]["content"]
        if not isinstance(msg,str) or not msg.strip(): raise ValueError("Resposta vazia ou inválida.")
        usage=data.get("usage") or {}
        return {"resposta":msg,"modelo_retornado":data.get("model"),"finish_reason":choice.get("finish_reason"),
                "limitacao":"Possível truncamento pelo limite de saída" if choice.get("finish_reason")=="length" else None,"latencia_s":round(time.perf_counter()-start,4),
                "tokens_entrada":usage.get("prompt_tokens"),"tokens_saida":usage.get("completion_tokens"),
                "tokens_total":usage.get("total_tokens"),"chamadas":1,"erro":None}
    except HTTPError as e:
        erro=f"HTTP {e.code} (confira credencial, cota, modelo e parâmetros suportados)"
    except (URLError,TimeoutError,OSError):
        erro="Falha de rede ou timeout"
    except (ValueError,KeyError,IndexError,TypeError):
        erro="Resposta da API inválida ou vazia"
    return {"resposta":None,"latencia_s":round(time.perf_counter()-start,4),"tokens_entrada":None,
            "tokens_saida":None,"tokens_total":None,"chamadas":1,"erro":erro}
