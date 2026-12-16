"""Project a reviewed DOE index into public metadata only. No PDF contents."""
import argparse
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
try:
    from .doe_index import allowed
except ImportError:
    from doe_index import allowed

def project_catalog(raw, run):
    if not re.fullmatch(r"https://github\.com/traderwagnerbonelli/RadarTere/actions/runs/\d+",run):
        raise ValueError("Execução não reconhecida")
    catalog={"retrieved_at":raw["retrieved_at"],"run":run,"indexes":[],"entries":[]}
    ids=set()
    urls=set()
    for index in raw["indexes"]:
        year=index["year"]
        if year not in range(2025,2029) or not allowed(index["url"]) or not re.fullmatch(r"[0-9a-f]{64}",index["sha256"]):
            raise ValueError("Índice inválido")
        if index["count"]!=len(index["entries"]) or not index["entries"]:
            raise ValueError("Contagem incompatível")
        catalog["indexes"].append({k:index[k] for k in ("year","url","sha256","count")})
        for e in index["entries"]:
            d=date.fromisoformat(e["date"])
            if d.year!=year or e["index_url"]!=index["url"] or e["kind"] not in ("regular","extraordinário"):
                raise ValueError("Metadados incompatíveis")
            if type(e["edition"]) is not int or e["edition"]<1 or not allowed(e["url"]) or not urlsplit(e["url"]).path.lower().endswith(".pdf"):
                raise ValueError("Edição inválida")
            key=(year,e["date"],e["edition"],e["kind"])
            if key in ids or e["url"] in urls:
                raise ValueError("Duplicidade; revisar índice")
            ids.add(key); urls.add(e["url"])
            catalog["entries"].append({k:e[k] for k in ("date","edition","kind","url")})
    if len({i["year"] for i in catalog["indexes"]})!=len(catalog["indexes"]):
        raise ValueError("Ano duplicado")
    catalog["entries"].sort(key=lambda e:(e["date"],e["edition"],e["kind"]),reverse=True)
    return catalog

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("index",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--run",required=True)
    a=p.parse_args()
    catalog=project_catalog(json.loads(a.index.read_text(encoding="utf-8")),a.run)
    a.output.write_text(json.dumps(catalog,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
