"""Revalidar localmente o CSV de 2025 já conciliado pela exportação pública.
Não copiar o CSV ao repositório. Imprime somente contagens e hashes.
"""
import argparse
import hashlib
import json
from pathlib import Path
from collector.payroll import ingest
from collector.payroll_identity import audit_identity

CSV_SHA="3560b877996e08c878a282b00f913939260b76ad04e39f75cf247cac9cb0fc81"
CANDIDATE_SHA="c4a17512b3927ce932fe5548d76c986c63fe0fbe1a9a01f7f2f4a1aad0d84a49"
RUN="https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49714949181"

def verify(raw,candidates):
    if hashlib.sha256(raw).hexdigest()!=CSV_SHA or len(raw)!=26097:
        raise ValueError("Arquivo diferente da exportação conciliada; revisar novamente")
    if candidates["sha256"]!=CANDIDATE_SHA:
        raise ValueError("Fonte eleitoral diferente da versão revisada")
    snapshots=[ingest(raw,f"2025-{m:02}",21,18729457 if m==8 else 18939900) for m in range(2,13)]
    if sum(s["total_cents"] for s in snapshots)!=208128457:
        raise ValueError("Totais não conciliados")
    result=audit_identity(snapshots,candidates)
    return dict(result,year=2025,csv_sha256=CSV_SHA,bytes=len(raw),source_run=RUN,
                scope="Folha mensal de servidores ativos, cargo exato VEREADOR; fevereiro a dezembro de 2025. Correspondência nominal não comprova exercício contínuo ou pagamento.")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("csv",type=Path)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    candidates=json.loads((root/"data/tse-identity-2024.json").read_text(encoding="utf-8"))
    print(json.dumps(verify(a.csv.read_bytes(),candidates),ensure_ascii=False,indent=2))
