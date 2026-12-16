"""Import a reviewed monthly official CSV export. No network or automatic publication."""
import csv
import hashlib
import io
import json
import re
import unicodedata
from decimal import Decimal
from pathlib import Path

SOURCE = "https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/?AcessoIndividual=LnkServidores"
MONTHS = ("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro").split()

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.strip().lower()) if not unicodedata.combining(c))

def parse_amount(s):
    s = s.strip().replace("R$", "").strip()
    if not re.fullmatch(r"(?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}", s):
        raise ValueError("Formato monetário não reconhecido")
    return int(Decimal(s.replace(".", "").replace(",", ".")) * 100)

def ingest(raw, competence, expected_count, expected_total_cents):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", competence) or competence < "2025-01":
        raise ValueError("Competência inválida")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    reader = csv.DictReader(io.StringIO(text), delimiter=";")
    required = {"referencia", "nome", "cargo", "divisao", "salario base", "matricula"}
    if not required.issubset({norm(k) for k in reader.fieldnames or []}):
        raise ValueError("Layout CSV não reconhecido; conferir exportação")
    month = norm(MONTHS[int(competence[-2:])-1])
    rows = []
    seen = set()
    excluded = {"other_cargo":0,"other_reference":0}
    for rawrow in reader:
        row = {norm(k): (v or "").strip() for k,v in rawrow.items() if k is not None}
        if norm(row["cargo"]) != "vereador":
            excluded["other_cargo"] += 1
            continue
        if norm(row["referencia"]) != "folha mensal - " + month:
            excluded["other_reference"] += 1
            continue
        if norm(row["divisao"]) != "camara municipal de teresopolis":
            raise ValueError("Entidade divergente")
        key = row["matricula"]
        if not key or not row["nome"] or key in seen:
            raise ValueError("Identidade ausente ou duplicada")
        seen.add(key)
        rows.append({"employee_key":key,"name":row["nome"],"base_cents":parse_amount(row["salario base"])})
    if not rows or len(rows) != expected_count or sum(r["base_cents"] for r in rows) != expected_total_cents:
        raise ValueError("Exportação não reconciliada com total oficial")
    return {"competence":competence,"source":SOURCE,"sha256":hashlib.sha256(raw).hexdigest(),"kind":"salario_base_folha_mensal","records":rows,"total_cents":expected_total_cents,"excluded_rows":excluded}

def aggregate(snapshots):
    months = set()
    people = {}
    for s in snapshots:
        if s["competence"] in months:
            raise ValueError("Competência duplicada")
        months.add(s["competence"])
        for r in s["records"]:
            key = r["employee_key"]
            p = people.setdefault(key, {"name":r["name"],"base_cents":0,"months":[]})
            if norm(p["name"]) != norm(r["name"]):
                raise ValueError("Identidade divergente")
            p["base_cents"] += r["base_cents"]
            p["months"].append(s["competence"])
    return {"covered_months":sorted(months),"total_cents":sum(p["base_cents"] for p in people.values()),"people":list(people.values())}
