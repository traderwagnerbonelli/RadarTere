"""Concilia relatórios de triagem DOE com catálogo público. Somente metadados."""
import argparse
import json
import re
from pathlib import Path

RUNS=[
    ("2025-01-01","2025-03-31","49854333995",37,57,1),
    ("2025-04-01","2026-12-16","49860829499",148,172,2),
]

def project(catalog,reports):
    key=lambda e:(e["date"],e["edition"],e["kind"],e["url"])
    expected={key(e) for e in catalog["entries"]}
    entries={}
    runs=[]
    if len(reports)!=len(RUNS): raise ValueError("Relatórios ausentes")
    for r,(start,end,run,count,pages,candidates) in zip(reports,RUNS):
        s=r["summary"]
        if (r["start"],r["end"])!=(start,end) or r["failures"] or (s["selected"],s["read"],s["failed"],s["not_attempted"],s["pages"],s["blank_text_pages"],s["candidate_pages"],s["complete"])!=(count,count,0,0,pages,0,candidates,True):
            raise ValueError("Triagem fora do escopo")
        if len(r["results"])!=count or sum(x["pages"] for x in r["results"])!=pages or sum(len(x["candidate_pages"]) for x in r["results"])!=candidates:
            raise ValueError("Resumo não reconciliado")
        runs.append({"start":start,"end":end,"run":"https://github.com/traderwagnerbonelli/RadarTere/actions/runs/"+run,"documents":count,"pages":pages,"candidate_pages":candidates})
        for e in r["results"]:
            k=key(e)
            if k not in expected or e["url"] in entries or not start<=e["date"]<=end or not re.fullmatch("[0-9a-f]{64}",e["sha256"]):
                raise ValueError("Metadados divergentes")
            if type(e["pages"]) is not int or e["pages"]<1 or e["blank_text_pages"] or any(not 1<=p["page"]<=e["pages"] for p in e["candidate_pages"]):
                raise ValueError("Páginas divergentes")
            entries[e["url"]]={"sha256":e["sha256"],"pages":e["pages"],"run":run}
    if set(entries)!={e["url"] for e in catalog["entries"]}:
        raise ValueError("Cobertura incompleta")
    return {"runs":runs,"documents":len(entries),"pages":sum(e["pages"] for e in entries.values()),"candidate_pages":sum(x["candidate_pages"] for x in runs),"entries":entries}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("catalog",type=Path)
    p.add_argument("q1",type=Path)
    p.add_argument("rest",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    read=lambda p:json.loads(p.read_text(encoding="utf-8"))
    a.output.write_text(json.dumps(project(read(a.catalog),[read(a.q1),read(a.rest)]),ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
