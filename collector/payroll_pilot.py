"""Pilot: query public monthly payroll in the official UI, inspect headers and export metadata only."""
import csv
import io
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter
from decimal import Decimal

URL="https://contabilidadeteresopolis.oppcloud.com.br/transparenciacamara/?AcessoIndividual=LnkServidores"
HOST=urlsplit(URL).hostname
def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD",s.strip().lower()) if not unicodedata.combining(c))

def inspect_export(data, visible_rows):
    """Reconcile visible identities against the export; never return names or IDs."""
    required={"CARGO","NOME","REFERENCIA_NOME","DIVISAO","ID","PROVENTOS","DESCONTOS"}
    if not isinstance(data,list) or not data or any(not isinstance(x,dict) or not required.issubset(x) for x in data):
        raise ValueError("Unexpected payroll JSON schema")
    known=[x for x in data if isinstance(x["CARGO"],str) and x["CARGO"].strip()]
    selected=[x for x in known if norm(x["CARGO"])=="vereador"]
    def key(values):
        if any(not isinstance(v,str) or not v.strip() for v in values):
            raise ValueError("Invalid identity or reference field")
        return tuple(norm(v) for v in values)
    expected=Counter(key([r[0],r[1],r[3]]) for r in visible_rows)
    actual=Counter(key([r["REFERENCIA_NOME"],r["NOME"],r["DIVISAO"]]) for r in selected)
    ids=[r["ID"] for r in selected]
    if any(type(i) not in (str,int) or not str(i).strip() for i in ids):
        raise ValueError("Invalid internal ID")
    match=sum((expected & actual).values())
    return {
        "export_rows":len(data),
        "exact_cargo_rows":len(selected),
        "other_cargo_rows":len(known)-len(selected),
        "unknown_cargo_rows":len(data)-len(known),
        "field_type_counts":{k:dict(Counter(type(r[k]).__name__ for r in data)) for k in sorted(required)},
        "visible_rows":sum(expected.values()),
        "visible_rows_matched":match,
        "visible_subset_reconciled":bool(expected) and not (expected-actual),
        "monthly_reference_rows":sum(norm(r["REFERENCIA_NOME"])=="folha mensal - novembro" for r in selected),
        "official_division_rows":sum(norm(r["DIVISAO"])=="camara municipal de teresopolis" for r in selected),
        "unique_ids":len(set(str(i) for i in ids)),
        "proventos_types":sorted({type(r["PROVENTOS"]).__name__ for r in selected}),
        "descontos_types":sorted({type(r["DESCONTOS"]).__name__ for r in selected}),
        "validated_for_publication":False,
    }

