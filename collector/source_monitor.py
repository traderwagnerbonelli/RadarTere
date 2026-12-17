"""Detecta alterações do acervo e busca atos de fixação de subsídio. Não publica fatos."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from doe_index import fetch, parse_index, allowed, Links, TITLE, MONTHS

ROOT=Path(__file__).resolve().parents[1]
def key(e):
    return (e["date"], e["edition"], e["kind"])

def compare(baseline, current):
    def indexed(records):
        result={}
        urls=set()
        for item in records:
            if key(item) in result or item["url"] in urls:
                raise ValueError("Edição duplicada")
            result[key(item)]=item
            urls.add(item["url"])
        return result
    old, new=indexed(baseline),indexed(current)
    return {
        "added":[new[k] for k in sorted(new.keys()-old.keys())],
        "missing":[old[k] for k in sorted(old.keys()-new.keys())],
        "changed":[{"previous":old[k],"current":new[k]} for k in sorted(old.keys()&new.keys()) if old[k]["url"]!=new[k]["url"]],
        "unchanged":sum(old[k]["url"]==new[k]["url"] for k in old.keys()&new.keys()),
    }

def scan_year(year):
    source=f"https://camarateresopolis.com.br/diario-oficial-{year}/"
    raw, final, mime=fetch(source,8_000_000)
    if mime!="text/html":
        raise ValueError("Índice não retornou HTML")
    return {"year":year,"url":final,"sha256":hashlib.sha256(raw).hexdigest(),"entries":parse_index(raw.decode("utf-8-sig"),final,year)}

def write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def monitor(path):
    baseline=json.loads((ROOT/"site/data/doe-catalog.json").read_text())
    year=min(datetime.now(timezone.utc).year,2028)
    indexes=[]
    for y in range(2025,max(2026,year)+1):
        indexes.append(scan_year(y))
        time.sleep(2)
    current=[e for i in indexes for e in i["entries"]]
    changes=compare(baseline["entries"],current)
    report={"checked":datetime.now(timezone.utc).isoformat(),"baseline":baseline["retrieved_at"],"scope":"Metadados de índice oficial; alterações aguardam revisão. Não comprova publicação de ato ou vigência.","indexes":[{"year":i["year"],"url":i["url"],"sha256":i["sha256"],"count":len(i["entries"])} for i in indexes],**changes}
    write(path,report)
    print("Monitoramento: "+json.dumps({k:len(v) if isinstance(v,list) else v for k,v in changes.items()}),flush=True)
    for e in changes['added']: print('NOVA '+e['date']+' '+e['url'],flush=True)

def subsidy_candidates(pages):
    from doe_triage import normalize
    results=[]
    blank=[]
    for n,page in enumerate(pages,1):
        text=normalize(page)
        if not text:
            blank.append(n)
        # Busca deliberadamente ampla; sem atribuições, valores ou texto no artefato.
        if re.search(r"\bsubs[ií]dios?\b",text) and re.search(r"\bvereador(?:es|a|as)?\b",text):
            tags=["subsidio_e_vereador"]
            if re.search(r"\b(?:fixa|fixacao|fixados?|fixadas?|reajuste|remuneracao)\b",text): tags.append("fixacao_ou_remuneracao")
            if "2025" in text and "2028" in text: tags.append("anos_2025_e_2028")
            results.append({"page":n,"tags":tags})
    return results,blank

def historical_entries(html,source):
    # O arquivo de 2024 tem edições ambíguas fora da janela. Preservar variantes,
    # não escolher silenciosamente um PDF. Apenas a janela histórica é examinada.
    p=Links();p.feed(html);entries={};unexpected=0
    for href,label in p.links:
        if not label.lower().startswith("doe - edição"): continue
        m=TITLE.fullmatch(label)
        if not m:
            unexpected+=1;continue
        edition, volume, kind, day, month, year=m.groups()
        if int(year)!=2024 or month.lower() not in MONTHS:
            unexpected+=1;continue
        dt=date(2024,MONTHS[month.lower()],int(day)).isoformat()
        if not "2024-07-01"<=dt<="2024-10-31":continue
        u=urljoin(source,href)
        if not allowed(u) or not urlsplit(u).path.lower().endswith(".pdf"):
            unexpected+=1;continue
        e={"edition":int(edition),"date":dt,"kind":kind.lower(),"url":u,"index_url":source}
        entries[(key(e),u)]=e
    rows=sorted(entries.values(),key=lambda e:(key(e),e["url"]))
    variants=len(rows)-len({key(e) for e in rows})
    return rows,variants,unexpected

def budget_hashes(path):
    data=json.loads((ROOT/"data/annual-budget-2025.json").read_text())
    checks=[]
    for source in data["sources"]:
        raw,final,mime=fetch(source["url"],15_000_000)
        if not raw.startswith(b"%PDF-"):raise ValueError("Fonte não retornou PDF")
        h=hashlib.sha256(raw).hexdigest()
        checks.append({"url":source["url"],"final":final,"bytes":len(raw),"sha256":h})
        print(source["url"]+" SHA-256 "+h,flush=True)
        time.sleep(2)
    write(path,{"scope":"Hashes de PDFs de balanço anual; não valida conteúdo ou vigência","checks":checks})

def archive(path):
    source="https://camarateresopolis.com.br/diario-oficial-2024/"
    raw,final,mime=fetch(source,8_000_000)
    if mime!="text/html":raise ValueError("Índice não retornou HTML")
    i={"year":2024,"url":final,"sha256":hashlib.sha256(raw).hexdigest()}
    entries,variants,unexpected=historical_entries(raw.decode("utf-8-sig"),final)
    if not entries or len(entries)>50:
        raise ValueError("Janela histórica vazia ou excessiva")
    scanned=[];failures=[];consecutive=0
    for e in entries:
        time.sleep(3)
        try:
            raw, final, mime=fetch(e["url"],30_000_000)
            if not raw.startswith(b"%PDF-"): raise ValueError("PDF inválido")
            with tempfile.TemporaryDirectory() as tmp:
                pdf=Path(tmp)/"source.pdf";pdf.write_bytes(raw)
                result=subprocess.run(["pdftotext","-layout",str(pdf),"-"],check=True,capture_output=True,timeout=30)
                pages=result.stdout.decode("utf-8",errors="replace").split("\f")
                if pages and not pages[-1]: pages.pop()
            if not pages: raise ValueError("PDF sem páginas extraídas")
            matches,blank=subsidy_candidates(pages)
            scanned.append(dict(e,sha256=hashlib.sha256(raw).hexdigest(),pages=len(pages),candidate_pages=matches,blank_pages=blank))
            for m in matches: print("CANDIDATA "+e["url"]+"#page="+str(m["page"])+" "+", ".join(m["tags"]),flush=True)
            consecutive=0
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            code=exc.code if isinstance(exc,HTTPError) else None
            failures.append(dict(e,error=type(exc).__name__,http_status=code))
            consecutive+=1
            if code in (401,403,429,503) or consecutive>=3:break
    report={"scope":"Janela 01/07–31/10/2024; pistas de texto, sem OCR, não valida vigência nem ausência de ato.","index":{k:i[k] for k in ("year","url","sha256")},"selected":len(entries),"variants_in_window":variants,"unrecognized_index_labels":unexpected,"read":len(scanned),"candidate_pages":sum(len(e["candidate_pages"]) for e in scanned),"results":scanned,"failures":failures,"not_attempted":len(entries)-len(scanned)-len(failures)}
    write(path,report)
    print("RESUMO "+json.dumps({k:report[k] for k in ("selected","read","candidate_pages","not_attempted")}),flush=True)
    if len(scanned)!=len(entries):raise SystemExit("Triagem histórica incompleta")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["monitor","archive","budget"])
    p.add_argument("output",type=Path)
    args=p.parse_args()
    {"monitor":monitor,"archive":archive,"budget":budget_hashes}[args.mode](args.output)
