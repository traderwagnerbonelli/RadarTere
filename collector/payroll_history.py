"""Collect an explicitly requested public monthly CSV, without storing identities or publishing."""
import argparse
import hashlib
import json
import re
import time
import csv
import io
from collections import Counter
from pathlib import Path
from datetime import date
from urllib.parse import urlsplit
from collector.payroll import SOURCE, MONTHS, norm, parse_amount, ingest
from collector.payroll_identity import audit_identity

HOST=urlsplit(SOURCE).hostname
ENTITY="camara municipal de teresopolis"

def parse_competence(value):
    if not re.fullmatch(r"20\d{2}-(0[1-9]|1[0-2])",value) or value<"2025-01" or value>date.today().strftime("%Y-%m"):
        raise ValueError("Competência fora do intervalo permitido")
    return value[:4],MONTHS[int(value[-2:])-1]

def audit_csv(raw, competence, visible, pager_count, allow_missing=False):
    """Compare CSV with the visible grid and strictly parse the requested monthly subset."""
    _,month=parse_competence(competence)
    try:
        text=raw.decode("utf-8-sig")
        encoding="utf-8-sig"
    except UnicodeDecodeError:
        text=raw.decode("cp1252")
        encoding="cp1252"
    reader=csv.reader(io.StringIO(text),delimiter=";")
    headers=[norm(x) for x in next(reader)]
    required={"referencia","nome","cargo","divisao","salario base","matricula"}
    if not required.issubset(headers) or len(set(headers))!=len(headers):
        raise ValueError("Layout CSV divergente")
    rows=list(reader)
    if len(rows)!=pager_count or any(len(r)!=len(headers) for r in rows):
        raise ValueError("Quantidade ou estrutura CSV não coincide com paginação")
    records=[dict(zip(headers,r)) for r in rows]
    council=[r for r in records if norm(r["cargo"])=="vereador"]
    key=lambda r:tuple(norm(r[k]) for k in ("referencia","nome","cargo","divisao"))
    expected=Counter(tuple(norm(r[k]) for k in (0,1,2,3)) for r in visible)
    actual=Counter(key(r) for r in records)
    if not expected or expected-actual:
        raise ValueError("Identidades visíveis não conciliadas")
    monthly=[r for r in council if norm(r["referencia"])=="folha mensal - "+norm(month)]
    count=len(monthly)
    if not count:
        if allow_missing:
            return {"competence":competence,"status":"sem_referencia_identificada","monthly_records":None,"base_total_cents":None,"validated_for_publication":False}
        raise ValueError("Sem referência mensal identificável; não interpretar como zero")
    total=sum(parse_amount(r["salario base"]) for r in monthly)
    # Importer ensures division, names, unique registration, exact cent values.
    snapshot=ingest(raw,competence,count,total)
    return {"competence":competence,"source":SOURCE,"sha256":snapshot["sha256"],
        "bytes":len(raw),"encoding":encoding,"grid_rows":pager_count,
        "visible_rows_matched":sum(expected.values()),"monthly_records":count,
        "base_total_cents":total,"excluded_rows":snapshot["excluded_rows"],
        "coverage":"servidores ativos; referência folha mensal; cargo exato vereador",
        "internal_reconciliation":True,"independent_document_audit":False,
        "validated_for_publication":False}

def audit_year(raw, year, visible, pager_count, candidates=None):
    reports=[]
    for month in range(1,13):
        competence=f"{year}-{month:02d}"
        if competence>date.today().strftime("%Y-%m"):
            break
        reports.append(audit_csv(raw,competence,visible,pager_count,allow_missing=True))
    covered=[r for r in reports if r.get("internal_reconciliation")]
    result={"year":year,"source":SOURCE,"sha256":hashlib.sha256(raw).hexdigest(),
        "grid_rows":pager_count,"covered_months":len(covered),
        "monthly_reports":reports,
        "partial_base_total_cents":sum(r["base_total_cents"] for r in covered) if covered else None,
        "independent_document_audit":False,"validated_for_publication":False}
    if candidates is not None:
        snapshots=[ingest(raw,r["competence"],r["monthly_records"],r["base_total_cents"]) for r in covered]
        result["identity_audit"]=audit_identity(snapshots,candidates)
    return result

