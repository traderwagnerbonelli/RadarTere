"""Reviewed citizen follow-up and conservative grouping of distinct formal requests."""
from collections import defaultdict
from unicodedata import normalize
from urllib.parse import urlsplit

CONTACTS = {
    "fabinho-file": (None, "(21) 2742-1766 · ramal 213"),
    "andre-do-gas": ("andredogasvereador@outlook.com", "(21) 2742-1766 · ramal 230"),
    "rangel": ("gabineterangel@gmail.com", "(21) 2742-1766 · ramal 245"),
    "vitinho": ("gabinetevereadorvitornogueira@gmail.com", "(21) 2742-1766 · ramal 239"),
}
CASES = {
    "nota-2025-03-06-agua-quente-requerimento": ("Água Quente", None, "Meio ambiente", ["fabinho-file"]),
    "nota-2025-05-15-rj130": ("Motas e Soledade", "RJ-130", "Vias e trânsito", ["rangel", "vitinho"]),
    "nota-2026-03-05-meudon-cameras": ("Jardim Meudon", None, "Segurança", ["andre-do-gas"]),
}

def key(value):
    return " ".join(normalize("NFD", value.casefold()).encode("ascii", "ignore").decode().split())

def group_recurrences(rows):
    """Only reviewed primary records, different IDs and dates, same street, locality and topic."""
    by_id = {}
    for r in rows:
        if r.get("primary_evidence") is not True or not all(r.get(k) for k in ("formal_id", "street", "locality", "topic", "date")):
            continue
        if urlsplit(r.get("source", "")).scheme != "https" or urlsplit(r["source"]).hostname != "camarateresopolis.com.br":
            continue
        # For future primary data, the normalized record must have a stable canonical ID.
        identity = r["formal_id"]
        if identity in by_id and by_id[identity] != r:
            raise ValueError("Matéria com registros conflitantes; conciliar antes de agrupar")
        by_id[identity] = r
    groups = defaultdict(list)
    for r in by_id.values():
        groups[tuple(key(r[k]) for k in ("street", "locality", "topic"))].append(r)
    result = []
    for items in groups.values():
        if len(items) < 2 or len({r["date"] for r in items}) < 2:
            continue
        items.sort(key=lambda x: x["date"], reverse=True)
        result.append({"street":items[0]["street"],"locality":items[0]["locality"],"topic":items[0]["topic"],
                       "records":items,"count":len(items)})
    return sorted(result, key=lambda x: (-x["count"], x["street"]))

def project_followup(notes, people):
    by_id = {r["id"]:r for r in notes}
    cases = []
    for note_id, (locality, street, topic, ids) in CASES.items():
        r = by_id[note_id]
        if [p["id"] for p in r["people"]] != ids or any(p not in people for p in ids):
            raise ValueError("Vínculo de gabinete divergente")
        cases.append({"id":note_id,"locality":locality,"street":street,"topic":topic,"date":r["date"],
                      "title":r["title"],"kind":r["kind"],"source":r["source"],"people":r["people"],
                      "formal_id":None,"primary_evidence":False})
    contacts = {p:{"name":people[p],"email":email,"phone":phone,
                   "source":"https://camarateresopolis.com.br/vereador/"+p+"/",
                   "checked":"2026-12-26"} for p,(email,phone) in CONTACTS.items()}
    return {"scope":"Pedidos e cobranças noticiados; sem confirmação de execução ou de repetição formal.",
            "cases":sorted(cases,key=lambda r:r["date"],reverse=True),
            "recurrences":group_recurrences(cases),"contacts":contacts}

def parliamentary_base(raw, coverage):
    """Explicitly scoped aggregate; original audit flags remain intact."""
    if raw["validated_for_publication"] is not False or raw["independent_document_audit"] is not False:
        raise ValueError("Revisão financeira alterada")
    if raw["source"] != coverage["source"] or len(raw["years"]) != 2 or len(coverage["years"]) != 2:
        raise ValueError("Fonte ou cobertura divergente")
    result=[]
    latest=None
    for y, cov, year in zip(raw["years"], coverage["years"], (2025,2026)):
        if (y["year"],cov["year"],y["sha256"],y["run"]) != (str(year),year,cov["sha256"],cov["evidence"]):
            raise ValueError("Proveniência financeira divergente")
        if [r["competence"] for r in y["monthly"]] != [f"{year}-{m:02}" for m in range(1,13)]:
            raise ValueError("Competências inválidas")
        rows=[r for r in y["monthly"] if r["base_total_cents"] is not None]
        if [int(r["competence"][-2:]) for r in rows] != cov["months"] or sum(r["records"] for r in rows)!=cov["rows"]:
            raise ValueError("Cobertura divergente")
        if any(type(r["base_total_cents"]) is not int or r["records"]!=21 or r["base_total_cents"]<=0 for r in rows):
            raise ValueError("Valor inválido")
        latest=max(rows,key=lambda r:r["competence"])
        total=sum(r["base_total_cents"] for r in rows)
        if total!=y["partial_base_total_cents"] or total!={2025:208128457,2026:227278800}[year]:
            raise ValueError("Soma fora do escopo revisado")
        result.append({"year":year,"months":len(rows),"total_cents":total,"source_run":y["run"],"sha256":y["sha256"]})
    total=sum(r["total_cents"] for r in result)
    if total!=raw["partial_base_total_cents"]:raise ValueError("Total divergente")
    # A média do cargo não autoriza atribuição de salário nominal.
    avg, remainder=divmod(latest["base_total_cents"],latest["records"])
    if remainder: avg += int(2*remainder>=latest["records"])
    reference={"competence":latest["competence"],"records":latest["records"],"total_cents":latest["base_total_cents"],"mean_cents":avg,"source_run":result[-1]["source_run"],"scope":"Média de salário-base por vínculo registrado no cargo VEREADOR; não é valor individual ou pagamento efetivo."}
    return {"monthly_reference":reference,"total_cents":total,"competences":sum(r["months"] for r in result),"years":result,
            "source":raw["source"],"scope":"Soma parcial de salário-base registrado na folha mensal, cargo exato VEREADOR. Não comprova pagamento efetivo, não inclui janeiro/2025, nem significa remuneração líquida ou total da legislatura.",
            "missing":["2025-01"],"independent_audit":False}
