"""Fila de revisão de notícias institucionais; nunca gera fatos, autores ou votos."""
import argparse
import hashlib
import json
import re
import time
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, build_opener
try:
    from .doe_index import allowed, SafeRedirect
    from .wp_proposition_monitor import identifiers, reviewed_pairs
except ImportError:
    from doe_index import allowed, SafeRedirect
    from wp_proposition_monitor import identifiers, reviewed_pairs

ROOT=Path(__file__).resolve().parents[1]
BASE="https://camarateresopolis.com.br/wp-json/wp/v2/posts"
TOPICS={"proposicao":r"\bprojetos? de (?:lei|resolucao)\b","requerimento":r"\brequerimentos?\b","indicacao":r"\bindicac(?:ao|oes)\b","sessao":r"\bsess(?:ao|oes) (?:ordinaria|extraordinaria)\b","mandato":r"\b(?:posse|suplente|licenca de mandato)\b","votacao":r"\b(?:votacao|votos nominais)\b"}

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.parts=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style"):self.skip+=1
    def handle_endtag(self,tag):
        if tag in ("script","style") and self.skip:self.skip-=1
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)
def normalize(html):
    p=VisibleText();p.feed(html)
    return " ".join("".join(c for c in unicodedata.normalize("NFKD"," ".join(p.parts).lower()) if not unicodedata.combining(c)).split())
def signals(html):
    text=normalize(html)
    return identifiers(html),sorted(k for k,v in TOPICS.items() if re.search(v,text))

def fetch_page(page):
    params={"after":"2025-01-01T00:00:00","per_page":50,"orderby":"date","order":"asc","page":page,"_fields":"id,date,modified,link,title,content"}
    req=Request(BASE+"?"+urlencode(params),headers={"User-Agent":"RadarTere/0.11 (inventario publico institucional)"})
    with build_opener(SafeRedirect()).open(req,timeout=45) as resp:
        if not allowed(resp.geturl()) or resp.headers.get_content_type()!="application/json":
            raise ValueError("Resposta não reconhecida como API oficial")
        raw=resp.read(15_000_001)
        if len(raw)>15_000_000:raise ValueError("Página acima do limite")
        total=int(resp.headers["X-WP-Total"]);pages=int(resp.headers["X-WP-TotalPages"])
        return json.loads(raw),total,pages,hashlib.sha256(raw).hexdigest()

def inventory(root, fetch=fetch_page, delay=2):
    reviewed={}
    for name in ("legislative-news-evidence-2026.json","legislative-news-notes.json"):
        for r in json.loads((root/"data"/name).read_text(encoding="utf-8"))["records"]:
            reviewed.setdefault(r["source"],set()).add(r["id"])
            for event in r.get("followups",[]):
                reviewed.setdefault(event["source"],set()).add(r["id"])
    # All reviewed numbered links, including session and dossier; source-level evidence
    # is not proof that other assertions in the article were reviewed.
    for identifier,source in reviewed_pairs(root):
        reviewed.setdefault(source,set()).add(identifier)
    for event in json.loads((root/"data/mandate-evidence.json").read_text(encoding="utf-8"))["events"]:
        source=event["source"]
        if not allowed(source):raise ValueError("Fonte de mandato fora do domínio oficial")
        reviewed.setdefault(source,set())
    rows=[];seen=set();hashes=[]
    first,total,pages,sha=fetch(1)
    if type(total) is not int or type(pages) is not int or not 1<=pages<=4 or not 1<=total<=200 or pages!=(total+49)//50:
        raise ValueError("Paginação inesperada ou acima do limite")
    for page in range(1,pages+1):
        if page==1:b,t,p,h=first,total,pages,sha
        else:
            time.sleep(delay);b,t,p,h=fetch(page)
        if (t,p)!=(total,pages) or not isinstance(b,list) or len(b)!=min(50,total-(page-1)*50):
            raise ValueError("Paginação mudou durante a coleta")
        hashes.append({"page":page,"sha256":h})
        for post in b:
            if type(post["id"]) is not int or post["id"] in seen or not allowed(post["link"]):
                raise ValueError("Publicação duplicada ou fora da fonte oficial")
            seen.add(post["id"])
            day=datetime.fromisoformat(post["date"]).date()
            if not 2025<=day.year<=2028:raise ValueError("Data fora do período")
            datetime.fromisoformat(post["modified"])
            ids,tags=signals(post["title"]["rendered"]+" "+post["content"]["rendered"])
            if tags or ids:
                known=reviewed.get(post["link"],set())
                rows.append({"post_id":post["id"],"date":post["date"],"modified":post["modified"],"source":post["link"],
                             "candidate_ids":ids,"topic_signals":tags,
                             "reviewed_source":post["link"] in reviewed,
                             "reviewed_source_scope":"ao menos uma referência já revisada; não significa revisão integral" if post["link"] in reviewed else "sem referência conhecida",
                             "unreviewed_number_signals":[i for i in ids if i not in known]})
    if len(seen)!=total:raise ValueError("Inventário parcial")
    return {"scope":"Sinais textuais em notícias WordPress oficiais; não são proposições comprovadas, autorias, votos ou pedidos. Sem conteúdo integral ou estatísticas de produtividade.","checked":datetime.now(timezone.utc).isoformat(),"source":BASE,"posts":total,"pages":hashes,"candidate_posts":rows}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);a=p.parse_args()
    result=inventory(ROOT)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Notícias consultadas: {result['posts']}; com sinais: {len(result['candidate_posts'])}; fontes sem referência revisada nas coleções: {sum(not r['reviewed_source'] for r in result['candidate_posts'])}")
    for r in result["candidate_posts"]:
        if not r["reviewed_source"] or r["unreviewed_number_signals"]:
            print("REVISAR "+r["source"]+" "+", ".join(r["unreviewed_number_signals"]))
