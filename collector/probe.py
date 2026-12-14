"""Sondagem conservadora de fontes; não publica indicadores."""
import json
import time
import urllib.request
import urllib.error
from pathlib import Path

URLS = [
    "https://camarateresopolis.com.br/vereadores/",
    "https://camarateresopolis.com.br/biblioteca/index.html",
    "https://camarateresopolis.com.br/Categoria/sessoes/",
    "https://camarateresopolis.com.br/wp-json/wp/v2/posts?per_page=1",
    "https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/",
    "https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/?AcessoIndividual=LnkServidores",
]

def probe(url):
    req = urllib.request.Request(url, headers={"User-Agent":"RadarTere/0.1 (public civic data research)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            body = response.read(2_000_000)
            return {"url":url,"status":response.status,"content_type":response.headers.get("Content-Type"),"bytes":len(body)}
    except (OSError, ValueError) as exc:
        return {"url":url,"error":str(exc)}

if __name__ == "__main__":
    results = []
    for url in URLS:
        results.append(probe(url))
        time.sleep(3)
    print(json.dumps(results, ensure_ascii=False, indent=2))
