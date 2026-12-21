"""TSE 2024 official vote totals joined to previously reviewed candidate identity."""
import csv
import hashlib
import io
import json
import os
import re
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from collector.tse_identity import name_key

ROOT=Path(__file__).resolve().parents[1]
SOURCE="https://cdn.tse.jus.br/estatistica/sead/odsele/votacao_candidato_munzona/votacao_candidato_munzona_2024.zip"
CATALOG="https://dadosabertos.tse.jus.br/dataset/resultados-2024/resource/c5e1bff9-98f1-4d3b-b944-37cd22c84112"
FIELDS={"ANO_ELEICAO","SG_UF","NM_MUNICIPIO","DS_CARGO","NR_TURNO","SQ_CANDIDATO","NM_CANDIDATO","NM_URNA_CANDIDATO","NR_ZONA","QT_VOTOS_NOMINAIS","CD_MUNICIPIO"}
def extract(reader, identities):
    if not FIELDS.issubset(reader.fieldnames or []): raise ValueError("Esquema TSE inesperado: "+str(sorted(set(FIELDS)-set(reader.fieldnames or []))))
    by_pair={}
    for row in identities:
        if row["status"]!="exact_candidate_match": raise ValueError("Identidade sem conciliação")
        pair=(name_key(row["legal_name"]), name_key(row["ballot_name"]))
        if pair in by_pair: raise ValueError("Identidades repetidas")
        by_pair[pair]=row["profile_url"].rstrip("/").split("/")[-1]
    found={}
    local=set()
    for row in reader:
        if (row["ANO_ELEICAO"],row["SG_UF"],name_key(row["NM_MUNICIPIO"]),name_key(row["DS_CARGO"]),row["NR_TURNO"])!=("2024","RJ","teresopolis","vereador","1"): continue
        if row["CD_MUNICIPIO"]!="59153": raise ValueError("Código municipal divergente")
        sq=row["SQ_CANDIDATO"]; zone=row["NR_ZONA"]
        if not sq.isdigit() or not zone.isdigit() or (sq,zone) in local: raise ValueError("Registro candidato/zona inválido ou repetido")
        local.add((sq,zone))
        pair=(name_key(row["NM_CANDIDATO"]),name_key(row["NM_URNA_CANDIDATO"]))
        if pair not in by_pair: continue
        key=by_pair[pair]; n=row["QT_VOTOS_NOMINAIS"]
        if not n.isdigit(): raise ValueError("Votos inválidos")
        record=found.setdefault(key,{"id":key,"candidate_id":sq,"votes":0,"zones":[]})
        if record["candidate_id"]!=sq: raise ValueError("Candidatura ambígua")
        record["votes"]+=int(n);record["zones"].append(int(zone))
    if set(found)!=set(by_pair.values()): raise ValueError("Perfis sem correspondência: "+str(sorted(set(by_pair.values())-set(found))))
    if len({r["candidate_id"] for r in found.values()})!=len(found):raise ValueError("Candidatura compartilhada")
    for r in found.values():r["zones"].sort()
    return sorted(found.values(),key=lambda x:x["id"]),len(local)

def main():
    req=urllib.request.Request(SOURCE,headers={"User-Agent":"RadarTere public-data research/1.0"})
    with urllib.request.urlopen(req,timeout=90) as res:
        if res.geturl()!=SOURCE: raise ValueError("Origem alterada")
        raw=res.read(250_000_001)
    if len(raw)>250_000_000:raise ValueError("Arquivo excede limite")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names=[n for n in archive.namelist() if re.fullmatch(r"votacao_candidato_munzona_2024_RJ\.csv",Path(n).name,re.I)]
        if len(names)!=1:raise ValueError("CSV RJ não identificado")
        info=archive.getinfo(names[0])
        if info.file_size>180_000_000:raise ValueError("CSV excede limite")
        ids=json.loads((ROOT/"data/tse-identity-2024.json").read_text(encoding="utf-8"))["records"]
        with archive.open(names[0]) as file:
            records,local_rows=extract(csv.DictReader(io.TextIOWrapper(file,encoding="latin-1"),delimiter=";"),ids)
    result={"source":SOURCE,"catalog":CATALOG,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"checked":datetime.now(timezone.utc).date().isoformat(),"run":os.environ["GITHUB_SERVER_URL"]+"/"+os.environ["GITHUB_REPOSITORY"]+"/actions/runs/"+os.environ["GITHUB_RUN_ID"],"municipality":"Teresópolis/RJ","year":2024,"turn":1,"field":"QT_VOTOS_NOMINAIS","local_rows":local_rows,"records":records}
    print(json.dumps(result,ensure_ascii=False))
if __name__=="__main__":main()
