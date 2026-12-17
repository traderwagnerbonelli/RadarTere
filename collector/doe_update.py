"""Atualização append-only de metadados DOE. Nunca gera atividades parlamentares."""
import argparse
import copy
import json
import re
import tempfile
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
try:
    from .doe_catalog import project_catalog
    from .doe_index import allowed, run as collect_index
except ImportError:
    from doe_catalog import project_catalog
    from doe_index import allowed, run as collect_index

RUN_PREFIX="https://github.com/traderwagnerbonelli/RadarTere/actions/runs/"
ROOT=Path(__file__).resolve().parents[1]
CAT="site/data/doe-catalog.json"
COV="site/data/doe-triage-coverage.json"

def run_id(url):
    if not isinstance(url,str) or not re.fullmatch(re.escape(RUN_PREFIX)+r"\d+",url):
        raise ValueError("Execução inválida")
    return url[len(RUN_PREFIX):]

def digest(value):
    return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value)

def validate(catalog,coverage):
    """Valida integridade, contagem, origem e correspondência de cada metadado."""
    date_checked=datetime.fromisoformat(catalog["retrieved_at"])
    if date_checked.tzinfo is None:
        raise ValueError("Data do inventário sem fuso")
    latest=run_id(catalog["run"])
    entries=catalog["entries"]
    counts=Counter()
    urls=set()
    keys=set()
    for e in entries:
        if set(e)!={"date","edition","kind","url"}:
            raise ValueError("Campos de edição inesperados")
        d=date.fromisoformat(e["date"])
        k=(e["date"],e["edition"],e["kind"])
        if not 2025<=d.year<=2028 or d>date_checked.date() or type(e["edition"]) is not int or e["edition"]<1 or e["kind"] not in ("regular","extraordinário") or not allowed(e["url"]) or not urlsplit(e["url"]).path.lower().endswith(".pdf") or k in keys or e["url"] in urls:
            raise ValueError("Edição inválida, ambígua ou fora do período")
        keys.add(k);urls.add(e["url"]);counts[d.year]+=1
    indexes=catalog["indexes"]
    if not counts or len(indexes)!=len(counts) or {i["year"] for i in indexes}!=set(counts):
        raise ValueError("Índices anuais incompletos")
    for i in indexes:
        if i["count"]!=counts[i["year"]] or not allowed(i["url"]) or urlsplit(i["url"]).path.rstrip("/")!=f"/diario-oficial-{i['year']}" or not digest(i["sha256"]):
            raise ValueError("Índice anual divergente")
    if set(coverage["entries"])!=urls or coverage["documents"]!=len(urls):
        raise ValueError("Cobertura não conciliada")
    per_run=Counter();pages=Counter()
    ranges={}
    for r in coverage["runs"]:
        rid=run_id(r["run"]);a=date.fromisoformat(r["start"]);b=date.fromisoformat(r["end"])
        if rid in ranges or a>b or not all(type(r[k]) is int for k in ("documents","pages","candidate_pages")) or not 0<=r["candidate_pages"]<=r["pages"] or not 0<r["documents"]<=r["pages"]:
            raise ValueError("Relatório de execução inválido")
        ranges[rid]=(a,b,r)
    for item in entries:
        e=coverage["entries"][item["url"]]
        if set(e)!={"sha256","pages","run"} or not digest(e["sha256"]) or type(e["pages"]) is not int or e["pages"]<1 or e["run"] not in ranges:
            raise ValueError("Metadado de PDF inválido")
        a,b,_=ranges[e["run"]]
        if not a<=date.fromisoformat(item["date"])<=b:
            raise ValueError("Data incompatível com execução")
        per_run[e["run"]]+=1;pages[e["run"]]+=e["pages"]
    for rid,(_,_,r) in ranges.items():
        if (r["documents"],r["pages"])!=(per_run[rid],pages[rid]):
            raise ValueError("Totais de execução divergentes")
    if sum(pages.values())!=coverage["pages"] or sum(r["candidate_pages"] for r in coverage["runs"])!=coverage["candidate_pages"]:
        raise ValueError("Totais de triagem divergentes")
    # O primeiro catálogo teve inventário separado dos dois jobs de triagem.
    if latest!="49818991862" and latest not in ranges:
        raise ValueError("Inventário sem execução de triagem associada")
    return {"years":[{"year":i["year"],"entries":i["count"],"source":i["url"]} for i in indexes],
            "run":catalog["run"],"retrieved_at":catalog["retrieved_at"],"documents":coverage["documents"],"pages":coverage["pages"],"candidate_pages":coverage["candidate_pages"]}

