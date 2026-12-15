"""Test documented Fiorilli route; report structure only, never personal values."""
import hashlib
import json
import urllib.request
import urllib.error
from urllib.parse import urlencode, urlsplit

BASE = "https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/"
HOST = urlsplit(BASE).hostname

class SameHost(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urlsplit(newurl)
        if u.scheme != "https" or u.hostname != HOST:
            raise ValueError("Redirect outside official HTTPS host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def schema(value, depth=0):
    if depth >= 5:
        return type(value).__name__
    if isinstance(value, dict):
        return {"field_count":len(value),"value_types":sorted({type(v).__name__ for v in value.values()})}
    if isinstance(value, list):
        return {"count":len(value),"sample_schema":schema(value[0],depth+1) if value else None}
    return type(value).__name__

def probe(url):
    result={"candidate":url,"validated":False}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"RadarTere/0.1 civic data research","Accept":"application/json, text/html"})
        with urllib.request.build_opener(SameHost()).open(req,timeout=40) as response:
            raw=response.read(12_000_001)
            result.update(status=response.status,content_type=response.headers.get_content_type(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            if len(raw)>12_000_000:
                raise ValueError("Response exceeds limit")
            try:
                data=json.loads(raw)
            except (UnicodeError, ValueError):
                result["format"]="non_json"
            else:
                result.update(format="json",structure=schema(data))
    except urllib.error.HTTPError as exc:
        result.update(error="HTTPError",status=exc.code)
    except (OSError,ValueError) as exc:
        result["error"]=type(exc).__name__
    return result

if __name__=="__main__":
    query=urlencode({"ConectarExercicio":2026,"Listagem":"Servidores","Empresa":1,"Ano":2026,"MesFinalPeriodo":11})
    import time
    results=[]
    # Public documented route, only bounded comparison of entity selector.
    for company in (1,2,3):
        query=urlencode({"ConectarExercicio":2026,"Listagem":"Servidores","Empresa":company,"Ano":2026,"MesFinalPeriodo":11})
        results.append(probe(BASE+"VersaoJson/Pessoal/?"+query))
        time.sleep(5)
    results.append(probe(BASE+"versaoJson/DadosAbertos/"))
    print(json.dumps(results,ensure_ascii=False,indent=2))
