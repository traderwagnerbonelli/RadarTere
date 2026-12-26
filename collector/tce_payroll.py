"""Diagnóstico agregado TCE-RJ / SIGFIS. Nunca atribui valores a pessoas."""
import argparse
import hashlib
import json
import re
import time
from decimal import Decimal
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import URLError, HTTPError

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
    if type(year) is not int or not 2025<=year<=2028:raise ValueError("Exercício fora da legislatura")
    return BASE+"?"+urlencode({"ano":year,"municipio":"Teresópolis","inicio":0,"limite":LIMIT})

def fetch_once(year):
    with build_opener(NoRedirect()).open(Request(query(year),headers={"User-Agent":"RadarTere/0.11 (auditoria agregada publica)","Accept":"application/json"}),timeout=60) as r:
        if r.geturl()!=query(year) or r.status!=200 or r.headers.get_content_type()!="application/json":
            raise ValueError("Resposta não reconhecida")
        raw=r.read(5_000_001)
    if len(raw)>5_000_000:raise ValueError("Limite de resposta excedido")
    return raw

def fetch(year):
    """Retry once only for a transient timeout on the same public query."""
    try:
        return fetch_once(year)
    except (TimeoutError, URLError) as exc:
        if isinstance(exc, HTTPError) or not (isinstance(exc, TimeoutError) or isinstance(getattr(exc,"reason",None),TimeoutError)):
            raise
        print(f"TCE {year}: timeout de conexão/leitura; uma nova tentativa em 15 s.",flush=True)
        time.sleep(15)
        return fetch_once(year)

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
    a=keyed(tce["monthly"],int(year))
    b={k:r for k,r in keyed(local["monthly"],int(year)).items() if r["records"] is not None}
    for r in local["monthly"]:
        if (r["records"] is None)!=(r["base_total_cents"] is None):
            raise ValueError("CSV com competência incompleta")
        if r["records"] is not None and (type(r["records"]) is not int or r["records"]<=0 or type(r["base_total_cents"]) is not int or r["base_total_cents"]<0):
            raise ValueError("CSV fora do esquema monetário")
    out=[]
    for month in sorted(a.keys()|b.keys()):
        x,y=a.get(month),b.get(month)
        status="somente_tce" if y is None else "somente_csv" if x is None else "coincidencia_numerica" if (x["quantity"],x["remuneration_cents"])==(y["records"],y["base_total_cents"]) else "divergencia_numerica"
        out.append({"competence":month,"tce_quantity":x["quantity"] if x else None,"tce_remuneration_cents":x["remuneration_cents"] if x else None,"csv_records":y["records"] if y else None,"csv_salary_base_cents":y["base_total_cents"] if y else None,"comparison":status})
    return out

def keyed(rows,year):
    out={}
    for r in rows:
        key=r["competence"]
        if not re.fullmatch(fr"{year}-(0[1-9]|1[0-2])",key) or key in out:
            raise ValueError("Competência duplicada ou fora do exercício")
        out[key]=r
    return out

def indexed_years(doc):
    result={}
    for r in doc["years"]:
        year=int(r["year"])
        if year in result or not 2025<=year<=2028:
            raise ValueError("Exercício duplicado ou fora da legislatura")
        keyed(r["monthly"],year)
        result[year]=r
    return result

def changes(current,baseline):
    """Compara somente agregados, nunca transforma diferença em irregularidade."""
    year=current["year"]
    old=keyed(baseline["monthly"],year) if baseline else {}
    new=keyed(current["monthly"],year)
    rows=[]
    for month in sorted(old.keys()|new.keys()):
        a,b=old.get(month),new.get(month)
        if a is None:state="nova_competencia"
        elif b is None:state="competencia_nao_retornada"
        elif (a["quantity"],a["remuneration_cents"])!=(b["quantity"],b["remuneration_cents"]):state="agregado_alterado"
        else:state="inalterado"
        rows.append({"competence":month,"status":state,"review_required":state!="inalterado"})
    return {"baseline_sha256":baseline["sha256"] if baseline else None,
            "response_hash_changed":current["sha256"]!=baseline["sha256"] if baseline else None,
            "months":rows}

def collect(root,fetcher=fetch,today=None,delay=2):
    today=today or datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    if today<date(2025,2,1):raise ValueError("Data anterior à primeira competência fechada")
    local=indexed_years(json.loads((root/"data/payroll-aggregate-review.json").read_text()))
    baseline=json.loads((root/"data/tce-payroll-audit.json").read_text())
    if baseline["unit"]!=UNIT or baseline["group"]!=GROUP or baseline["validated_for_publication"] is not False:
        raise ValueError("Referência revisada fora do escopo")
    previous=indexed_years(baseline)
    # Em janeiro, o último mês encerrado pertence ao exercício anterior.
    last_closed=today.replace(day=1)-timedelta(days=1)
    last_year=min(last_closed.year,2028)
    if any(y>last_year for y in previous):raise ValueError("Relógio anterior à referência")
    years=[]
    for i,year in enumerate(range(2025,last_year+1)):
        if i:time.sleep(delay)
        report=parse(fetcher(year),year)
        if any(r["competence"]>today.strftime("%Y-%m") for r in report["monthly"]):
            raise ValueError("Competência futura inesperada")
        report["comparison"]=compare(report,local[year]) if year in local else []
        report["csv_review_available"]=year in local
        report["changes"]=changes(report,previous.get(year))
        years.append(report)
    return {"scope":"Agregado SIGFIS da categoria Agente Político da unidade Câmara; remuneração conforme campo da API, sem identidade ou comprovação de pagamento. Comparação com CSV revisado, não necessariamente atual. Mudanças exigem revisão e não modificam a prévia.",
            "checked":today.isoformat(),"unit":UNIT,"group":GROUP,"documentation":DOCS,"years":years,
            "baseline_run":baseline["run"],"baseline_checked":baseline["checked"],"validated_for_publication":False}

def main(output):
    result=collect(ROOT)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result,ensure_ascii=False))
    for y in result["years"]:
        statuses=y["changes"]["months"]
        pending=[r for r in statuses if r["review_required"]]
        print(f"TCE {y['year']}: {len(statuses)-len(pending)} inalteradas; {len(pending)} para revisão; hash alterado: {y['changes']['response_hash_changed']}")
        for r in pending:print(f"REVISAR {r['competence']} {r['status']}")
        if not y["csv_review_available"]:print(f"REVISAR {y['year']} sem CSV revisado para confronto")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);main(p.parse_args().output)
