"""Structured candidate references in official news. Never publishes counts as facts."""
import csv
import json
import re
from pathlib import Path
try:
    from .wp_vote_monitor import normalize, source_ok
except ImportError:
    from wp_vote_monitor import normalize, source_ok

ROOT = Path(__file__).resolve().parents[1]
TYPES={
    "projeto de lei complementar":"PLC","plc":"PLC",
    "projeto de decreto legislativo":"PDL","pdl":"PDL",
    "projeto de resolucao":"PR","pr":"PR",
    "projeto de lei":"PL","pl":"PL",
    "requerimento de apoio":"REQ-APOIO",
    "requerimento":"REQ","indicacao":"IND","mocao":"MOC",
}
# Avoid matching "Lei 123/2025", protocol numbers or unnumbered statements.
TYPE_PATTERN="|".join(re.escape(k) for k in sorted(TYPES,key=len,reverse=True))
REF=re.compile(r"\b(?P<kind>"+TYPE_PATTERN+r")\b\s*[-–]?\s*(?:n\s*[º°o.]*\s*|n[úu]mero\s*)?(?P<num>\d{1,6})\s*/\s*(?P<year>20\d{2}|\d{2})(?!\d)")
def identifiers(html):
    value=normalize(html)
    result=set()
    for m in REF.finditer(value):
        year=int(m["year"])
        if year<100:
            # Two-digit years in this contemporary source; never infer absent years.
            year+=2000
        if not 2024<=year<=2028 or int(m["num"])==0:
            continue
        result.add(f"{TYPES[m['kind']]}-{int(m['num']):03d}-{year}")
    return sorted(result)

def reviewed_pairs(root=ROOT):
    def read(name):
        return json.loads((root/"data"/name).read_text(encoding="utf-8"))
    pairs=set()
    for r in read("legislative-news-evidence-2026.json")["records"]:
        pairs.add((r["id"],r["source"]))
        for event in r.get("followups",[]):
            pairs.add((r["id"],event["source"]))
    for r in read("legislative-evidence.json")["records"]:
        pairs.add((r["proposal_id"],r["reference_source"]))
    s=read("session-evidence-2025-01-21.json")
    for item in s["items"]:
        pairs.add((item["id"],s["news"]))
        pairs.add((item["id"],s["convocation_news"]))
        for event in item.get("followups",[]):
            pairs.add((item["id"],event["source"]))
    if not all(source_ok(src) for _,src in pairs):
        raise ValueError("Fonte revisada não permitida")
    return pairs

def build_report(posts,reviewed):
    rows=[]
    seen=set()
    known_ids={i for i,_ in reviewed}
    for p in posts:
        if not source_ok(p["source"]):
            raise ValueError("Fonte não permitida")
        for i in identifiers(p["html"]):
            key=(i,p["source"])
            if key in seen:
                continue
            seen.add(key)
            rows.append({"candidate_id":i,"source":p["source"],"post_id":p["post_id"],"published":p["published"],
                         "modified":p["modified"],"content_sha256":p["content_sha256"],"response_sha256":p["response_sha256"],
                         "review_status":"referencia_revisada" if key in reviewed else ("nova_fonte_para_id_conhecido" if i in known_ids else "id_candidato_nao_revisado")})
    rows.sort(key=lambda r:(r["candidate_id"],r["source"]))
    return {"scope":"Referências textuais numeradas, não proposições confirmadas nem inventário completo. Sem atribuição automática de autoria, finalidade, aprovação, presença ou votos.",
            "unique_candidate_ids":len({r["candidate_id"] for r in rows}),
            "unique_reference_pairs":len(rows),
            "unreviewed_pairs":sum(r["review_status"]!="referencia_revisada" for r in rows),
            "unreviewed_ids":sorted({r["candidate_id"] for r in rows if r["review_status"]=="id_candidato_nao_revisado"}),
            "new_reference_pairs":[{"candidate_id":r["candidate_id"],"source":r["source"],"status":r["review_status"]} for r in rows if r["review_status"]!="referencia_revisada"],
            "reviewed_pairs_not_detected":[{"candidate_id":i,"source":s} for i,s in sorted(reviewed-seen)],
            "records":rows}

def save_csv(report,path):
    fields=["candidate_id","source","post_id","published","modified","content_sha256","response_sha256","review_status"]
    with path.open("w",encoding="utf-8",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=fields)
        writer.writeheader()
        writer.writerows(report["records"])