def additions(old,current):
    previous={(e["date"],e["edition"],e["kind"]):e["url"] for e in old["entries"]}
    now={(e["date"],e["edition"],e["kind"]):e["url"] for e in current["entries"]}
    if any(now.get(k)!=u for k,u in previous.items()):
        raise ValueError("Remoção ou alteração de URL no índice: revisão humana necessária")
    return [e for e in current["entries"] if (e["date"],e["edition"],e["kind"]) not in previous]

def merge(old,coverage,current,results):
    validate(old,coverage)
    new=additions(old,current)
    if not new:
        if results:raise ValueError("Resultados sem entradas novas")
        return old,coverage
    if len(new)>50:
        raise ValueError("Mais de 50 edições novas; revisão necessária")
    by_url={e["url"]:e for e in results}
    if len(results)!=len(new) or set(by_url)!={e["url"] for e in new}:
        raise ValueError("Triagem incremental incompleta")
    rid=run_id(current["run"])
    merged=copy.deepcopy(coverage)
    if rid in {r["run"].split("/")[-1] for r in merged["runs"]}:
        raise ValueError("Execução duplicada")
    count=0;pages=0
    for e in new:
        r=by_url[e["url"]]
        if any(r[k]!=v for k,v in e.items()) or not digest(r["sha256"]) or not allowed(r["final_url"]) or type(r["pages"]) is not int or r["pages"]<1 or r["blank_text_pages"]:
            raise ValueError("PDF novo inconsistente ou sem texto; revisão humana necessária")
        candidates=[c["page"] for c in r["candidate_pages"]]
        if len(set(candidates))!=len(candidates) or any(type(n) is not int or not 1<=n<=r["pages"] for n in candidates):
            raise ValueError("Páginas candidatas inválidas")
        if e["url"] in merged["entries"]:
            raise ValueError("PDF já catalogado com outra identificação")
        merged["entries"][e["url"]]={"sha256":r["sha256"],"pages":r["pages"],"run":rid}
        pages+=r["pages"];count+=len(candidates)
    merged["runs"].append({"start":min(e["date"] for e in new),"end":max(e["date"] for e in new),"run":current["run"],"documents":len(new),"pages":pages,"candidate_pages":count})
    merged["documents"]+=len(new);merged["pages"]+=pages;merged["candidate_pages"]+=count
    validate(current,merged)
    return current,merged

def load(root, rel):
    return json.loads((root/rel).read_text(encoding="utf-8"))

def update(root, run):
    from doe_triage import scan
    old=load(root,CAT);coverage=load(root,COV)
    validate(old,coverage)
    year=min(datetime.now(timezone.utc).year,2028)
    with tempfile.TemporaryDirectory() as tmp:
        index=Path(tmp)/"index.json"
        collect_index(range(2025,max(year,2026)+1),0,index)
        current=project_catalog(json.loads(index.read_text(encoding="utf-8")),run)
    new=additions(old,current)
    if not new:
        print("DOE: nenhuma edição nova; mantido catálogo publicado.")
        return
    if len(new)>50:
        raise ValueError("Janela incremental excessiva")
    results,failures=scan(new)
    if failures:raise ValueError("Falha na triagem incremental: catálogo anterior preservado")
    catalog,coverage=merge(old,coverage,current,results)
    # Ambos são calculados e validados antes de qualquer gravação; CI testa e
    # comita os dois arquivos juntos. Falha não altera o repositório remoto.
    for rel,data in ((CAT,catalog),(COV,coverage)):
        (root/rel).write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    print(f"DOE: {len(new)} novas edições; {coverage['documents']} no catálogo, {coverage['pages']} páginas.")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--run",required=True)
    a=p.parse_args()
    update(ROOT,a.run)
