"""Cruza diagnósticos SIP e TCE do mesmo ciclo, sem publicar nem inferir pagamento."""
import argparse
import json
import re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from collector.payroll import SOURCE
from collector.tce_payroll import parse,fetch,compare,query,keyed

def read_sip(path,year):
    if path.stat().st_size>2_000_000:raise ValueError("Diagnóstico acima do limite")
    audits=[]
    for line in path.read_text(encoding="utf-8").splitlines():
        try:doc=json.loads(line)
        except json.JSONDecodeError:raise ValueError("Linha de diagnóstico inválida")
        if not isinstance(doc,dict):raise ValueError("Objeto de diagnóstico inválido")
        if "annual_csv_audit" in doc:audits.append(doc["annual_csv_audit"])
    if len(audits)!=1:raise ValueError("Auditoria anual ausente ou duplicada")
    a=audits[0]
    if a["year"]!=str(year) or a["source"]!=SOURCE or a["validated_for_publication"] is not False or a["independent_document_audit"] is not False or not re.fullmatch("[a-f0-9]{64}",a["sha256"]):
        raise ValueError("Proveniência SIP inválida")
    records=keyed(a["monthly_reports"],year)
    if list(records)!=[f"{year}-{m:02}" for m in range(1,len(records)+1)] or not records:
        raise ValueError("Competências ausentes ou fora de ordem")
    months=[]
    for month,r in records.items():
        count,value=r["monthly_records"],r["base_total_cents"]
        if r["validated_for_publication"] is not False:
            raise ValueError("Estado de publicação inesperado")
        if count is None:
            if value is not None or r["status"]!="sem_referencia_identificada":
                raise ValueError("Competência vazia não reconhecida")
        elif (type(count) is not int or count<=0 or type(value) is not int or value<0 or r["internal_reconciliation"] is not True or r["source"]!=SOURCE or r["sha256"]!=a["sha256"] or r["coverage"]!="servidores ativos; referência folha mensal; cargo exato vereador"):
            raise ValueError("Competência SIP inválida")
        months.append({"competence":month,"records":count,"base_total_cents":value})
    known=[r for r in months if r["records"] is not None]
    if not known or a["covered_months"]!=len(known) or a["partial_base_total_cents"]!=sum(r["base_total_cents"] for r in known):
        raise ValueError("Quantidade ou soma SIP divergente")
    return {"year":str(year),"source":SOURCE,"sha256":a["sha256"],"monthly":months}

def crosscheck(sip_path,year,fetcher=fetch):
    query(year) # confirma intervalo da legislatura antes de usar fontes
    sip=read_sip(sip_path,year)
    tce=parse(fetcher(year),year)
    rows=compare(tce,sip)
    summary={state:sum(r["comparison"]==state for r in rows) for state in ("coincidencia_numerica","divergencia_numerica","somente_tce","somente_csv")}
    return {"checked":datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat(),"year":year,
            "scope":"Conferência de agregados recém-coletados no mesmo ciclo. Não comprova equivalência contábil, pagamento, legalidade ou identidade. Não preencher lacunas ou publicar automaticamente.",
            "sip_source":sip["source"],"sip_sha256":sip["sha256"],"tce_source":tce["source"],"tce_sha256":tce["sha256"],
            "comparison":rows,"summary":summary,"validated_for_publication":False}

def main():
    p=argparse.ArgumentParser();p.add_argument("year",type=int);p.add_argument("sip",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    d=crosscheck(a.sip,a.year)
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n")
    print("Conferência recém-coletada "+str(a.year)+": "+json.dumps(d["summary"],ensure_ascii=False))

if __name__=="__main__":main()
