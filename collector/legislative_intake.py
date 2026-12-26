"""Validate normalized legislative evidence in quarantine; never write site data."""
import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

KINDS = {"propositions", "sessions", "attendance", "votes"}
START, END = date(2025, 1, 1), date(2028, 12, 31)
HOSTS = {"camarateresopolis.com.br", "www.camarateresopolis.com.br",
         "doe.camarateresopolis.com.br", "teresopolis.rj.leg.br"}


def required(row, key):
    val = row.get(key)
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"campo obrigatório: {key}")
    return val.strip()


def dated(row, key, cutoff):
    raw = required(row, key)
    val = date.fromisoformat(raw)
    if val.isoformat() != raw or not START <= val <= min(END, cutoff):
        raise ValueError(f"data fora da legislatura ou da coleta: {key}")
    return val


def evidence(row, sources):
    sid = required(row, "evidence_id")
    required(row, "reference")
    if sid not in sources:
        raise ValueError("evidência não cadastrada")


def validate(package, known_people, evidence_dir, cutoff):
    """Structural checks only: neither source authenticity nor facts are certified."""
    if package.get("schema_version") != 1:
        raise ValueError("versão desconhecida")
    if set(package) != {"schema_version", "sources"} | KINDS:
        raise ValueError("estrutura de pacote inválida")
    root = Path(evidence_dir).resolve()
    sources = {}
    for s in package["sources"]:
        sid = required(s, "id")
        if sid in sources:
            raise ValueError("fonte duplicada")
        link = urlsplit(required(s, "official_url"))
        if (link.scheme != "https" or link.hostname not in HOSTS
                or link.username or link.password or link.port not in (None, 443)):
            raise ValueError("origem não permitida; requer revisão de fonte")
        filename = required(s, "file")
        path = (root / filename).resolve()
        if path.parent != root or Path(filename).name != filename:
            raise ValueError("arquivo fora da quarentena")
        expected = required(s, "sha256")
        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError("hash inválido")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("hash do documento divergente")
        sources[sid] = s

    def unique(rows, fields):
        seen = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("registro inválido")
            evidence(row, sources)
            key = tuple(required(row, field) for field in fields)
            if key in seen:
                raise ValueError(f"registro duplicado ou conflitante: {fields}")
            seen[key] = row
        return seen

    props = unique(package["propositions"], ("id",))
    sessions = unique(package["sessions"], ("id",))
    attend = unique(package["attendance"], ("session_id", "person_id"))
    votes = unique(package["votes"], ("session_id", "proposition_id", "ballot_id", "person_id"))
    natural_keys = set()
    for row in props.values():
        dated(row, "date", cutoff)
        for k in ("type", "number", "year", "summary"):
            required(row, k)
        if row["year"] not in {"2025", "2026", "2027", "2028"}:
            raise ValueError("ano da proposição fora do escopo")
        natural = (row["type"].strip().casefold(), row["number"].strip(), row["year"].strip())
        if natural in natural_keys:
            raise ValueError("matéria repetida sob identificadores diferentes")
        natural_keys.add(natural)
        authors = row.get("author_ids")
        if not isinstance(authors, list) or any(not isinstance(a, str) or a not in known_people for a in authors):
            raise ValueError("autoria parlamentar não conciliada")
        if len(set(authors)) != len(authors):
            raise ValueError("autoria duplicada")
        if not authors:
            required(row, "author_description")  # e.g. Executivo, if explicitly documented
    for row in sessions.values():
        dated(row, "date", cutoff)
        required(row, "type")
    for row in attend.values():
        if (row["session_id"],) not in sessions or row["person_id"] not in known_people:
            raise ValueError("presença sem sessão ou pessoa conciliada")
        if row.get("status") not in {"presente", "ausente", "ausencia_justificada"}:
            raise ValueError("frequência não explicitada")
    for row in votes.values():
        if ((row["session_id"],) not in sessions or (row["proposition_id"],) not in props
                or row["person_id"] not in known_people):
            raise ValueError("voto sem sessão, matéria ou pessoa conciliada")
        if row.get("vote") not in {"sim", "nao", "abstencao", "outro"}:
            raise ValueError("voto nominal não explicitado")
        if row["vote"] == "outro":
            required(row, "original_vote")
        if row.get("nominal") is not True:
            raise ValueError("placar coletivo não é voto individual")
        if dated(sessions[(row["session_id"],)], "date", cutoff) < dated(props[(row["proposition_id"],)], "date", cutoff):
            raise ValueError("votação anterior à apresentação")
    return {"state": "quarantine_structurally_valid", "publish": False,
            "coverage": "unknown", "counts_of_received_rows": {
                "propositions": len(props), "sessions": len(sessions),
                "attendance": len(attend), "votes": len(votes), "sources": len(sources)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("evidence_dir", type=Path)
    parser.add_argument("people", type=Path, help="JSON array of reviewed canonical person IDs")
    parser.add_argument("--cutoff", type=date.fromisoformat, required=True)
    args = parser.parse_args()
    package = json.loads(args.package.read_text(encoding="utf-8"))
    people = json.loads(args.people.read_text(encoding="utf-8"))
    if not isinstance(people, list) or not all(isinstance(p, str) and p for p in people):
        raise ValueError("lista de identificadores inválida")
    print(json.dumps(validate(package, set(people), args.evidence_dir, args.cutoff), ensure_ascii=False))


if __name__ == "__main__":
    main()
