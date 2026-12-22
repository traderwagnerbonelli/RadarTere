"""Monitor candidates in official institutional news, not an individual vote extractor."""
import argparse
import hashlib
import json
import re
import time
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]
        self.hidden=0
    def handle_starttag(self, tag, attrs):
        if tag in ("style","script"): self.hidden+=1
    def handle_endtag(self, tag):
        if tag in ("style","script"): self.hidden=max(0,self.hidden-1)
    def handle_data(self, data):
        if not self.hidden: self.parts.append(data)

def normalize(html):
    parser=VisibleText()
    parser.feed(html)
    value=" ".join(parser.parts)
    value="".join(c for c in unicodedata.normalize("NFD",value.lower()) if not unicodedata.combining(c))
    return " ".join(value.split())

PATTERNS={
    "voto_contrario":r"\bvot(?:o|os|ou|aram) (?:contrari[oa]s?|contra|nao)\b",
    "voto_favoravel":r"\bvot(?:o|os|ou|aram) (?:favorave(?:l|is)|a favor|sim)\b",
    "abstencao":r"\babstenc(?:ao|oes)\b",
    "votacao_nominal":r"\bvotac(?:ao|oes) nomina(?:l|is)\b",
    "ata_sessao":r"\batas? (?:da|das|de) sess(?:ao|oes)\b",
}

def scan(html):
    value=normalize(html)
    return sorted(k for k,p in PATTERNS.items() if re.search(p,value))

def source_ok(url):
    u=urlsplit(url)
    return u.scheme=="https" and u.hostname=="camarateresopolis.com.br" and not u.username and not u.password and u.port in (443,None)

def monitor():
    from wp_collect import collect
    from wp_probe import get
    from wp_proposition_monitor import build_report, reviewed_pairs
    index=collect()
    posts=[]
    rows=[]
    evidence=[]
    reviewed_source="https://camarateresopolis.com.br/camara-de-teresopolis-vota-projetos-e-reconhece-calamidade-financeira/"
    reviewed={"located":False,"phrase_confirmed":False}
    for offset in range(0,len(index["records"]),10):
        known={r["id"]:r for r in index["records"][offset:offset+10]}
        batch=get("posts",{"include":",".join(map(str,known)),"per_page":10,"_fields":"id,modified,link,content"})
        seen=set()
        for raw in batch["records"]:
            i=raw["id"]
            if i not in known or i in seen or raw["link"]!=known[i]["source"] or raw["modified"]!=known[i]["modified"] or not source_ok(raw["link"]):
                raise ValueError("Publicação alterada, duplicada ou origem não permitida")
            seen.add(i)
            html=raw["content"]["rendered"]
            posts.append({"post_id":i,"published":known[i]["published"],"modified":raw["modified"],"source":raw["link"],"html":html,"content_sha256":hashlib.sha256(html.encode("utf-8")).hexdigest(),"response_sha256":batch["sha256"]})
            terms=scan(html)
            if terms:
                rows.append({"post_id":i,"published":known[i]["published"],"modified":raw["modified"],"source":raw["link"],"signals":terms,
                             "content_sha256":hashlib.sha256(html.encode("utf-8")).hexdigest(),"response_sha256":batch["sha256"]})
            if raw["link"]==reviewed_source:
                value=normalize(html)
                reviewed={"located":True,"phrase_confirmed":bool(re.search(r"\b(?:um|1) voto contrario,? registrado pelo vereador marcos rangel\b",value)),
                          "source":reviewed_source,"response_sha256":batch["sha256"]}
        if seen!=set(known): raise ValueError("Publicação ausente")
        evidence.append({"url":batch["url"],"sha256":batch["sha256"]})
        time.sleep(3)
    print(f"API institucional: {index['total']} publicações; {len(rows)} candidatas a revisão; voto revisado: {reviewed}",flush=True)
    proposals=build_report(posts,reviewed_pairs())
    print(f"Proposições: {proposals['unique_candidate_ids']} IDs candidatos, {proposals['unique_reference_pairs']} pares ID/fonte, {proposals['unreviewed_pairs']} pares pendentes; IDs candidatos novos: {proposals['unreviewed_ids']}",flush=True)
    for pair in proposals['new_reference_pairs']:
        print(f"Candidato: {pair['candidate_id']} · {pair['status']} · {pair['source']}",flush=True)
    return {"proposition_triage":proposals,"checked_at":datetime.now(timezone.utc).isoformat(),"scope":"Sinais textuais apenas. Não representam votos, sessões ou cobertura nominal. Não libera publicação.",
            "posts_scanned":index["total"],"candidates":rows,"reviewed_source_check":reviewed,"index_evidence":index["evidence"],"content_evidence":evidence}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    result=monitor()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    from wp_proposition_monitor import save_csv
    save_csv(result["proposition_triage"],args.output.with_name("wp-proposition-candidates.csv"))
