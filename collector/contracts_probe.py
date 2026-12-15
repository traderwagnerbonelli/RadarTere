"""Inspect contract schema and entity identification without logging individual records."""
import json
import re
import unicodedata
import urllib.request
from urllib.parse import urlencode
from finance_api_probe import BASE, SameHost

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.lower()) if not unicodedata.combining(c))

def summarize(rows):
    if not isinstance(rows,list) or not rows or not all(isinstance(r,dict) for r in rows):
        raise ValueError("Expected nonempty list of objects")
    keys=sorted(set.intersection(*(set(r) for r in rows)))
    # Field labels must be ordinary schema identifiers, not dynamic record keys.
    keys=[k for k in keys if re.fullmatch(r"[\w .()/_-]{1,80}",k) and not re.search(r"\d{4,}",k)]
    entity_keys=[k for k in keys if any(x in norm(k) for x in ("entidade","empresa","orgao","contratante"))]
    counts={}
    for k in entity_keys:
        vals=[norm(str(r[k])) for r in rows]
        counts[k]={"distinct":len(set(vals)),"explicit_camara_teresopolis":sum("camara" in v and "teresopolis" in v for v in vals),"explicit_prefeitura_teresopolis":sum("prefeitura" in v and "teresopolis" in v for v in vals)}
    return {"rows":len(rows),"common_fields":keys,"entity_evidence":counts,"validated":False}

if __name__=="__main__":
    params={"ConectarExercicio":2026,"Listagem":"Contratos","Ano":2026,"Empresa":1,"MostraDadosConsolidado":"False","ContratosApenasPublicados":"True"}
    url=BASE+"VersaoJson/LicitacoesEContratos/?"+urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"RadarTere/0.1 civic data research","Accept":"application/json"})
    with urllib.request.build_opener(SameHost()).open(req,timeout=40) as response:
        raw=response.read(12_000_001)
        if len(raw)>12_000_000: raise ValueError("Response too large")
        print(json.dumps(summarize(json.loads(raw)),ensure_ascii=False,indent=2))
