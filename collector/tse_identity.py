"""Read TSE's official 2024 candidate file; report only current/historical council profiles."""
import csv
import hashlib
import io
import json
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import urlsplit
from collector.payroll import norm

SOURCE="https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_2024.zip"
CATALOG="https://dadosabertos.tse.jus.br/dataset/candidatos-2024/resource/af76c401-0972-4ddf-8ea8-00e310ae53b4"
POSSE="https://camarateresopolis.com.br/vereadores-tomam-posse-em-solenidade-na-camara/"
SUBSTITUTION="https://camarateresopolis.com.br/toto-online-assume-mandato-na-camara-de-teresopolis-em-sessao-com-criticas-a-enel-e-fiscalizacao-de-rodovias/"
ROOT=Path(__file__).resolve().parents[1]

# Alternative labels are explicitly present in the Chamber's inauguration report.
ALIASES={"Rangel":["Marcos Rangel"],"Dr. Raimundo Amorim":["Dr. Amorim"],
         "Pastor Sandrinho":["Pr. Sandrinho","Sandrinho"],"Vitinho":["Vitor Nogueira"],
         "Professora Amanda":["Amanda Albuquerque"],"André do Gás":["André Leite de Carvalho"],
         "Dudu do Resgate":["Carlos Eduardo Pimentel Barbosa"],"Cacau Repórter":["José Carlos dos Santos"],
         "Fabinho Filé":["Fabio Branco da Cruz"],"Calé":["Nelcy Soares"],"Caio Pfister":["Caio Pfister da Silva"]}

def name_key(s):
    return " ".join(norm(s).replace(".","").split())

def choose_profiles(current, legacy):
    profiles={}
    for listing in (current,legacy):
        for row in listing["records"]:
            key=name_key(row["name"])
            if key not in profiles:
                profiles[key]={"name":row["name"],"profile_url":row["profile_url"]}
    return list(profiles.values())

def match_candidates(reader, profiles):
    required={"ANO_ELEICAO","SG_UF","NM_UE","DS_CARGO","NM_CANDIDATO","NM_URNA_CANDIDATO"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Esquema TSE inesperado")
    options={}
    for profile in profiles:
        label=profile["name"]
        names=[label]+ALIASES.get(label,[])
        options[label]={name_key(n) for n in names}
    matches={p["name"]:set() for p in profiles}
    local_count=0
    for row in reader:
        if row["ANO_ELEICAO"]!="2024" or row["SG_UF"]!="RJ" or norm(row["NM_UE"])!="teresopolis" or norm(row["DS_CARGO"])!="vereador":
            continue
        local_count+=1
        legal=row["NM_CANDIDATO"].strip()
        ballot=row["NM_URNA_CANDIDATO"].strip()
        if not legal or not ballot:
            continue
        keys={name_key(legal),name_key(ballot)}
        labels=[label for label,expected in options.items() if expected&keys]
        for label in labels:
            matches[label].add((legal,ballot))
    if not local_count:
        raise ValueError("Nenhuma candidatura local identificada")
    # A candidate claimed by more than one profile is not automatically matched.
    ownership={}
    for label, pairs in matches.items():
        for legal,ballot in pairs:
            ownership.setdefault(name_key(legal),set()).add(label)
    result=[]
    for p in profiles:
        pairs=matches[p["name"]]
        if len(pairs)==1:
            legal,ballot=next(iter(pairs))
            if len(ownership[name_key(legal)])==1:
                result.append({**p,"legal_name":legal,"ballot_name":ballot,"candidate_source":SOURCE,
                    "label_source":POSSE if p["name"] in ALIASES else p["profile_url"],
                    "status":"exact_candidate_match","mandate_not_confirmed_by_candidate_data":True})
                continue
        result.append({**p,"status":"ambiguous" if pairs else "unmatched"})
    return {"local_candidates":local_count,"profiles":len(profiles),
        "exact_candidates":sum(r["status"]=="exact_candidate_match" for r in result),
        "records":result,"validated_for_publication":False}

class OfficialOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u=urlsplit(newurl)
        if u.scheme!="https" or u.hostname!="cdn.tse.jus.br" or u.username or u.password:
            raise ValueError("Redirecionamento fora do host oficial")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def main():
    current=json.loads((ROOT/"site/data/vereadores.json").read_text(encoding="utf-8"))
    legacy=json.loads((ROOT/"data/roster-legacy-2026-12-13.json").read_text(encoding="utf-8"))
    profiles=choose_profiles(current,legacy)
    req=urllib.request.Request(SOURCE,headers={"User-Agent":"RadarTere/0.1 (public civic data research)"})
    with tempfile.TemporaryFile() as tmp:
        digest=hashlib.sha256()
        size=0
        with urllib.request.build_opener(OfficialOnly()).open(req,timeout=60) as response:
            while True:
                chunk=response.read(1024*1024)
                if not chunk:
                    break
                size+=len(chunk)
                if size>180_000_000:
                    raise ValueError("Arquivo oficial acima do limite de segurança")
                digest.update(chunk)
                tmp.write(chunk)
        tmp.seek(0)
        with zipfile.ZipFile(tmp) as archive:
            selected=[f for f in archive.infolist() if f.filename.rsplit("/",1)[-1].lower()=="consulta_cand_2024_rj.csv"]
            if len(selected)!=1 or selected[0].file_size>100_000_000:
                raise ValueError("CSV RJ não identificado com segurança")
            with archive.open(selected[0]) as file:
                with io.TextIOWrapper(file,encoding="latin-1",newline="") as decoded:
                    result=match_candidates(csv.DictReader(decoded,delimiter=";"),profiles)
        result.update({"catalog":CATALOG,"source":SOURCE,"sha256":digest.hexdigest(),"bytes":size,
            "inauguration_source":POSSE,"substitution_source":SUBSTITUTION})
        # No electoral identifiers, private columns, unrelated candidates, or raw ZIP are persisted.
        print(json.dumps({"candidate_identity_audit":result},ensure_ascii=False))

if __name__=="__main__":
    main()
