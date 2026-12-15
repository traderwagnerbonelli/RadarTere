"""Check public documented accounting endpoints; do not expose returned values."""
import json
import time
from urllib.parse import urlencode
from finance_api_probe import BASE, probe

def candidates():
    common={"ConectarExercicio":"2026","Empresa":"1","MostraDadosConsolidado":"False"}
    period={"DiaInicioPeriodo":"01","MesInicialPeriodo":"11","DiaFinalPeriodo":"30","MesFinalPeriodo":"11","Ano":"2026"}
    return [
        ("despesas_orgao", "Despesas",dict(common,**period,Listagem="DespesasPorOrgao")),
        ("emendas_cadastro","Transferencias",dict(common,Listagem="CadEmendasImpositivas")),
        ("contratos","LicitacoesEContratos",dict(common,Listagem="Contratos",Ano="2026",ContratosApenasPublicados="True")),
    ]

if __name__=="__main__":
    results=[]
    for label,route,params in candidates():
        row=probe(BASE+"VersaoJson/"+route+"/?"+urlencode(params))
        row["test"]=label
        results.append(row)
        time.sleep(5)
    print(json.dumps(results,ensure_ascii=False,indent=2))
