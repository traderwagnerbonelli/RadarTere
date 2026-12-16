"""UI pública do CKAN: download normal, sem contornar controles de acesso."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from geo_reference import RESOURCE, CSV_URL, run

PAGE=f"https://dados.teresopolis.rj.gov.br/dataset/logradouros-publicos/resource/{RESOURCE}"
if __name__=="__main__":
    with sync_playwright() as p:
        browser=p.chromium.launch()
        context=browser.new_context(accept_downloads=True)
        page=context.new_page()
        response=page.goto(PAGE,wait_until="domcontentloaded",timeout=45000)
        if response is None or response.status!=200 or page.url!=PAGE:
            raise ValueError(f"Página pública indisponível: {response.status if response else 'sem resposta'}")
        download_link=page.locator('a:visible',has_text="Baixar")
        if download_link.count()!=1 or download_link.get_attribute("href")!=CSV_URL:
            raise ValueError("Link público não identificado inequivocamente")
        with page.expect_download(timeout=30000) as info:
            download_link.click()
        download=info.value
        if download.failure() or download.url!=CSV_URL:
            raise ValueError("Download não confirmado")
        path=Path(download.path())
        result=run(path,"browser-public-download")
        context.close()
        browser.close()
    output=Path("audit/geo-reference.json")
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