def select_combo(scope, prefix, desired):
    field=scope.locator("#"+prefix+"_I")
    if norm(field.input_value())==norm(desired):
        return
    trigger=scope.locator("#"+prefix+"_B-1")
    if trigger.count()!=1 or not trigger.is_visible():
        raise ValueError("Seletor público não localizado: "+prefix)
    trigger.click()
    # Visible text cells (T0 suffix), confirmed through interactive portal navigation.
    options=scope.locator("[id^='"+prefix+"_DDD_L_LBI'][id$='T0']:visible")
    options.first.wait_for(state="visible",timeout=10000)
    # Some dropdowns have hidden template rows before their displayed options.
    labels=[o.inner_text().strip() for o in options.all()]
    print(json.dumps({"selector":prefix,"visible_options":labels},ensure_ascii=False))
    matches=[o for o in options.all() if norm(o.inner_text())==norm(desired)]
    if len(matches)!=1:
        raise ValueError("Opção pública não identificada: "+prefix)
    # Click the rendered label, not the center of a potentially wide cell.
    point=matches[0].evaluate("""e=>{
        const walk=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);
        let n; while(n=walk.nextNode()){
            if(!n.textContent.trim())continue;
            const range=document.createRange(); range.selectNodeContents(n);
            const r=range.getBoundingClientRect(), b=e.getBoundingClientRect();
            if(r.width>0 && r.height>0 && r.left>=b.left && r.right<=b.right)
                return {x:r.left-b.left+r.width/2,y:r.top-b.top+r.height/2};
        } return null;
    }""")
    if point is None:
        raise ValueError("Rótulo visível da opção não localizado")
    matches[0].click(position=point)
    # DevExpress may repaint the form asynchronously after option selection.
    from playwright.sync_api import TimeoutError as PlaywrightTimeout
    deadline=time.monotonic()+20
    last=None
    while time.monotonic()<deadline:
        try:
            last=field.input_value(timeout=2000)
            if norm(last)==norm(desired):
                print(json.dumps({"selector":prefix,"selected":last},ensure_ascii=False))
                return
        except PlaywrightTimeout:
            pass
        time.sleep(0.5)
    print(json.dumps({"selector":prefix,"observed_value":last},ensure_ascii=False))
    raise ValueError("Seleção não confirmada: "+prefix)

