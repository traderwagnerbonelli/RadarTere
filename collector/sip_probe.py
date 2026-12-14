"""Discover visible API/export navigation hints without submitting forms."""
import json
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
BASE="https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/"
class Hints(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hints=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag not in ("a","button","input","script","form","img"):
            return
        chosen={k:v for k,v in a.items() if k in ("id","name","title","alt","href","src","action","onclick","value") and v}
        joined=" ".join(chosen.values()).lower()
        if any(s in joined for s in ("api","sip","export","json","csv","dadosabertos")):
            # Do not expose opaque form state or arbitrary input values.
            chosen.pop("value",None)
            self.hints.append({"tag":tag,"attributes":chosen})
def main():
    req=urllib.request.Request(BASE+"?AcessoIndividual=LnkServidores",headers={"User-Agent":"RadarTere/0.1 civic data research"})
    with urllib.request.urlopen(req,timeout=30) as response:
        raw=response.read(2_000_001)
        if len(raw)>2_000_000 or urlsplit(response.geturl()).hostname!=urlsplit(BASE).hostname:
            raise ValueError("Unexpected response")
        p=Hints()
        p.feed(raw.decode(response.headers.get_content_charset() or "utf-8",errors="replace"))
        print(json.dumps({"source":response.geturl(),"hints":p.hints},ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
