"""Triagem de páginas de PDFs oficiais: pistas para revisão, não fatos parlamentares."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import time
import unicodedata
from pathlib import Path
from doe_index import fetch

PATTERNS = {
    "projeto_de_lei": r"\bprojetos?\s+de\s+lei\b",
    "indicacao_numerada": r"\bindicac(?:ao|oes)\s+n[.º°o]*\s*\d+",
    "requerimento_numerado": r"\brequerimentos?\s+n[.º°o]*\s*\d+",
    "ata_de_sessao": r"\bata\s+(?:da|de)\s+sessao\b",
    "votacao_nominal": r"\bvotacao\s+nominal\b",
    "mandato_suplente": r"\b(?:posse|convocacao)\s+(?:do|de|da)\s+suplente\b",
    "licenca_vereador": r"\blicenca\s+(?:(?:do|de|da|ao|a)\s+)(?:excelentissim[oa]\s+)?(?:sr[.ªa]*\s+)?vereador[a]?\b",
    "edital_de_convocacao": r"\bedital\s+de\s+convocacao\b",
}

def normalize(s):
    return " ".join("".join(c for c in unicodedata.normalize("NFKD",s.lower()) if not unicodedata.combining(c)).split())

def candidates(pages):
    matches = []
    blank = []
    for n, p in enumerate(pages, 1):
        norm = normalize(p)
        if not norm:
            blank.append(n)
        else:
            tags = sorted(k for k, pattern in PATTERNS.items() if re.search(pattern, norm))
            if tags:
                matches.append({"page": n, "tags": tags})
    return {"pages": len(pages), "blank_text_pages": blank, "candidate_pages": matches}

def select(inventory):
    # Janelas de piloto próximas a posse de suplente e sessões noticiadas.
    ranges = [("2025-08-08", "2025-08-15"), ("2026-03-04", "2026-03-12")]
    records = [x for i in inventory["indexes"] for x in i["entries"]
               if any(a <= x["date"] <= b for a, b in ranges)]
    if not records or len(records) > 16:
        raise ValueError("Amostra vazia ou acima do limite de 16 PDFs")
    return records

def inspect(item):
    raw, final, mime = fetch(item["url"], 30_000_000)
    if not raw.startswith(b"%PDF-"):
        raise ValueError("Resposta não é PDF")
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "document.pdf"
        pdf.write_bytes(raw)
        proc = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, check=True, timeout=30)
        pages = proc.stdout.decode("utf-8", errors="replace").split("\f")
        if pages and not pages[-1].strip():
            pages.pop()
        return dict(item, final_url=final, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), **candidates(pages))

def run(index, output):
    data = json.loads(index.read_text(encoding="utf-8"))
    results = []
    for item in select(data):
        time.sleep(2)
        result = inspect(item)
        results.append(result)
        print(f"{item['date']} edição {item['edition']}: {result['pages']} páginas, "
              f"{len(result['candidate_pages'])} páginas candidatas, {len(result['blank_text_pages'])} sem texto", flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"scope": "pistas textuais, não comprovação de ato ou ausência; sem texto integral, OCR ou nomes",
                                 "index_retrieved_at": data["retrieved_at"], "results": results}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--index", type=Path, default=Path("audit/doe-index.json"))
    p.add_argument("--output", type=Path, default=Path("audit/doe-triage.json"))
    a = p.parse_args()
    run(a.index, a.output)
