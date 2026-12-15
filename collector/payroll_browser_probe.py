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
        # Use the visible accounting selector; do not assume the portal hostname identifies the entity.
        entity=page.locator("#cmbEntidadeContabil_I")
        year=page.locator("#cmbExercicio_I")
        print(json.dumps({"initial_entity":entity.input_value(),"initial_year":year.input_value()},ensure_ascii=False))
        # Read options from the public DevExpress combo dropdown through normal UI.
        dropdown=page.locator("#cmbEntidadeContabil_B-1")
        if dropdown.count()==1 and dropdown.is_visible():
            dropdown.click()
            page.wait_for_timeout(1500)
            opts=page.locator("[id^='cmbEntidadeContabil_DDD_L_LBI']").all_text_contents()
            print(json.dumps({"entity_options":opts},ensure_ascii=False))
            page.keyboard.press("Escape")
        frames=[]
        for frame in page.frames:
            if urlsplit(frame.url).hostname!=HOST: continue
            controls=frame.locator("select, button, input[type=button], input[type=submit], [role=combobox]").evaluate_all("""els => els.map(e=>({tag:e.tagName,id:e.id||null,name:e.name||null,type:e.type||null, options:e.tagName==='SELECT' && /empresa|entidade|exercicio|ano|mes|situacao|folha/i.test(e.name+' '+e.id) ? Array.from(e.options).map(o=>({value:o.value,label:o.textContent.trim()})).slice(0,40):undefined})).slice(0,100)""")
            # Inspect only visible filter labels, never table rows or hidden form state.
            filters=frame.locator("input:not([type=hidden]), select, [role=combobox], [role=radio], label, a[id]").evaluate_all("""els => els.filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,id:e.id||null,name:e.name||null,type:e.type||null,label:e.tagName==='LABEL'?e.textContent.trim().slice(0,140):null,caption:['button','submit','radio'].includes(e.type)?e.value.slice(0,140):null,title:e.title||null})).filter(e=>e.id||e.name||e.label).slice(0,120)""")
            if urlsplit(frame.url).path.endswith("/Servidores.aspx"):
                month=frame.locator("#cmbMes_I")
                print(json.dumps({"initial_month":month.input_value(),"active":frame.locator("#rbListagemServidoresAtivos").is_checked(),"monthly":frame.locator("#rbTipoRefMensal").is_checked()},ensure_ascii=False))
                button=frame.locator("#cmbMes_B-1")
                if button.count()==1 and button.is_visible():
                    button.click()
                    page.wait_for_timeout(1000)
                    opts=frame.locator("[id^='cmbMes_DDD_L_LBI']").all_text_contents()
                    print(json.dumps({"month_options":opts},ensure_ascii=False))
                    frame.locator("#cmbMes_I").press("Escape")
            frames.append({"path":urlsplit(frame.url).path,"controls":controls,"visible_filters":filters})
        print(json.dumps({"frames":frames,"public_request_paths":[{"method":m,"path":v} for m,v in sorted(requests)]},ensure_ascii=False,indent=2))
        browser.close()

if __name__=="__main__":
    main()