def inspect_csv(raw, visible_rows):
    """Find known payroll columns, then report a reconciliation without personal data."""
    try:
        decoded=raw.decode("utf-8-sig")
        encoding="utf-8-sig"
    except UnicodeDecodeError:
        decoded=raw.decode("cp1252")
        encoding="cp1252"
    required={"referencia","nome","cargo","divisao"}
    for delimiter in (";",",","\t"):
        table=list(csv.reader(io.StringIO(decoded),delimiter=delimiter))
        for i, row in enumerate(table[:15]):
            headers=[norm(x) for x in row]
            if not required.issubset(headers) or len(set(headers))!=len(headers):
                continue
            positions={k:headers.index(k) for k in required}
            records=[r for r in table[i+1:] if len(r)==len(headers)]
            selected=[r for r in records if norm(r[positions["cargo"]])=="vereador"]
            def identity(r):
                return tuple(norm(r[positions[k]]) for k in ("referencia","nome","divisao"))
            actual=Counter(identity(r) for r in selected)
            expected=Counter(tuple(norm(r[k]) for k in (0,1,3)) for r in visible_rows)
            monthly=[r for r in selected if norm(r[positions["referencia"]])=="folha mensal - novembro"]
            summary={"encoding":encoding,"delimiter":repr(delimiter),"header_row":i+1,
                "recognized_header":True,"rows_after_header":len(table)-i-1,
                "rectangular_rows":len(records),"exact_cargo_rows":len(selected),
                "visible_rows_matched":sum((expected&actual).values()),
                "monthly_reference_rows":sum(norm(r[positions["referencia"]])=="folha mensal - novembro" for r in selected),
                "base_salary_column":"salario base" in headers,
                "registration_column":"matricula" in headers,
                "validated_for_publication":False}
            if "salario base" in headers and "matricula" in headers:
                amounts=[r[headers.index("salario base")].strip().removeprefix("R$").strip() for r in monthly]
                ids=[r[headers.index("matricula")].strip() for r in monthly]
                valid_amounts=[v for v in amounts if re.fullmatch(r"(?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}",v)]
                summary.update({"monthly_division_matches":sum(norm(r[positions["divisao"]])=="camara municipal de teresopolis" for r in monthly),
                    "monthly_names_present":sum(bool(r[positions["nome"]].strip()) for r in monthly),
                    "monthly_distinct_registration":len(set(ids)-{""}),
                    "monthly_registration_present":sum(bool(v) for v in ids),
                    "monthly_valid_base_amounts":len(valid_amounts),
                    "monthly_base_total_cents":sum(int(Decimal(v.replace(".","").replace(",","."))*100) for v in valid_amounts) if monthly and len(valid_amounts)==len(monthly) else None})
            return summary
    return {"recognized_header":False,"encoding":encoding,"validated_for_publication":False}

def main():
    from playwright.sync_api import sync_playwright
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
        try:
            if isinstance(data,list) and all(isinstance(x,dict) for x in data):
                fields=("CARGO","NOME","REFERENCIA_NOME","DIVISAO","ID","PROVENTOS","DESCONTOS")
                print(json.dumps({"raw_field_type_counts":{k:dict(Counter(type(x.get(k)).__name__ for x in data)) for k in fields}}))
            result=inspect_export(data,rows)
            print(json.dumps({"export_reconciliation":result},ensure_ascii=False))
            # Inspect only controls and pagination labels; no personal rows.
            pager=frame.locator("[id^='gridPessoal_DXPager'], [id^='gridPessoal_DX-Pager']").evaluate_all("""els=>els.filter(e=>e.getClientRects().length).map(e=>({id:e.id,tag:e.tagName,title:e.title||null})).slice(0,40)""")
            print(json.dumps({"pagination_controls":pager},ensure_ascii=False))
            buttons=frame.locator("[id^='btnExportar']").evaluate_all("""els=>els.filter(e=>e.getClientRects().length).map(e=>({id:e.id,title:e.title||null})).slice(0,30)""")
            print(json.dumps({"export_controls":buttons},ensure_ascii=False))
            # The observed CSV control is independent of JSON export. Query no new period.
            pager_text=frame.locator("#gridPessoal_DXPagerBottom").inner_text(timeout=5000)
            print(json.dumps({"pager_text":pager_text[:200]},ensure_ascii=False))
            with page.expect_download(timeout=45000) as csv_event:
                frame.locator("#btnExportarCSV").click()
            csv_download=csv_event.value
            try:
                csv_path=Path(csv_download.path())
                if csv_path.stat().st_size>12_000_000:
                    raise ValueError("CSV exceeds diagnostic limit")
                csv_raw=csv_path.read_bytes()
                csv_summary=inspect_csv(csv_raw,rows)
                csv_summary.update({"bytes":len(csv_raw),"sha256":hashlib.sha256(csv_raw).hexdigest()})
                print(json.dumps({"csv_reconciliation":csv_summary},ensure_ascii=False))
            finally:
                csv_download.delete()
            if not result["visible_subset_reconciled"] or result["unknown_cargo_rows"]:
                raise ValueError("Export requires further reconciliation; publication blocked")
        finally:
            download.delete()
            browser.close()
if __name__=="__main__":
    main()
