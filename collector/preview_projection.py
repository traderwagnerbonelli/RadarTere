"""Projeção restrita de evidência documental para prévia; não libera amostras contextuais."""
import json
from pathlib import Path
from urllib.parse import urlsplit

try:
    from .doe_update import validate as validate_gazette
except ImportError:
    from doe_update import validate as validate_gazette

try:
    from .citizen_followup import parliamentary_base, project_followup
except ImportError:
    from citizen_followup import parliamentary_base, project_followup

ROOT=Path(__file__).resolve().parents[1]
CAM="camarateresopolis.com.br"
GEO="dados.teresopolis.rj.gov.br"
FIN="contabilidadeteresopolis.oppcloud.com.br"
GITHUB="github.com"

def read(root,path):
    return json.loads((root/path).read_text(encoding="utf-8"))

def url(value,host):
    u=urlsplit(value)
    if u.scheme!="https" or u.hostname!=host or u.username or u.password or u.port not in (None,443):
        raise ValueError("Origem não permitida")
    return value

def run_url(value):
    value=url(value,GITHUB)
    prefix="/traderwagnerbonelli/RadarTere/actions/runs/"
    if not urlsplit(value).path.startswith(prefix):
        raise ValueError("Execução externa")
    return value

def ident(profile):
    path=urlsplit(url(profile,CAM)).path
    return path.rstrip("/").split("/")[-1]

EVENTS={
    "posse_coletiva":("Posse coletiva documentada","Notícia institucional relata a cerimônia; não comprova exercício contínuo."),
    "licenca_de_mandato":("Licença de mandato","Data de efeitos do ato; retorno não determinado."),
    "convocacao_de_suplente":("Convocação de suplente","Convocação temporária; não equivale à posse."),
    "posse_de_suplente":("Posse de suplente noticiada","Data relatada pela Câmara; fim da substituição não determinado."),
    "licenca_observada_em_noticia_institucional":("Licença mencionada pela Câmara","Notícia descreve a situação na data do evento, sem estabelecer seu término.")
}
# Só libera as ocorrências revisadas explicitamente neste ciclo; ampliações exigem novo exame.
KEYS={("posse_coletiva","2025-01-01"),("licenca_de_mandato","2025-08-07"),("convocacao_de_suplente","2025-08-08"),
      ("posse_de_suplente","2025-08-12"),("licenca_observada_em_noticia_institucional","2026-04-14")}

def session_projection(root, people):
    """Apenas a sessão e os vínculos revisados com pauta oficial e notícia posterior."""
    s=read(root,"data/session-evidence-2025-01-21.json")
    if (s["date"],s["agenda_published"],s["edition"],s["page"])!=("2025-01-21","2025-01-14",7,1):
        raise ValueError("Sessão fora do escopo revisado")
    expected={"PLC-001-2025":("Poder Executivo",["rangel"]),"PLC-002-2025":("Poder Executivo",["professora-amanda"]),
              "PL-001-2025":("Poder Executivo",[]),"PR-001-2025":("Mesa Diretora",["fidel-faria"])}
    items=[]
    for item in s["items"]:
        if item["id"] not in expected or (item["author_type"],[m["id"] for m in item["mentions"]])!=expected[item["id"]]:
            raise ValueError("Autoria ou vínculos fora do escopo")
        if item["outcome"]!="Aprovação relatada pela Câmara":
            raise ValueError("Resultado fora do escopo")
        followups=item.get("followups",[])
        approved=[{"date":"2025-02-18","status":"Aplicação do novo horário relatada pela Câmara","source":"https://camarateresopolis.com.br/camara-de-teresopolis-realiza-primeira-sessao-ordinaria-do-ano-e-define-comissoes-permanentes/"}] if item["id"]=="PR-001-2025" else []
        if followups!=approved:
            raise ValueError("Referência posterior da pauta fora do escopo")
        items.append({"id":item["id"],"title":item["title"],"author_type":item["author_type"],"outcome":item["outcome"],"followups":[dict(x,source=url(x["source"],CAM)) for x in followups],
                      "mentions":[{"id":m["id"],"name":people[m["id"]],"description":m["description"]} for m in item["mentions"]]})
    if len(items)!=len(expected) or {r["id"] for r in items}!=set(expected):
        raise ValueError("Proposições ausentes ou duplicadas")
    if s["agenda_sha256"]!="c8f799795a81e9c67eca29db208b9b425e0f1ce52f41a68db53f0d56f67e5048":
        raise ValueError("Hash da pauta divergente")
    expected_pdf="https://camarateresopolis.com.br/wp-content/uploads/2025/01/DOE_07-assinado.pdf"
    expected_news="https://camarateresopolis.com.br/camara-de-teresopolis-vota-projetos-e-reconhece-calamidade-financeira/"
    if s["agenda_pdf"]!=expected_pdf or s["news"]!=expected_news:
        raise ValueError("Fontes da sessão divergentes")
    return {"date":s["date"],"kind":"Sessão extraordinária","agenda_published":s["agenda_published"],"edition":7,"page":1,
            "agenda_pdf":url(s["agenda_pdf"],CAM),"agenda_sha256":s["agenda_sha256"],"news":url(s["news"],CAM),
            "convocation_news":url(s["convocation_news"],CAM),"run":run_url(s["run"]),"items":items,
            "limit":"Pauta oficial e aprovação relatada em notícia institucional. Não há ata nominal ou íntegra das proposições nesta amostra. Manifestações noticiadas não são autoria, presença certificada ou voto nominal."}

