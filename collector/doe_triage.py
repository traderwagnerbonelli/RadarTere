"""Triagem de páginas de PDFs oficiais: pistas para revisão, não fatos parlamentares."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import time
import unicodedata
from datetime import date
from urllib.error import HTTPError
from collections import Counter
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
    "retorno_mandato": r"\b(?:retorno|reassuncao|reassumir|reassume)\s+(?:ao|do|de|da|a)\s+(?:exercicio\s+do\s+)?mandato\b",
    "revogacao_licenca": r"\b(?:revoga|revogacao|cessacao|termino|encerramento)\b.{0,120}\blicenca\b",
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

def select(inventory, start=None, end=None):
    # Janelas de piloto próximas a posse de suplente e sessões noticiadas.
    ranges = [("2025-08-08", "2025-08-15"), ("2026-03-04", "2026-03-12")]
    if bool(start) != bool(end):
        raise ValueError("Informe ambas as datas")
    if start:
        a, b = date.fromisoformat(start), date.fromisoformat(end)
        if not date(2025, 1, 1) <= a <= b <= date(2028, 12, 31):
            raise ValueError("Intervalo fora da legislatura")
        ranges = [(a.isoformat(), b.isoformat())]
    records = [x for i in inventory["indexes"] for x in i["entries"]
               if any(a <= x["date"] <= b for a, b in ranges)]
    if not records or len(records) > (200 if start else 16):
        raise ValueError("Amostra vazia ou acima do limite de PDFs")
    return sorted(records, key=lambda x: (x["date"], x.get("edition",0), x.get("kind","")))

def inspect(item):
    raw, final, mime = fetch(item["url"], 30_000_000)
    if not raw.startswith(b"%PDF-"):
        raise ValueError("Resposta não é PDF")
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "document.pdf"
        pdf.write_bytes(raw)
        proc = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, check=True, timeout=30)
        pages = proc.stdout.decode("utf-8", errors="replace").split("\f")
        if pages and pages[-1] == "":
            pages.pop()
        return dict(item, final_url=final, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), **candidates(pages))

def scan(items, delay=3):
    """Coleta sequencial; interrupções preservadas, sem repetir bloqueios."""
    results, failures = [], []
    consecutive = 0
    for item in items:
        time.sleep(delay)
        try:
            result = inspect(item)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            status = exc.code if isinstance(exc, HTTPError) else None
            failure = dict(item, error=type(exc).__name__, http_status=status)
            failures.append(failure)
            consecutive += 1
            print(f"{item['date']} edição {item['edition']}: falha {failure['error']} {status or ''}", flush=True)
            if status in (401, 403, 429, 503) or consecutive >= 3:
                break
            continue
        consecutive = 0
        results.append(result)
        for page in result["candidate_pages"]:
            print(f"CANDIDATA {item['url']}#page={page['page']} {' / '.join(page['tags'])}", flush=True)
        print(f"{item['date']} edição {item['edition']}: {result['pages']} páginas, "
              f"{len(result['candidate_pages'])} candidatas, {len(result['blank_text_pages'])} sem texto", flush=True)
    return results, failures

def summarize(items, results, failures):
    tags = Counter(tag for r in results for p in r["candidate_pages"] for tag in p["tags"])
    attempted = len(results) + len(failures)
    return {"selected": len(items), "read": len(results), "failed": len(failures),
            "not_attempted": len(items)-attempted,
            "pages": sum(r["pages"] for r in results),
            "blank_text_pages": sum(len(r["blank_text_pages"]) for r in results),
            "candidate_pages": sum(len(r["candidate_pages"]) for r in results),
            "tags": dict(sorted(tags.items())),
            "complete": len(items)==len(results)}

def run(index, output, start=None, end=None):
    data = json.loads(index.read_text(encoding="utf-8"))
    items = select(data,start,end)
    results, failures = scan(items)
    summary = summarize(items, results, failures)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"scope": "pistas textuais, não comprovação de ato ou ausência; sem texto integral, OCR ou nomes",
                                 "index_retrieved_at": data["retrieved_at"], "start": start, "end": end,
                                 "indexes": [{"year": i["year"], "url": i["url"], "sha256": i["sha256"]} for i in data["indexes"]],
                                 "summary": summary, "results": results, "failures": failures}
                                 , ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print("RESUMO " + json.dumps(summary, ensure_ascii=False), flush=True)
    return summary["complete"]

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--index", type=Path, default=Path("audit/doe-index.json"))
    p.add_argument("--output", type=Path, default=Path("audit/doe-triage.json"))
    p.add_argument("--start")
    p.add_argument("--end")
    a = p.parse_args()
    if not run(a.index, a.output, a.start, a.end):
        raise SystemExit("Triagem incompleta: consulte artefato de auditoria")
