"""Inspect local official documentation and visible form choices, not payroll rows."""
import json
import re
import time
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from finance_api_probe import BASE, HOST, SameHost

class PublicDoc(HTMLParser):
    def __init__(self):
        super().__init__()
        self.select=None
        self.option=None
        self.options=[]
        self.links=[]
        self.parts=[]
        self.skip=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ("script","style"): self.skip+=1
        if tag=="select": self.select=a.get("name") or a.get("id") or ""
        if tag=="option" and self.select is not None: self.option=[a.get("value",""),""]
        if tag=="a" and a.get("href"):
            u=urljoin(BASE,a["href"])
            if urlsplit(u).hostname==HOST and any(k in u.lower() for k in ("versaojson","dadosabertos","pessoal")):
                self.links.append(u)
    def handle_data(self,data):
        if self.option is not None: self.option[1]+=data
        if not self.skip and data.strip(): self.parts.append(data.strip())
    def handle_endtag(self,tag):
        if tag in ("script","style"): self.skip=max(0,self.skip-1)
        if tag=="option" and self.option is not None:
            if any(k in (self.select or "").lower() for k in ("empresa","entidade","exercicio","mes","ano","situacao","listagem","folha")):
                self.options.append({"selector":self.select,"value":self.option[0],"label":self.option[1].strip()})
            self.option=None
        if tag=="select": self.select=None

def inspect(path):
    req=urllib.request.Request(BASE+path,headers={"User-Agent":"RadarTere/0.1 civic data research"})
    with urllib.request.build_opener(SameHost()).open(req,timeout=30) as response:
        raw=response.read(2_000_001)
        if len(raw)>2_000_000: raise ValueError("Response too large")
        parser=PublicDoc()
        parser.feed(raw.decode(response.headers.get_content_charset() or "utf-8",errors="replace"))
        # Report only documentation fragments and public entity/period selectors.
        relevant=[x[:1000] for x in parser.parts if re.search(r"/VersaoJson/Pessoal|Listagem=Servidores|servidores ativos|folha de pagamento|SIP|entidade",x,re.I)]
        return {"source":response.geturl(),"status":response.status,"selectors":parser.options,"documentation_links":list(dict.fromkeys(parser.links))[:40],"parameter_fragments":relevant[:100] if "DadosAbertos" in path else []}

if __name__=="__main__":
    results=[]
    for path in ("versaoJson/DadosAbertos/","?AcessoIndividual=LnkServidores"):
        try: results.append(inspect(path))
        except (OSError,ValueError) as e: results.append({"path":path,"error":type(e).__name__})
        time.sleep(4)
    print(json.dumps(results,ensure_ascii=False,indent=2))
