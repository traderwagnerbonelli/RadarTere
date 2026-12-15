"""Browser diagnostic for the public payroll interface. No submissions or personal rows."""
import json
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

URL="https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/?AcessoIndividual=LnkServidores"
HOST=urlsplit(URL).hostname

def main():
    requests=set()
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page()
        def record(req):
            u=urlsplit(req.url)
            if u.hostname==HOST and req.resource_type in ("document","xhr","fetch"):
                requests.add((req.method,u.path))
        page.on("request",record)
        page.goto(URL,wait_until="domcontentloaded",timeout=60000)
        page.wait_for_timeout(8000)
        frames=[]
        for frame in page.frames:
            if urlsplit(frame.url).hostname!=HOST: continue
            controls=frame.locator("select, button, input[type=button], input[type=submit], [role=combobox]").evaluate_all("""els => els.map(e=>({tag:e.tagName,id:e.id||null,name:e.name||null,type:e.type||null, options:e.tagName==='SELECT' && /empresa|entidade|exercicio|ano|mes|situacao|folha/i.test(e.name+' '+e.id) ? Array.from(e.options).map(o=>({value:o.value,label:o.textContent.trim()})).slice(0,40):undefined})).slice(0,100)""")
            frames.append({"path":urlsplit(frame.url).path,"controls":controls})
        print(json.dumps({"frames":frames,"public_request_paths":[{"method":m,"path":v} for m,v in sorted(requests)]},ensure_ascii=False,indent=2))
        browser.close()

if __name__=="__main__":
    main()