def collect(competence):
    year,month=parse_competence(competence)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        try:
            page=browser.new_page(accept_downloads=True)
            response=page.goto(SOURCE,wait_until="domcontentloaded",timeout=60000)
            print(json.dumps({"portal_http_status":response.status if response else None,
                "official_host":urlsplit(page.url).hostname==HOST}))
            if response is None or response.status!=200 or urlsplit(page.url).hostname!=HOST:
                raise ValueError("Resposta do portal não confirmada; nenhuma consulta")
            page.wait_for_timeout(8000)
            entity_field=page.locator("#cmbEntidadeContabil_I")
            try:
                entity_field.wait_for(state="visible",timeout=45000)
            except Exception:
                # Diagnostic only: do not print body, credentials, or retry around a denial.
                print(json.dumps({"entity_control_visible":False,"portal_title":page.title()[:100]}))
                raise
            if norm(entity_field.input_value())!=ENTITY:
                raise ValueError("Entidade inicial divergente")
            select_combo(page,"cmbExercicio",year)
            page.wait_for_timeout(8000)
            if norm(page.locator("#cmbEntidadeContabil_I").input_value())!=ENTITY or page.locator("#cmbExercicio_I").input_value()!=year:
                raise ValueError("Entidade ou exercício divergente")
            frames=[f for f in page.frames if urlsplit(f.url).hostname==HOST and urlsplit(f.url).path.endswith("/Servidores.aspx")]
            if len(frames)!=1:
                raise ValueError("Quadro público não identificado")
            frame=frames[0]
            # The annual monthly mode disables the month selector; do not change it.
            frame.locator("#rbListagemServidoresAtivos").check()
            frame.locator("#rbTipoRefMensal").check()
            frame.locator("#btnPesquisar").click(timeout=20000)
            page.wait_for_timeout(12000)
            def verify():
                if norm(page.locator("#cmbEntidadeContabil_I").input_value())!=ENTITY or page.locator("#cmbExercicio_I").input_value()!=year:
                    raise ValueError("Entidade ou exercício mudou")
                if not frame.locator("#rbTipoRefMensal").is_checked() or not frame.locator("#rbListagemServidoresAtivos").is_checked():
                    raise ValueError("Filtros públicos divergentes")
            verify()
            # Monthly radio requests the full year, not a single month.
            title=frame.get_by_text(re.compile(r"^Servidores Ativos\s*-\s*Folhas Mensais de "+year+r"$",re.I))
            if title.count()!=1 or not title.is_visible():
                raise ValueError("Título da consulta anual não confirmado")
            print(json.dumps({"competence":competence,"entity_confirmed":True,"year_confirmed":True,"yearly_monthly_title_confirmed":True}))
            headers=frame.locator("[id^='gridPessoal_DX-GST-col']").evaluate_all("""els=>els.map(e=>({id:e.id,label:e.innerText.trim(),index:e.cellIndex}))""")
            for name,index in (("referencia",0),("nome",1),("cargo",2),("divisao",3)):
                if sum(norm(h["label"])==name and h["index"]==index for h in headers)!=1:
                    raise ValueError("Coluna pública não identificada: "+name)
            cargo=next(h for h in headers if norm(h["label"])=="cargo")
            if not re.fullmatch(r"gridPessoal_DX-GST-col\d+",cargo["id"]):
                raise ValueError("Identificador de coluna inesperado")
            editor=frame.locator("#gridPessoal_DXFREditorcol"+cargo["id"].split("col")[-1]+"_I")
            editor.fill("VEREADOR")
            editor.press("Enter")
            page.wait_for_timeout(8000)
            verify()
            if norm(editor.input_value())!="vereador":
                raise ValueError("Filtro cargo não retido")
            visible=frame.locator("tr[id^='gridPessoal_DXDataRow']").evaluate_all("""els=>els.filter(e=>e.getClientRects().length).map(e=>Array.from(e.cells).map(c=>c.innerText.trim()))""")
            if not visible or any(len(r)<4 for r in visible) or not any(norm(r[2])=="vereador" for r in visible):
                raise ValueError("Cargo exato não identificado na página visível")
            pager=frame.locator("#gridPessoal_DXPagerBottom").inner_text(timeout=5000)
            match=re.search(r"Total de linhas\s*-\s*(\d+)",pager,re.I)
            if not match:
                raise ValueError("Total de linhas não identificado")
            with page.expect_download(timeout=45000) as event:
                frame.locator("#btnExportarCSV").click()
            download=event.value
            try:
                path=Path(download.path())
                if path.stat().st_size>12_000_000:
                    raise ValueError("CSV excede limite")
                identity_path=Path(__file__).resolve().parents[1]/"data/tse-identity-2024.json"
                candidates=json.loads(identity_path.read_text(encoding="utf-8")) if identity_path.exists() else None
                report=audit_year(path.read_bytes(),year,visible,int(match.group(1)),candidates)
                print(json.dumps({"annual_csv_audit":report},ensure_ascii=False))
            finally:
                download.delete()
        finally:
            browser.close()

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("competence")
    collect(parser.parse_args().competence)