# Vínculos verificados nas notícias oficiais de 03/03 e 28/04/2026.
NEWS_RULES={"PL-010-2026":["2026-03-03","executivo",None,"aprovação noticiada",[]],"PL-017-2026":["2026-03-03","vereador","professora-amanda","apresentação noticiada",[]],"PL-018-2026":["2026-03-03","vereador","professora-amanda","apresentação noticiada",[]],"PL-022-2026":["2026-03-03","apresentador","hygor-faraco","apresentação noticiada",[]],"PLC-007-2026":["2026-04-28","vereador","mauricio-lopes","aprovação noticiada",["Alto"]],"PL-074-2026":["2026-04-28","vereador","luciano-santos","aprovação noticiada",[]],"PL-075-2026":["2026-04-28","vereador","paulinho-nogueira","aprovação noticiada",[]],"PL-076-2026":["2026-04-28","não informado",None,"aprovação noticiada",["Alto"]]}
NEWS_SOURCES={"2026-03-03":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-reajuste-salarial-dos-servidores-e-debate-educacao-saude-e-obras/","2026-04-28":"https://camarateresopolis.com.br/camara-aprova-por-unanimidade-revogacao-da-lei-dos-20-andares-e-celebra-chegada-da-radioterapia-a-teresopolis/"}
NEWS_RULES.update({"REQ-APOIO-001-2026":["2026-02-26","vereador","professora-amanda","aprovação noticiada",[]],"PLC-009-2024":["2025-05-21","executivo",None,"leitura noticiada",[]]})
NEWS_SOURCES.update({"2026-02-26":"https://camarateresopolis.com.br/camara-de-teresopolis-debate-aguas-da-imperatriz-catadores-saude-e-seguranca-no-transito-na-3a-sessao-de-2026/","2025-05-21":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/"})

NEWS_SOURCES["2026-10-06"]="https://camarateresopolis.com.br/camara-debate-aplicacao-das-emendas-parlamentares-e-atendimento-da-saude-e-servicos-publicos/"

NEWS_SOURCES.update({'2025-03-06': 'https://camarateresopolis.com.br/vereadores-cobram-providencias-sobre-infestacao-de-moscas-em-agua-quente/', '2026-03-05': 'https://camarateresopolis.com.br/camara-de-teresopolis-debate-cemiterio-municipal-cafe-popular-esporte-e-recuperacao-de-estradas-em-sessao-ordinaria/', '2026-03-24': 'https://camarateresopolis.com.br/camara-de-teresopolis-recebe-mobilizacao-do-crefito-e-vereador-pede-apoio-formal-a-valorizacao-de-fisioterapeutas-e-terapeutas-ocupacionais/'})
NEWS_RULES["PL-029-2026"]=["2026-03-05","apresentador","diego-barbosa","apresentação noticiada",[]]

NEWS_SOURCES["2025-02-20"]="https://camarateresopolis.com.br/camara-de-teresopolis-estabelece-comissoes-e-homenageia-personalidades/"

NEWS_SOURCES.update({"2025-05-15":"https://camarateresopolis.com.br/sessao-da-camara-destaca-projetos-sociais-infraestrutura-e-combate-a-violencia-infantil/","2025-08-07":"https://camarateresopolis.com.br/camara-de-teresopolis-destaca-agosto-lilas-e-avanca-em-projetos-para-mulheres-esporte-e-infraestrutura/"})

def notes_projection(root,people):
    expected={"nota-2026-02-26-aguas":["2026-02-26","requerimento aprovado segundo notícia; número não informado",[{"id":"hygor-faraco","role":"apresentação"}],[]],"nota-2025-05-21-tereprev":["2025-05-21","requerimento conjunto aprovado segundo notícia; número não informado",[{"id":"professora-amanda","role":"autoria informada"},{"id":"rangel","role":"autoria informada"},{"id":"paulinho-nogueira","role":"autoria informada"}],[]],"nota-2025-05-21-beiralinha":["2025-05-21","sugestão noticiada; protocolo e aprovação não comprovados",[{"id":"mauricio-lopes","role":"sugestão"}],["Beiralinha"]]}
    expected.update({"nota-2026-10-06-emendas":["2026-10-06","requerimento apresentado segundo notícia; número e resultado não informados",[{"id":"professora-amanda","role":"apresentação"}],[]],"nota-2026-10-06-manilhas":["2026-10-06","pedido de informação noticiado; número e resultado não informados",[{"id":"rangel","role":"apresentação"}],["Canoas"]],"nota-2026-10-06-bonsucesso":["2026-10-06","manifestação noticiada; não comprova protocolo nem ocorrência alegada",[{"id":"fidel-faria","role":"manifestação"}],["Bonsucesso"]],"nota-2026-10-06-caleme-posse":["2026-10-06","manifestação noticiada; não comprova execução ou conclusão de obras",[{"id":"vereador-toto-online","role":"manifestação"}],["Caleme","Posse"]],"nota-2026-10-06-posse-saude":["2026-10-06","manifestação noticiada; não comprova pedido protocolado ou execução",[{"id":"paulinho-nogueira","role":"manifestação"}],["Posse"]],"nota-2026-10-06-vargem-grande":["2026-10-06","manifestação noticiada; não comprova protocolo nem ocorrência alegada",[{"id":"bruninho-almeida","role":"manifestação"}],["Vargem Grande"]],"nota-2026-10-06-posse-estrada":["2026-10-06","manifestação noticiada; não comprova protocolo nem ocorrência alegada",[{"id":"rangel","role":"cobrança"}],["Posse"]],"nota-2026-10-06-recomecar-mulher":["2026-10-06","encaminhamento a comissões noticiado; número não informado",[{"id":"marcia-valentim","role":"autoria informada"}],[]],"nota-2026-10-06-relacionamentos":["2026-10-06","encaminhamento a comissões noticiado; número não informado",[{"id":"paulinho-nogueira","role":"autoria informada"}],[]]})
    expected.update({'nota-2025-03-06-agua-quente-requerimento': ['2025-03-06', 'requerimento aprovado segundo notícia; número não informado', [{'id': 'fabinho-file', 'role': 'apresentação'}], ['Água Quente']], 'nota-2025-03-06-agua-quente-fiscalizacao': ['2025-03-06', 'manifestação noticiada; não comprova protocolo nem ocorrência alegada', [{'id': 'rangel', 'role': 'cobrança'}], ['Água Quente']], 'nota-2025-03-06-agua-quente-turismo': ['2025-03-06', 'manifestação noticiada; não comprova protocolo nem ocorrência alegada', [{'id': 'cacau-reporter', 'role': 'manifestação'}], ['Água Quente']], 'nota-2025-03-06-agua-quente-forca-tarefa': ['2025-03-06', 'sugestão noticiada; protocolo e aprovação não comprovados', [{'id': 'paulinho-nogueira', 'role': 'sugestão'}], ['Água Quente']], 'nota-2025-03-06-agua-quente-oficios': ['2025-03-06', 'sugestão noticiada; protocolo e aprovação não comprovados', [{'id': 'dr-raimundo-amorim', 'role': 'sugestão'}], ['Água Quente']], 'nota-2026-03-05-cruzeiro': ['2026-03-05', 'relato noticiado; pedido original e execução não comprovados', [{'id': 'bruninho-almeida', 'role': 'manifestação'}, {'id': 'dudu-do-resgate', 'role': 'pedido atribuído no relato'}], ['Cruzeiro']], 'nota-2026-03-05-imbui-vargem': ['2026-03-05', 'manifestação noticiada; não comprova execução ou conclusão de obras', [{'id': 'bruninho-almeida', 'role': 'manifestação'}], ['Imbiú', 'Vargem Grande']], 'nota-2026-03-05-canoas-prata-varginha': ['2026-03-05', 'manifestação noticiada; não comprova execução ou conclusão de obras', [{'id': 'paulinho-nogueira', 'role': 'manifestação'}], ['Canoas', 'Prata', 'Varginha']], 'nota-2026-03-05-meudon-cameras': ['2026-03-05', 'pedido noticiado; número e resultado não informados', [{'id': 'andre-do-gas', 'role': 'apresentação'}], ['Jardim Meudon']], 'nota-2026-03-24-crefito-apoio': ['2026-03-24', 'pedido noticiado; documento de apoio emitido não comprovado', [{'id': 'hygor-faraco', 'role': 'apresentação'}], []]})
    # Novas referências revisadas diretamente nas notícias oficiais de 03/03 e 28/04/2026.
    expected.update({"nota-2026-03-03-cuidadores":["2026-03-03","indicação noticiada; número, protocolo e resultado não informados",[{"id":"diego-barbosa","role":"apresentação"}],[]],"nota-2026-03-03-fontes":["2026-03-03","solicitação verbal noticiada; não comprova protocolo ou execução",[{"id":"hygor-faraco","role":"solicitação verbal"}],[]],"nota-2026-03-03-praca-olimpica":["2026-03-03","apelo noticiado; número, protocolo e resultado não informados",[{"id":"dr-raimundo-amorim","role":"solicitação"}],["Praça Olímpica"]],"nota-2026-03-03-sao-pedro":["2026-03-03","informe noticiado; o registro não comprova autoria do serviço nem sua execução",[{"id":"marcia-valentim","role":"informe"}],["São Pedro"]],"nota-2026-03-03-br495":["2026-03-03","manifestação noticiada; ofício e execução não comprovados",[{"id":"cacau-reporter","role":"relato de envio de ofício"}],["Santa Rita","Vale do Cuiabá"]],"nota-2026-03-03-pavimento":["2026-03-03","manifestação conjunta noticiada; número, protocolo e execução não comprovados",[{"id":"paulinho-nogueira","role":"cobrança"},{"id":"andre-do-gas","role":"cobrança"}],["Centro","Pimenteiras","Tenente Luiz Meireles"]],"nota-2026-03-03-contrapartidas":["2026-03-03","manifestação noticiada; não comprova protocolo ou execução",[{"id":"rangel","role":"manifestação"}],[]],"nota-2026-04-28-endometriose":["2026-04-28","solicitação noticiada; número, protocolo e resultado não informados",[{"id":"dr-raimundo-amorim","role":"solicitação"}],[]],"nota-2026-04-28-minuto-silencio":["2026-04-28","homenagem em plenário noticiada; não equivale a moção formal numerada",[{"id":"paulinho-nogueira","role":"solicitação"}],[]]})
    reviewed_titles={"nota-2026-03-03-cuidadores":"Indicação sobre continuidade dos contratos de cuidadores nas escolas municipais","nota-2026-03-03-fontes":"Solicitação de sinalização da qualidade da água das fontes","nota-2026-03-03-praca-olimpica":"Solicitação de vistoria e laudo de segurança em imóvel na Praça Olímpica","nota-2026-03-03-sao-pedro":"Informe sobre atendimento móvel de saúde no São Pedro","nota-2026-03-03-br495":"Relato de ofício ao DNIT sobre interdição da BR-495 e caminhos alternativos","nota-2026-03-03-pavimento":"Cobrança sobre pavimento após intervenções da concessionária no Centro, Pimenteiras e Tenente Luiz Meireles","nota-2026-03-03-contrapartidas":"Defesa de contrapartidas municipais em intervenções da concessionária de água","nota-2026-04-28-endometriose":"Solicitação de serviço municipal de cirurgia de endometriose","nota-2026-04-28-minuto-silencio":"Pedido de minuto de silêncio em memória de três falecidos"}
    expected.update({"nota-2025-02-20-congratulacoes-erika":["2025-02-20","voto de congratulações noticiado; número e documento original não informados",[{"id":"dr-raimundo-amorim","role":"autoria informada"}],[]],"nota-2025-02-20-congratulacoes-adevaldo":["2025-02-20","voto de congratulações noticiado; número e documento original não informados",[{"id":"dr-raimundo-amorim","role":"autoria informada"}],[]],"nota-2025-02-20-congratulacoes-andreia":["2025-02-20","voto de congratulações noticiado; número e documento original não informados",[{"id":"dr-raimundo-amorim","role":"autoria informada"}],[]]})
    reviewed_titles.update({"nota-2025-02-20-congratulacoes-erika":"Voto de congratulações à vereadora Erika Marra","nota-2025-02-20-congratulacoes-adevaldo":"Voto de congratulações ao Sr. Adevaldo","nota-2025-02-20-congratulacoes-andreia":"Voto de congratulações à Sra. Andreia"})
    expected.update({"nota-2025-05-15-rj130":["2025-05-15","requerimento conjunto apresentado segundo notícia; número e resultado não informados",[{"id":"rangel","role":"apresentação"},{"id":"vitinho","role":"apresentação"}],["Motas","Soledade"]],"nota-2025-05-15-sala-laranja":["2025-05-15","projeto apresentado segundo notícia; número e resultado não informados",[{"id":"cale","role":"apresentação"},{"id":"marcia-valentim","role":"apresentação"},{"id":"cacau-reporter","role":"apresentação"}],[]],"nota-2025-05-15-hipismo":["2025-05-15","projeto na pauta noticiada para 20/05; aprovação em primeira votação noticiada em 21/05; número não informado",[{"id":"professora-amanda","role":"autoria informada na pauta noticiada"}],[]],"nota-2025-05-15-feirarte":["2025-05-15","projeto na pauta noticiada para 20/05; aprovação em primeira votação noticiada em 21/05; número não informado",[{"id":"cacau-reporter","role":"autoria informada na pauta noticiada"}],[]],"nota-2025-05-15-maes-solo":["2025-05-15","projeto na pauta noticiada para 20/05; aprovação em primeira votação noticiada em 21/05; número não informado",[{"id":"cale","role":"autoria informada na pauta noticiada"}],[]],"nota-2025-05-15-farmacia":["2025-05-15","projeto na pauta noticiada para 20/05; aprovação em primeira votação noticiada em 21/05; número não informado",[{"id":"diego-barbosa","role":"autoria informada na pauta noticiada"}],[]],"nota-2025-05-15-instituto-iad":["2025-05-15","projeto na pauta noticiada para 20/05; aprovação em primeira votação noticiada em 21/05; número não informado",[{"id":"dudu-do-resgate","role":"autoria informada na pauta noticiada"}],[]],"nota-2025-05-15-dia-teatro":["2025-05-15","projeto na pauta noticiada para 20/05; aprovação em primeira votação noticiada em 21/05; número não informado",[{"id":"erika-marra","role":"autoria informada na pauta noticiada"}],[]],"nota-2025-05-15-gremio":["2025-05-15","projeto na pauta noticiada para 20/05; aprovação em primeira votação noticiada em 21/05; número não informado",[{"id":"dr-raimundo-amorim","role":"autoria informada na pauta noticiada"}],[]],"nota-2025-05-15-vivendas":["2025-05-15","manifestação noticiada; protocolo e execução não comprovados",[{"id":"cacau-reporter","role":"cobrança"}],["Vivendas Três Marias"]],"nota-2025-05-15-pimentel":["2025-05-15","manifestação noticiada; protocolo e ocorrência alegada não comprovados",[{"id":"cacau-reporter","role":"manifestação"}],["Pimentel"]],"nota-2025-08-07-procuradoria":["2025-08-07","requerimento aprovado segundo notícia; número não informado",[{"id":"erika-marra","role":"apresentação"}],[]],"nota-2025-08-07-revisao-lei-organica":["2025-08-07","requerimento aprovado segundo notícia; número não informado",[{"id":"dr-raimundo-amorim","role":"autoria informada"}],[]]})
    reviewed_titles.update({"nota-2025-05-15-rj130":"Retorno viário na RJ-130 junto a Motas e Soledade","nota-2025-05-15-sala-laranja":"Sala Laranja para acolhimento de crianças vítimas de violência","nota-2025-05-15-hipismo":"Inclusão do campeonato de hipismo de inverno no calendário municipal","nota-2025-05-15-feirarte":"Divulgação turística da Feirarte e da feira do Terminal Turístico","nota-2025-05-15-maes-solo":"Prioridade para mães solo em políticas públicas municipais","nota-2025-05-15-farmacia":"Farmácia municipal e banco de medicamentos provenientes de doações","nota-2025-05-15-instituto-iad":"Reconhecimento de utilidade pública do Instituto IAD","nota-2025-05-15-dia-teatro":"Criação de uma data municipal dedicada ao teatro","nota-2025-05-15-gremio":"Reconhecimento do Grêmio Recreativo como patrimônio cultural","nota-2025-05-15-vivendas":"Cobrança por iluminação, limpeza e circulação de ônibus em Vivendas Três Marias","nota-2025-05-15-pimentel":"Relato de problemas de esgoto no Pimentel","nota-2025-08-07-procuradoria":"Requerimento pela permanência da Procuradoria da Mulher na Lei Orgânica","nota-2025-08-07-revisao-lei-organica":"Requerimento de comissão especial para atualização da Lei Orgânica"})
    followup_sources={"nota-2025-05-15-hipismo":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/","nota-2025-05-15-feirarte":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/","nota-2025-05-15-maes-solo":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/","nota-2025-05-15-farmacia":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/","nota-2025-05-15-instituto-iad":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/","nota-2025-05-15-dia-teatro":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/","nota-2025-05-15-gremio":"https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/"}
    results=[]
    for r in read(root,"data/legislative-news-notes.json")["records"]:
        if r["id"] in reviewed_titles and r["title"]!=reviewed_titles[r["id"]]:
            raise ValueError("Título revisado divergente")
        if r["id"] not in expected or [r["date"],r["kind"],r["people"],r["localities"]]!=expected[r["id"]] or r["source"]!=NEWS_SOURCES[r["date"]]:
            raise ValueError("Referência sem número fora do escopo revisado")
        if r.get("followup_source")!=followup_sources.get(r["id"]):
            raise ValueError("Fonte de etapa posterior divergente")
        item={"id":r["id"],"date":r["date"],"title":r["title"],"kind":r["kind"],"people":[dict(a,name=people[a["id"]]) for a in r["people"]],"localities":r["localities"],"source":url(r["source"],CAM)}
        if r.get("followup_source"):
            item["followup_source"]=url(r["followup_source"],CAM)
        results.append(item)
    if len(results)!=len(expected) or {r["id"] for r in results}!=set(expected):
        raise ValueError("Referências ausentes ou duplicadas")
    return results

NEWS_SOURCES["2025-06-24"]="https://camarateresopolis.com.br/camara-de-teresopolis-aprova-emprestimo-para-quitacao-de-precatorios-e-alivio-fiscal/"
NEWS_RULES["PLC-018-2025"]=["2025-06-24","executivo",None,"aprovação noticiada",[]]
# Eventos posteriores explícitos, sem inferir situação jurídica ou apagar a primeira fonte.
FOLLOWUP_RULES={"PL-022-2026":[{"date":"2026-03-24","status":"aprovação noticiada","role":"vereador","person":"hygor-faraco","source":NEWS_SOURCES["2026-03-24"]}]}

def news_projection(root,people):
    raw=read(root,"data/legislative-news-evidence-2026.json")
    rows=[]
    for r in raw["records"]:
        if r["id"] not in NEWS_RULES or [r["date"],r["role"],r["person"],r["status"],r["localities"]]!=NEWS_RULES[r["id"]]:
            raise ValueError("Relato fora do escopo revisado")
        if r["source"]!=NEWS_SOURCES[r["date"]]:
            raise ValueError("Notícia divergente")
        followups=r.get("followups",[])
        if followups!=FOLLOWUP_RULES.get(r["id"],[]):
            raise ValueError("Eventos posteriores fora do escopo revisado")
        previous=r["date"]
        timeline=[]
        for event in [{"date":r["date"],"status":r["status"],"role":r["role"],"person":r["person"],"source":r["source"]},*followups]:
            if event["date"]<previous or event["source"]!=NEWS_SOURCES[event["date"]]:
                raise ValueError("Cronologia ou fonte divergente")
            previous=event["date"]
            timeline.append({"date":event["date"],"status":event["status"],"role":event["role"],
                             "person":{"id":event["person"],"name":people[event["person"]]} if event["person"] else None,
                             "source":url(event["source"],CAM)})
        rows.append({"id":r["id"],"title":r["title"],"date":r["date"],"role":r["role"],
                     "person":{"id":r["person"],"name":people[r["person"]]} if r["person"] else None,
                     "status":r["status"],"localities":r["localities"],"source":url(r["source"],CAM),"timeline":timeline})
    if len(rows)!=len(NEWS_RULES) or {r["id"] for r in rows}!=set(NEWS_RULES):
        raise ValueError("Relatos ausentes ou duplicados")
    return rows

def tce_payroll_projection(root):
    """Publica a cobertura cruzada, nunca os valores nem uma folha nominal."""
    try:
        from .tce_payroll import compare,query
    except ImportError:
        from tce_payroll import compare,query
    raw=read(root,"data/tce-payroll-audit.json")
    local=read(root,"data/payroll-aggregate-review.json")
    if raw["validated_for_publication"] is not False or raw["unit"]!="CAMARA TERESOPOLIS" or raw["group"]!="Agente Político" or raw["checked"]!="2026-12-17":
        raise ValueError("Escopo de auditoria TCE alterado")
    expected=[(2025,131,"a25c6b99ca4a64460dfe744ca4225707ec1f0a0813422718ce1aa9ee41100bb0",list(range(1,13))),(2026,114,"fb5e42dcdce22749a18c31f208819ae742a1948f934eb2c87dc7503e3aa3fcba",list(range(1,11)))]
    if len(raw["years"])!=2:raise ValueError("Exercícios TCE divergentes")
    result=[]
    for y,(year,count,sha,months) in zip(raw["years"],expected):
        if (y["year"],y["returned_rows"],y["sha256"],y["source"])!=(year,count,sha,query(year)):
            raise ValueError("Proveniência TCE divergente")
        if [r["competence"] for r in y["monthly"]]!=[f"{year}-{m:02}" for m in months]:
            raise ValueError("Cobertura TCE divergente")
        if any(r["quantity"]!=21 or type(r["remuneration_cents"]) is not int or r["remuneration_cents"]<=0 for r in y["monthly"]):
            raise ValueError("Agregado TCE inválido")
        calculated=compare(y,next(x for x in local["years"] if x["year"]==str(year)))
        if year==2026:
            if calculated[:-1]!=y["comparison"] or calculated[-1]!= {"competence":"2026-12","tce_quantity":None,"tce_remuneration_cents":None,"csv_records":21,"csv_salary_base_cents":18939900,"comparison":"somente_csv"}:
                raise ValueError("Nova competência CSV fora do escopo revisado")
        elif calculated!=y["comparison"]:raise ValueError("Comparação TCE divergente")
        result.append({"year":year,"source":url(y["source"],"dados.tcerj.tc.br"),"sha256":sha,"months":[{"competence":r["competence"],"status":r["comparison"]} for r in calculated]})
    statuses={r["competence"]:r["status"] for y in result for r in y["months"]}
    if len(statuses)!=24 or {k:v for k,v in statuses.items() if v!="coincidencia_numerica"}!={"2025-01":"somente_tce","2025-08":"divergencia_numerica","2026-11":"somente_csv","2026-12":"somente_csv"}:
        raise ValueError("Resultado de conferência não revisado")
    return {"checked":raw["checked"],"run":run_url(raw["run"]),"crosscheck_run":run_url("https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50206151565"),"documentation":url(raw["documentation"],"dados.tcerj.tc.br"),"years":result,
            "scope":"Comparação numérica entre remuneração agregada SIGFIS da categoria Agente Político (Câmara) e salário-base mensal do CSV. Não estabelece equivalência contábil, identidade nominal ou pagamento efetivo. Não preenche lacunas do CSV."}

def budget_projection(root):
    b=read(root,"data/annual-budget-2025.json")
    fields=("authorized_cents","committed_cents","liquidated_cents","paid_cents","personnel_and_charges_paid_cents","remaining_authorization_cents")
    expected=(2731789211,2700205910,2660637238,2660637238,2402314794,31583301)
    if b["year"]!=2025 or b["entity"]!="Câmara Municipal de Teresópolis" or tuple(b[f] for f in fields)!=expected or not all(type(b[f]) is int for f in fields):
        raise ValueError("Balanço fora do escopo conciliado")
    if b["authorized_cents"]-b["committed_cents"]!=b["remaining_authorization_cents"] or not 0<=b["personnel_and_charges_paid_cents"]<=b["paid_cents"]<=b["liquidated_cents"]<=b["committed_cents"]:
        raise ValueError("Balanço inconsistente")
    sources=[{"title":"Anexo 02 — despesas por categorias econômicas","url":"https://camarateresopolis.com.br/wp-content/uploads/2026/09/item-04-Anexo-2-despesa.pdf","page":1,"sha256":"4349310555615c876866869e1f5a3559b9153e7f4a55a4924c60b1ef693f4604"},{"title":"Anexo 11 — comparativo da despesa autorizada com a realizada","url":"https://camarateresopolis.com.br/wp-content/uploads/2026/09/item-06-Anexo-11.pdf","page":2,"sha256":"da951338ea12db3aad398874695109ead0c29a19089f7c088c1ba98336db4a8b"},{"title":"Anexo 12 — balanço orçamentário (31/12/2025)","url":"https://camarateresopolis.com.br/wp-content/uploads/2026/09/item-08-Anexo-12.pdf","page":2,"sha256":"6682ad7d57ec512c3e7e53a65da52c6cb9eac9ec5db05e2396eaabbfeebe9687"}]
    if b["sources"]!=sources:
        raise ValueError("Anexos divergentes")
    return {**{k:b[k] for k in ("year","entity","scope","checked",*fields)},"hash_run":run_url(b["hash_run"]),"sources":[dict(s,url=url(s["url"],CAM)) for s in sources]}

def election_projection(root,people):
    """Only audited official election votes, never parliamentary votes."""
    import hashlib
    path=root/"data/tse-votes-2024.json"
    if hashlib.sha256(path.read_bytes()).hexdigest()!="8420f8b524041e44ba69ef4921919bcad76ad30c94274850e75755e2d463f920":
        raise ValueError("Snapshot eleitoral fora da revisão")
    raw=read(root,"data/tse-votes-2024.json")
    if (raw["year"],raw["turn"],raw["municipality"],raw["field"],raw["local_rows"])!=(2024,1,"Teresópolis/RJ","QT_VOTOS_NOMINAIS",738):
        raise ValueError("Escopo eleitoral divergente")
    if raw["sha256"]!="46b12e024d821468ef319774d433175d41698108d978d0c86e6844450feee559" or raw["bytes"]!=48273771:
        raise ValueError("Arquivo TSE divergente")
    rows=raw["records"]
    if len(rows)!=len(people) or {r["id"] for r in rows}!=set(people) or len({r["candidate_id"] for r in rows})!=len(rows):
        raise ValueError("Perfis eleitorais divergentes")
    if any(type(r["votes"]) is not int or r["votes"]<0 or r["zones"]!=[38,195] for r in rows):
        raise ValueError("Contagem eleitoral inválida")
    return {"year":2024,"turn":1,"checked":raw["checked"],"source":url(raw["source"],"cdn.tse.jus.br"),"catalog":url(raw["catalog"],"dadosabertos.tse.jus.br"),
            "run":run_url(raw["run"]),"sha256":raw["sha256"],"field":raw["field"],
            "scope":"Votos nominais recebidos na eleição municipal de 2024, somados nas zonas 38 e 195 de Teresópolis. Não são votos em plenário, nem comprovam situação atual do mandato.",
            "records":[{"id":r["id"],"votes_received":r["votes"],"zones":r["zones"]} for r in rows]}

def reported_votes_projection(root, people):
    """Evidência individual explícita; não deduz votos pelo placar coletivo."""
    raw=read(root,"data/reported-votes.json")
    session=read(root,"data/session-evidence-2025-01-21.json")
    expected={"person_id":"rangel","proposal_id":"PR-001-2025","date":"2025-01-21","choice":"Não",
              "source":"https://camarateresopolis.com.br/camara-de-teresopolis-vota-projetos-e-reconhece-calamidade-financeira/","agenda":"https://camarateresopolis.com.br/wp-content/uploads/2025/01/DOE_07-assinado.pdf","source_kind":"Notícia institucional"}
    if raw["records"]!=[expected] or expected["person_id"] not in people:
        raise ValueError("Voto noticiado fora do escopo revisado")
    if (session["date"],session["news"],session["agenda_pdf"])!=(expected["date"],expected["source"],expected["agenda"]):
        raise ValueError("Sessão não conciliada")
    item=next(i for i in session["items"] if i["id"]==expected["proposal_id"])
    return [dict(expected,title=item["title"],author_type=item["author_type"],
                 source=url(expected["source"],CAM),agenda=url(expected["agenda"],CAM),
                 limit="Voto individual explicitamente relatado pela Câmara. A pauta identifica a matéria, não o voto. Ata e registro nominal integral não localizados.")]

def reported_attendance_projection(root, people):
    """Apenas ausência individual explícita; não é lista nem frequência."""
    raw=read(root,"data/reported-attendance.json")
    expected={"person_id":"marcia-valentim","date":"2025-12-11","status":"Ausência noticiada",
              "justification":None,"session_kind":"Sessão ordinária",
              "reference":"Processo administrativo nº 667/2025 — apreciação das contas municipais de 2023",
              "source":"https://camarateresopolis.com.br/plenario-da-camara-reprova-as-contas-do-governo-municipal-de-2023-seguindo-parecer-do-tribunal-de-contas-do-estado/","source_kind":"Notícia institucional"}
    if raw["records"]!=[expected] or expected["person_id"] not in people:
        raise ValueError("Frequência noticiada fora do escopo revisado")
    return [dict(expected,source=url(expected["source"],CAM),
                 limit="A Câmara identifica uma ausência na votação. A notícia não informa justificativa. Não equivale a falta injustificada nem permite calcular frequência.")]

def project(root=ROOT):
    roster=read(root,"site/data/vereadores.json")["records"]
    people={ident(r["profile_url"]):r["name"] for r in roster}
    if len(people)!=len(roster):
        raise ValueError("Identidade ambígua")
    # Perfil histórico comprovado nas fontes de convocação e posse; não faz parte do cadastro exibido.
    people["vereador-toto-online"]="Totó Online"
    raw=read(root,"data/mandate-evidence.json")
    events=[]
    for e in raw["events"]:
        key=(e["event"],e["date"])
        if key not in KEYS:
            continue
        ids=[ident(x) for x in e.get("profiles",[e["profile"]] if "profile" in e else [])]
        if not ids or any(i not in people for i in ids):
            raise ValueError("Perfil não conciliado")
        related=ident(e["substituted_profile"]) if e.get("substituted_profile") else None
        if related and related not in people:
            raise ValueError("Perfil substituído não conciliado")
        title,limit=EVENTS[e["event"]]
        events.append({"type":e["event"],"date":e["date"],"title":title,"limit":limit,"person_ids":ids,
                       "related_id":related,"source":url(e["source"],CAM),"published":e["source_published"],
                       "act":e.get("act"),"page":e.get("page")})
    if len(events)!=len(KEYS) or {(r["type"],r["date"]) for r in events}!=KEYS:
        raise ValueError("Eventos esperados ausentes ou duplicados")
    if set(next(e for e in events if e["type"]=="posse_coletiva")["person_ids"]) != set(people)-{"vereador-toto-online"}:
        raise ValueError("Posse coletiva não conciliada com cadastro")
    d=read(root,"data/legislative-evidence.json")
    records=[r for r in d["records"] if r["proposal_id"]=="PL-197-2025"]
    if len(records)!=1:
        raise ValueError("Dossiê não identificado")
    r=records[0]
    if r["vote"] is not None or r["attendance"] is not None or r["law_in_force"] is not None or r["document"]["number_confirmed_in_pdf"] is not False:
        raise ValueError("Escopo de dossiê alterado")
    ids=[ident(a["profile"]) for a in r["authors"]]
    if set(ids)!={"rangel","erika-marra"} or len(ids)!=2:
        raise ValueError("Autoria fora do escopo")
    geo=read(root,"data/geo-reference-2026.json")
    labels=geo["bairro_labels"]
    if len(labels)!=geo["csv"]["distinct_labels"] or len(set(labels))!=len(labels):
        raise ValueError("Rótulos geográficos inconsistentes")
    comparison={x["documented_label"]:x for x in geo["comparisons"]}
    localities=[]
    for loc in r["localities"]:
        match=comparison[loc["label"]]
        localities.append({"label":loc["label"],"group":loc["group"],"postal_match":match["status"]=="exact_normalized"})
    if len(localities)!=5:
        raise ValueError("Abrangência não conciliada")
    dossier={"id":r["proposal_id"],"title":"Polos gastronômicos","type":"Minuta vinculada a projeto de lei por notícia institucional",
             "session_date":r["session_date"],"authors":[{"id":i,"name":people[i]} for i in ids],"localities":localities,
             "source":url(r["reference_source"],CAM),"pdf":url(r["document"]["url"],CAM),
             "pages":{"title":r["document"]["title_page"],"authors":r["document"]["authors_page"],"localities":r["document"]["localities_page"]},
             "sha256":"9467f3bfabbc93538dda24f1f48bf626c1c94b8c4388d9a98f6c61138cd714b6",
             "run":run_url("https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49828148927"),
             "limit":"O número é indicado pela notícia vinculante; está em branco na minuta. Autoria documental não comprova presença, voto, sanção ou vigência. As localidades são abrangência de uma única proposta, não pedidos."}
    audit=read(root,"data/payroll-identity-audit-2025.json")
    if audit["csv_sha256"]!="3560b877996e08c878a282b00f913939260b76ad04e39f75cf247cac9cb0fc81" or audit["tenure_audit_complete"] is not False or audit["validated_for_publication"] is not False:
        raise ValueError("Auditoria financeira fora do escopo")
    rows=audit["monthly_identity_coverage"]
    if [(r["competence"],r["records"],r["exact_candidate_name_matches"],r["unmatched"],r["ambiguous"]) for r in rows]!=[(f"2025-{m:02}",21,21,0,0) for m in range(2,13)]:
        raise ValueError("Conciliação nominal divergente")
    audit26=read(root,"data/payroll-identity-audit-2026.json")
    if audit26["csv_sha256"]!="f1ce8722f6f385ebbc2c3204a711754b509edb8b54b75f1d61674c8500df4c43" or audit26["run"]!="https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50206151565" or audit26["tenure_audit_complete"] is not False or audit26["validated_for_publication"] is not False:
        raise ValueError("Auditoria de 2026 fora do escopo")
    if [(r["competence"],r["records"],r["exact_candidate_name_matches"],r["unmatched"],r["ambiguous"]) for r in audit26["monthly_identity_coverage"]]!=[(f"2026-{m:02}",21,21,0,0) for m in range(1,13)] or audit26["registrations_with_name_conflict"] or audit26["profiles_with_multiple_registrations"]:
        raise ValueError("Conciliação nominal 2026 divergente")
    p=read(root,"data/payroll-preview-coverage.json")
    years=[]
    for y in p["years"]:
        if y["year"] not in (2025,2026) or y["months"]!=sorted(set(y["months"])) or any(m<1 or m>12 for m in y["months"]):
            raise ValueError("Cobertura inválida")
        years.append({"year":y["year"],"months":y["months"],"rows":y["rows"],"evidence":run_url(y["evidence"]),
                      "sha256":y["sha256"],"identity_status":y["identity_status"]})
    if [(y["year"],y["months"],y["rows"]) for y in years]!=[(2025,list(range(2,13)),231),(2026,list(range(1,13)),252)]:
        raise ValueError("Cobertura difere da conciliação registrada")
    if years[1]["sha256"]!=audit26["csv_sha256"] or years[1]["evidence"]!=audit26["run"]:
        raise ValueError("Cobertura e auditoria 2026 divergentes")
    notes=notes_projection(root,people)
    return {"parliamentary_base":parliamentary_base(read(root,"data/payroll-aggregate-review.json"),p),"citizen_followup":project_followup(notes,people),"checked":"2026-12-21","election":election_projection(root,people),"people":[{"id":i,"name":n} for i,n in people.items()],
            "historical_profile":{"id":"vereador-toto-online","name":"Totó Online",
                                  "source":"https://camarateresopolis.com.br/toto-online-assume-mandato-na-camara-de-teresopolis-em-sessao-com-criticas-a-enel-e-fiscalizacao-de-rodovias/"},
            "mandate_events":events,"dossiers":[dossier],"sessions":[session_projection(root,people)],"reported_votes":reported_votes_projection(root,people),"reported_attendance":reported_attendance_projection(root,people),"news_records":news_projection(root,people),"news_notes":notes,
            "geo":{"labels":labels,"rows":geo["csv"]["rows"],"blank":geo["csv"]["blank_bairro"],
                   "source":url(geo["catalog"],GEO),"resource":url(geo["csv"]["url"],GEO),"sha256":geo["csv"]["sha256"],
                   "cep_inconsistency":geo["csv"]["cep_localidade_inconsistency"],"scope":"Rótulos postais, não limites oficiais nem pedidos."},
            "annual_budget":budget_projection(root),"tce_payroll":tce_payroll_projection(root),"payroll":{"source":url(p["source"],FIN),"scope":p["scope"],"years":years},
            "gazette":validate_gazette(read(root,"site/data/doe-catalog.json"),read(root,"site/data/doe-triage-coverage.json"))}

