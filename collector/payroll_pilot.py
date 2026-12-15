"""Pilot: query public monthly payroll in the official UI, inspect headers and export metadata only."""
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

URL="https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/?AcessoIndividual=LnkServidores"
HOST=urlsplit(URL).hostname
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.strip().lower()) if not unicodedata.combining(c))

def main():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page(accept_downloads=True)
        page.goto(URL,wait_until="domcontentloaded",timeout=60000)
        page.wait_for_timeout(8000)
        entity=page.locator("#cmbEntidadeContabil_I").input_value()
        year=page.locator("#cmbExercicio_I").input_value()
        if norm(entity)!="camara municipal de teresopolis" or year!="2026":
            raise ValueError("Unexpected entity or exercise; no query")
        frame=next(f for f in page.frames if urlsplit(f.url).hostname==HOST and urlsplit(f.url).path.endswith("/Servidores.aspx"))
        if norm(frame.locator("#cmbMes_I").input_value())!="novembro":
            raise ValueError("Unexpected month; no query")
        frame.locator("#rbListagemServidoresAtivos").check()
        frame.locator("#rbTipoRefMensal").check()
        if not frame.locator("#rbTipoRefMensal").is_checked():
            raise ValueError("Monthly selection failed")
        frame.locator("#btnPesquisar").click(timeout=20000)
        page.wait_for_timeout(12000)
        # Verify query context again, then inspect only known grid header elements.
        if norm(page.locator("#cmbEntidadeContabil_I").input_value())!="camara municipal de teresopolis" or page.locator("#cmbExercicio_I").input_value()!="2026":
            raise ValueError("Entity or year changed")
        if norm(frame.locator("#cmbMes_I").input_value())!="novembro" or not frame.locator("#rbTipoRefMensal").is_checked() or not frame.locator("#rbListagemServidoresAtivos").is_checked():
            raise ValueError("Query filters changed")
        headers=frame.locator("[id^='gridPessoal_DX-GST-col']").evaluate_all("""els=>els.map(e=>({id:e.id,label:e.innerText.trim().slice(0,100)})).slice(0,40)""")
        print(json.dumps({"entity":entity,"year":year,"month":"Novembro","monthly":True,"headers":headers,"validated":False},ensure_ascii=False))
        # Discover actual DevExpress header/filter associations without reading body rows.
        diagnostic=frame.locator("input[id*=DXFREditor], th, td[class*=dxgvHeader]").evaluate_all("""els=>els.map(e=>({id:e.id,tag:e.tagName,label:e.tagName===\'INPUT\'?null:e.innerText.trim().slice(0,100),cellIndex:e.closest(\'td,th\')?.cellIndex??null})).slice(0,80)""")
        print(json.dumps({"grid_diagnostic":diagnostic},ensure_ascii=False))
        # Match the exact public column label before filtering. No unfiltered download.
        cargo=[h for h in headers if norm(h["label"])=="cargo" and re.fullmatch(r"gridPessoal_DX-GST-col\d+",h["id"])]
        if len(cargo)!=1:
            print("Cargo header not uniquely identified; export skipped")
            browser.close()
            raise ValueError("Cannot safely identify cargo column")
        col=cargo[0]["id"].split("col")[-1]
        editor=frame.locator("#gridPessoal_DXFREditorcol"+col+"_I")
        editor.fill("VEREADOR")
        editor.press("Enter")
        page.wait_for_timeout(8000)
        if norm(editor.input_value())!="vereador":
            raise ValueError("Filter not retained")
        # Verify visible grid data matches exact cargo, without logging individual rows.
        rows=frame.locator("tr[id^='gridPessoal_DXDataRow']").evaluate_all("""els=>els.filter(e=>e.getClientRects().length).map(e=>Array.from(e.cells).map(c=>c.innerText.trim()))""")
        cargo_index=2
        if frame.locator("#"+cargo[0]["id"]).evaluate("e=>e.cellIndex")!=cargo_index:
            raise ValueError("Cargo column moved")
        if not rows or any(len(row)<=cargo_index or norm(row[cargo_index])!="vereador" for row in rows):
            print(json.dumps({"visible_rows":len(rows),"cargo_filter_verified":False}))
            raise ValueError("Visible grid does not confirm exact cargo filter")
        print(json.dumps({"visible_rows":len(rows),"cargo_filter_verified":True}))
        # Export from the visible public UI; never persist raw bytes in repo/artifacts.
        with page.expect_download(timeout=45000) as event:
            frame.locator("#btnExportarJSON").click()
        download=event.value
        path=Path(download.path())
        if path.stat().st_size>12_000_000:
            raise ValueError("Export exceeds diagnostic limit")
        raw=path.read_bytes()
        data=json.loads(raw.decode("utf-8-sig"))
        summary={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"root_type":type(data).__name__,"validated":False}
        if isinstance(data,list):
            summary["rows"]=len(data)
            if data and all(isinstance(x,dict) for x in data):
                summary["field_names"]=sorted(set.intersection(*(set(x) for x in data)))[:80]
        elif isinstance(data,dict):
            summary["root_field_count"]=len(data)
        print(json.dumps(summary,ensure_ascii=False))
        download.delete()
        browser.close()
if __name__=="__main__":
    main()
