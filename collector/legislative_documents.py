"""Coleta de links candidatos de PDFs e verificação do dossiê de PL. Sem publicação."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from doe_index import allowed, fetch
from doe_triage import normalize
from wp_collect import collect
from wp_probe import get

ROOT = Path(__file__).resolve().parents[1]

def pdf_url(source, href):
    if not href:
        return None
    target = urljoin(source, href)
    u = urlsplit(target)
    if not allowed(target) or not u.path.startswith("/wp-content/uploads/") or not u.path.lower().endswith(".pdf"):
        return None
    return urlunsplit((u.scheme, u.netloc, u.path, u.query, ""))

class PDFLinks(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.results = {}
        self.current = None
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current = pdf_url(self.source, dict(attrs).get("href"))
            self.parts = []
    def handle_data(self, value):
        if self.current:
            self.parts.append(value)
    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            label = " ".join("".join(self.parts).split())
            self.results.setdefault(self.current, set()).add(label)
            self.current = None
    def links(self):
        return [{"url": url,"labels": sorted(labels)} for url,labels in sorted(self.results.items())]

def parse_links(html, source):
    parser = PDFLinks(source)
    parser.feed(html)
    return parser.links()

def pdf_pages(raw):
    if not raw.startswith(b"%PDF-"):
        raise ValueError("Resposta não é PDF")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "document.pdf"
        path.write_bytes(raw)
        p = subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True, capture_output=True, timeout=30)
        pages = p.stdout.decode("utf-8", errors="strict").split("\f")
        if pages and not pages[-1].strip():
            pages.pop()
        if not pages:
            raise ValueError("Sem páginas extraídas")
        return pages

def check_draft(record, pages):
    d = record["document"]
    page1 = normalize(pages[d["title_page"]-1])
    authors_text = normalize(pages[d["authors_page"]-1])
    local_text = normalize(pages[d["localities_page"]-1])
    if not re.search(r"projeto\s+de\s+lei\s+n[o.°º]*\s*_+\s*/\s*2025",page1):
        raise ValueError("Cabeçalho de minuta não confirmado")
    if "polos gastronomicos" not in page1:
        raise ValueError("Ementa não confirmada")
    for author in record["authors"]:
        if normalize(author["legal_name"]) not in authors_text:
            raise ValueError("Nome de autoria não localizado na página indicada")
    for loc in record["localities"]:
        if normalize(loc["group"]) not in local_text:
            raise ValueError("Localidade não localizada na página indicada")
    return {"draft_header_confirmed":True,"names_on_page":len(record["authors"]),"locality_groups_on_page":len(record["localities"])}

def dossier():
    records = json.loads((ROOT/"data/legislative-evidence.json").read_text(encoding="utf-8"))["records"]
    identity = json.loads((ROOT/"data/tse-identity-2024.json").read_text(encoding="utf-8"))
    names = {r["profile_url"]:r["legal_name"] for r in identity["records"]}
    result = []
    for record in records:
        for a in record["authors"]:
            if names.get(a["profile"]) != a["legal_name"]:
                raise ValueError("Identidade divergente da base pública do TSE")
        source = record["reference_source"]
        html, final, mime = fetch(source, 8_000_000)
        if mime != "text/html":
            raise ValueError("Notícia não retornou HTML")
        pdf = record["document"]["url"]
        links = parse_links(html.decode("utf-8-sig"), final)
        matches = [r for r in links if r["url"] == pdf]
        if len(matches) != 1 or not any("197/25" in s for s in matches[0]["labels"]):
            raise ValueError("Vínculo entre notícia e minuta não encontrado")
        time.sleep(2)
        raw, pdf_final, _ = fetch(pdf,30_000_000)
        pages = pdf_pages(raw)
        checked = check_draft(record,pages)
        result.append({"proposal_id":record["proposal_id"],"source":final,"source_sha256":hashlib.sha256(html).hexdigest(),
                       "pdf_url":pdf_final,"pdf_sha256":hashlib.sha256(raw).hexdigest(),"pdf_bytes":len(raw),
                       "pages":len(pages),"linked_from_article":True,**checked})
        print(f"{record['proposal_id']}: {len(pages)} páginas; {checked['names_on_page']} nomes; "
              f"{checked['locality_groups_on_page']} grupos; SHA256 {result[-1]['pdf_sha256']}",flush=True)
    return {"scope":"Confirma conteúdo e vínculo documental, não autenticidade de assinatura, vigência ou completude.",
            "checked_at":datetime.now(timezone.utc).isoformat(),"records":result}

def inventory():
    index = collect()
    rows = []
    evidence = []
    for offset in range(0,len(index["records"]),10):
        group = index["records"][offset:offset+10]
        known = {r["id"]:r for r in group}
        response = get("posts",{"include":",".join(map(str,known)),"per_page":10,"_fields":"id,modified,link,content"})
        found = set()
        for raw in response["records"]:
            i = raw["id"]
            if i not in known or i in found or raw["link"] != known[i]["source"] or raw["modified"] != known[i]["modified"]:
                raise ValueError("Publicação alterada ou duplicada durante a coleta")
            found.add(i)
            html = raw["content"]["rendered"]
            rows.append({"post_id":i,"source":raw["link"],"rendered_nonempty":bool(html.strip()),
                         "pdf_links":parse_links(html,raw["link"]),"response_sha256":response["sha256"]})
        if found != set(known):
            raise ValueError("Publicação ausente")
        evidence.append({"url":response["url"],"sha256":response["sha256"]})
        time.sleep(3)
    # Links são apenas candidatos; o conteúdo renderizado pode omitir anexos de Elementor.
    count = sum(len(r["pdf_links"]) for r in rows)
    unique = len({p["url"] for r in rows for p in r["pdf_links"]})
    print(f"API WordPress: {len(rows)} publicações; {count} vínculos PDF; {unique} URLs únicas",flush=True)
    return {"scope":"Links candidatos no conteúdo renderizado da API WordPress, não prova de acervo completo ou proposição.",
            "checked_at":datetime.now(timezone.utc).isoformat(),"records":rows,"evidence":evidence,
            "index_evidence":index["evidence"],"link_count":count,"unique_pdf_urls":unique}

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["dossier","inventory"])
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=dossier() if a.mode=="dossier" else inventory()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
