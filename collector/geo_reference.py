"""Auditoria de cadastro de logradouros 2026, sem geocodificação nem inferência de bairro."""
import argparse
import csv
import hashlib
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
HOST="dados.teresopolis.rj.gov.br"
RESOURCE="13e8f91b-8923-4eff-ab61-db4e6f9b60cb"
CATALOG="https://dados.teresopolis.rj.gov.br/dataset/logradouros-publicos"
METADATA=f"https://{HOST}/api/3/action/resource_show?id={RESOURCE}"
CSV_URL=f"https://{HOST}/dataset/b78355f7-1c5d-4c2e-bf50-06f28c9e0a3f/resource/{RESOURCE}/download/relacao_de_cep_de_teresopolis.csv"

def official(url):
    u=urlsplit(url)
    return u.scheme=="https" and u.hostname==HOST and not u.username and not u.password and u.port in (None,443)

class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not official(newurl):
            raise ValueError("Redirecionamento externo")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def get(url, limit=2_000_000):
    if not official(url):
        raise ValueError("Origem não oficial")
    with build_opener(SafeRedirect()).open(Request(url,headers={"User-Agent":"RadarTere/0.1 (auditoria de referencia publica)"}),timeout=35) as res:
        if not official(res.geturl()):
            raise ValueError("Origem final não oficial")
        raw=res.read(limit+1)
        if len(raw)>limit:
            raise ValueError("Limite excedido")
        return raw,res.geturl(),res.headers.get_content_type()

def norm(s):
    return " ".join("".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(c)).split())

def parse_csv(raw):
    text=raw.decode("utf-8-sig")
    dialect=csv.Sniffer().sniff(text[:8192],delimiters=",;\t")
    reader=csv.DictReader(io.StringIO(text),dialect=dialect)
    headers=reader.fieldnames or []
    normalized=[norm(x) for x in headers]
    if len(set(normalized))!=len(headers):
        raise ValueError("Cabeçalhos repetidos")
    rows=list(reader)
    if not rows or any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError("Linhas inconsistentes")
    # Não inventar coluna nem aplicar equivalência aproximada.
    candidates=[h for h in headers if norm(h) in {"bairro","bairros","nome do bairro","nome bairro"}]
    result={"columns":headers,"rows":len(rows),"delimiter":dialect.delimiter,"bairro_column":None}
    if {"CEP","LOCALIDADE"} <= set(headers):
        result["cep_pattern_by_column"]={h:sum(bool(re.fullmatch(r"\d{5}-?\d{3}",r[h].strip())) for r in rows) for h in ("CEP","LOCALIDADE")}
        result["city_literal_by_column"]={h:sum(r[h].strip()=="Teresópolis/RJ" for r in rows) for h in ("CEP","LOCALIDADE")}
        result["cep_localidade_inconsistency"]=(result["cep_pattern_by_column"]["CEP"]==0 and
            result["cep_pattern_by_column"]["LOCALIDADE"]>0)

    if len(candidates)!=1:
        return result,set()
    col=candidates[0]
    names={r[col].strip() for r in rows if r[col].strip()}
    result.update(bairro_column=col,distinct_labels=len(names),blank_bairro=sum(not r[col].strip() for r in rows))
    return result,names

def reconcile(labels,names):
    index={}
    for name in names:
        index.setdefault(norm(name),set()).add(name)
    result=[]
    for label in labels:
        matched=sorted(index.get(norm(label),[]))
        result.append({"documented_label":label,"status":"exact_normalized" if len(matched)==1 else
                       ("ambiguous_normalized" if matched else "not_matched"),"matches":matched})
    return result

def run(input_csv=None, acquisition=None):
    # Metadados API são independentes do download: não afirmar API validada se falhar.
    if input_csv is not None:
        raw=input_csv.read_bytes()
        final=CSV_URL
        mime="text/csv"
        meta={"status":"unverified","url":METADATA,"note":"CSV baixado pelo botão público; metadados API não verificados"}
    else:
        raw,final,mime,meta=retrieve_csv()
    profile,names=parse_csv(raw)
    neighborhoods=json.loads((ROOT/"site/data/bairros.json").read_text(encoding="utf-8"))["records"]
    labels=sorted({r["bairro"] for r in neighborhoods})
    doc=json.loads((ROOT/"data/legislative-evidence.json").read_text(encoding="utf-8"))
    labels=sorted(set(labels)|{loc["label"] for r in doc["records"] for loc in r["localities"]})
    matches=reconcile(labels,names) if profile["bairro_column"] else []
    print(f"Metadados CKAN: {meta['status']}; CSV: {len(raw)} bytes; {profile['rows']} linhas; colunas: {profile['columns']}",flush=True)
    print(f"Conciliação: {sum(r['status']=='exact_normalized' for r in matches)}/{len(matches)} rótulos exatos; rótulos do CSV: {profile.get('distinct_labels')}",flush=True)
    print(f"Inconsistência CEP/LOCALIDADE: {profile.get('cep_localidade_inconsistency')}",flush=True)
    return {"scope":"Cadastro de CEP de 2026, referência de nomes; não comprova limites, status administrativo ou ocorrências.",
            "checked_at":datetime.now(timezone.utc).isoformat(),"catalog":CATALOG,"acquisition":acquisition or "consulta direta","metadata":meta,
            "csv":{"url":final,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"mime":mime,**profile},
            "comparisons":matches,"bairro_labels":sorted(names),"validated_for_publication":False}

def retrieve_csv():
    try:
        raw,final,mime=get(METADATA)
        j=json.loads(raw)
        result=j.get("result",{})
        if not j.get("success") or result.get("id")!=RESOURCE or not official(result.get("url","")):
            raise ValueError("Recurso inesperado")
        meta={"status":"verified","url":final,"sha256":hashlib.sha256(raw).hexdigest(),
              "resource_id":RESOURCE,"download_url":result["url"],"format":result.get("format")}
        if str(result.get("format","")).upper()!="CSV":
            raise ValueError("Formato do recurso não confirmado")
        url=result["url"]
    except (OSError,ValueError,TypeError) as exc:
        meta={"status":"unverified","url":METADATA,"error_type":type(exc).__name__}
        url=CSV_URL
    raw,final,mime=get(url)
    return raw,final,mime,meta

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=Path("audit/geo-reference.json"))
    p.add_argument("--input-csv",type=Path)
    p.add_argument("--acquisition",choices=["browser-public-download","manual-public-download"])
    a=p.parse_args()
    if bool(a.input_csv)!=bool(a.acquisition):
        p.error("Informe origem para CSV local")
    result=run(a.input_csv,a.acquisition)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
