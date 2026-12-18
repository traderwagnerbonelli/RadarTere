"""Diagnóstico agregado TCE-RJ / SIGFIS. Nunca atribui valores a pessoas."""
import argparse
import hashlib
import json
import re
import time
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler

BASE="https://dados.tcerj.tc.br/api/v1/situacao_funcional"
DOCS="https://dados.tcerj.tc.br/api/v1/docs"
ROOT=Path(__file__).resolve().parents[1]
LIMIT=1000
UNIT="CAMARA TERESOPOLIS"
GROUP="Agente Político"

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError("Redirecionamento inesperado")

def query(year):
    if year not in (2025,2026):raise ValueError("Exercício fora do piloto")
    return BASE+"?"+urlencode({"ano":year,"municipio":"Teresópolis","inicio":0,"limite":LIMIT})

def fetch(year):
    with build_opener(NoRedirect()).open(Request(query(year),headers={"User-Agent":"RadarTere/0.11 (auditoria agregada publica)","Accept":"application/json"}),timeout=60) as r:
        if r.geturl()!=query(year) or r.status!=200 or r.headers.get_content_type()!="application/json":
            raise ValueError("Resposta não reconhecida")
        raw=r.read(5_000_001)
    if len(raw)>5_000_000:raise ValueError("Limite de resposta excedido")
    return raw

def cents(value):
    if isinstance(value,bool) or not isinstance(value,(int,Decimal)):
        raise ValueError("Valor monetário não numérico")
    n=Decimal(value)*100
    if not n.is_finite() or n<0 or n!=n.to_integral_value():raise ValueError("Valor fora de centavos")
    return int(n)

def parse(raw,year):
    doc=json.loads(raw,parse_float=Decimal)
    rows=doc["SituacoesFuncionais"]
    if not isinstance(rows,list) or type(doc["Count"]) is not int or doc["Count"]!=len(rows) or not 0<len(rows)<LIMIT:
        raise ValueError("Resposta vazia, incompleta ou no limite de paginação")
    filtered={}
    for row in rows:
        if type(row["Ano"]) is not int or row["Ano"]!=year or not re.fullmatch(fr"{year}/(0[1-9]|1[0-2])",row["Anomes"]):
            raise ValueError("Competência divergente")
        if row["UnidadeGestora"]!=UNIT:continue
        if row["SituacaoFuncional"]!=GROUP and row["Grupo"]!=GROUP:continue
        if row["SituacaoFuncional"]!=GROUP or row["Grupo"]!=GROUP:
            raise ValueError("Grupo e situação divergentes")
        month=row["Anomes"].replace("/","-")
        if month in filtered or type(row["Quantidade"]) is not int or row["Quantidade"]<=0:
            raise ValueError("Competência duplicada ou quantidade inválida")
        filtered[month]={"competence":month,"quantity":row["Quantidade"],"remuneration_cents":cents(row["Remuneracao"])}
    if not filtered:raise ValueError("Nenhum agregado da Câmara identificado")
    return {"year":year,"source":query(year),"sha256":hashlib.sha256(raw).hexdigest(),"returned_rows":len(rows),"monthly":[filtered[k] for k in sorted(filtered)]}

def compare(tce,local):
    year=str(tce["year"])
    if year!=local["year"]:raise ValueError("Exercícios diferentes")
    a={r["competence"]:r for r in tce["monthly"]}
    b={r["competence"]:r for r in local["monthly"] if r["records"] is not None}
    out=[]
    for month in sorted(a.keys()|b.keys()):
        x,y=a.get(month),b.get(month)
        status="somente_tce" if y is None else "somente_csv" if x is None else "coincidencia_numerica" if (x["quantity"],x["remuneration_cents"])==(y["records"],y["base_total_cents"]) else "divergencia_numerica"
        out.append({"competence":month,"tce_quantity":x["quantity"] if x else None,"tce_remuneration_cents":x["remuneration_cents"] if x else None,"csv_records":y["records"] if y else None,"csv_salary_base_cents":y["base_total_cents"] if y else None,"comparison":status})
    return out

def main(output):
    local=json.loads((ROOT/"data/payroll-aggregate-review.json").read_text())
    years=[]
    for i,year in enumerate((2025,2026)):
        if i:time.sleep(2)
        report=parse(fetch(year),year)
        report["comparison"]=compare(report,next(y for y in local["years"] if y["year"]==str(year)))
        years.append(report)
    result={"scope":"Agregado SIGFIS da categoria Agente Político da unidade Câmara; remuneração conforme campo da API, sem identidade ou comprovação de pagamento. Coincidência numérica não prova equivalência contábil ao salário-base do CSV.","unit":UNIT,"group":GROUP,"documentation":DOCS,"years":years,"validated_for_publication":False}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result,ensure_ascii=False))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);main(p.parse_args().output)
