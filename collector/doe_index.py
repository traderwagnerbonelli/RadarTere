"""Inventário de edições do DOE; não é base de proposições nem de presença."""
import argparse
import hashlib
import json
import re
import time
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler

HOSTS = {"camarateresopolis.com.br", "www.camarateresopolis.com.br"}
MONTHS = dict(zip("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split(), range(1, 13)))
TITLE = re.compile(r"^DOE\s*[-–]\s*Edição\s+(\d+)\s+Ano\s+(\d+)\s*[-–]\s*(Regular|Extraordinário)\s*\|\s*(\d{1,2})\s+DE\s+(\w+)\s+DE\s+(\d{4})$", re.I)

def allowed(url):
    u = urlsplit(url)
    return u.scheme == "https" and u.hostname in HOSTS and not u.username and not u.password and u.port in (None, 443)

class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError("Redirecionamento fora do domínio oficial")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def fetch(url, limit):
    if not allowed(url):
        raise ValueError("URL fora do domínio oficial")
    opener = build_opener(SafeRedirect())
    req = Request(url, headers={"User-Agent": "RadarTere/0.1 (inventario publico DOE)"})
    with opener.open(req, timeout=45) as resp:
        if not allowed(resp.geturl()):
            raise ValueError("Origem final não oficial")
        raw = resp.read(limit + 1)
        if len(raw) > limit:
            raise ValueError("Limite de tamanho excedido")
        return raw, resp.geturl(), resp.headers.get_content_type()

class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.href = None
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.parts = []
    def handle_data(self, data):
        if self.href is not None:
            self.parts.append(data)
    def handle_endtag(self, tag):
        if tag == "a" and self.href is not None:
            self.links.append((self.href, " ".join("".join(self.parts).split())))
            self.href = None

def parse_index(html, source, year):
    parser = Links()
    parser.feed(html)
    entries = {}
    unrecognized = []
    for href, label in parser.links:
        if not label.lower().startswith("doe - edição"):
            continue
        m = TITLE.fullmatch(label)
        if not m:
            unrecognized.append(label)
            continue
        edition, volume, kind, day, month, y = m.groups()
        if int(y) != year or month.lower() not in MONTHS:
            raise ValueError("Ano ou mês de edição inesperado")
        published = date(year, MONTHS[month.lower()], int(day)).isoformat()
        url = urljoin(source, href)
        if not allowed(url) or not urlsplit(url).path.lower().endswith(".pdf"):
            raise ValueError("Link de edição sem PDF oficial direto")
        key = (int(edition), kind.lower(), published)
        item = {"edition": int(edition), "volume": int(volume), "kind": kind.lower(),
                "date": published, "url": url, "index_url": source}
        if key in entries and entries[key] != item:
            raise ValueError("Edição ambígua")
        entries[key] = item
    if not entries or unrecognized:
        raise ValueError(f"Índice não reconhecido integralmente: {len(entries)} edições, {len(unrecognized)} títulos inesperados")
    return sorted(entries.values(), key=lambda x: (x["date"], x["edition"], x["kind"]), reverse=True)

def audit_pdf(item):
    raw, final, mime = fetch(item["url"], 30_000_000)
    if not raw.startswith(b"%PDF-"):
        raise ValueError("Resposta não é PDF")
    return {"url": item["url"], "final_url": final, "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(), "mime": mime}

def run(years, sample, output):
    inventory = {"retrieved_at": datetime.now(timezone.utc).isoformat(),
                 "scope": "links listados nas páginas anuais; não prova completude ou atividade parlamentar",
                 "indexes": [], "pdf_checks": []}
    for year in years:
        source = f"https://camarateresopolis.com.br/diario-oficial-{year}/"
        raw, final, mime = fetch(source, 8_000_000)
        if mime != "text/html":
            raise ValueError("Índice não retornou HTML")
        entries = parse_index(raw.decode("utf-8-sig"), final, year)
        inventory["indexes"].append({"year": year, "url": final, "sha256": hashlib.sha256(raw).hexdigest(),
                                     "count": len(entries), "entries": entries})
        print(f"{year}: {len(entries)} edições listadas no índice", flush=True)
        for item in entries[:sample]:
            time.sleep(2)
            result = audit_pdf(item)
            inventory["pdf_checks"].append(result)
            print(f"PDF edição {item['edition']}/{year}: {result['bytes']} bytes; SHA256 {result['sha256']}", flush=True)
        time.sleep(2)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--years", nargs="+", type=int, default=[2025, 2026])
    p.add_argument("--sample", type=int, choices=range(0, 6), default=2)
    p.add_argument("--output", type=Path, default=Path("audit/doe-index.json"))
    a = p.parse_args()
    run(a.years, a.sample, a.output)
