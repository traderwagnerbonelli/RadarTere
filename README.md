# Radar Terê
Transparência cidadã independente em Teresópolis-RJ, legislatura 2025–2028.

## Inspiração e diferenças
Inspirado no [Radar PTlândia](https://radarptlandia.org/), de Gabriel Damasceno, e no seu tutorial de novembro de 2026. O original declara coleta automática do sistema da Câmara de Hortolândia, com busca de bairro, recorrência de pedidos, classificação de proposições, presença, votos e fichas individuais. Radar Terê busca equivalência funcional, não uma cópia da marca.
Em Teresópolis, ainda não foi confirmado um sistema legislativo estruturado equivalente. A prévia usa cadastro HTML e amostra manual de notícias institucionais, sem pretensão de completude. Diário Oficial, normas, portal contábil e LAI são fontes complementares. O arquivo oficial anual do DOE está identificado; existe coletor de inventário validado em 185 entradas. Nenhuma API legislativa validada. Não há contagens completas de produtividade, presença ou votos nominais verificadas. Um voto contrário individual explicitamente noticiado pela Câmara foi vinculado à pauta oficial de 21/01/2025, sem inferir os demais votos. O monitor da API institucional realiza triagem periódica, não publicação automática de votos.

## Documentação
- [Fontes](docs/SOURCES.md)
- [Portal financeiro e folha de pagamento](docs/FINANCEIRO.md)
- [Perfis atuais e limites dos retratos](docs/PERFIS_ATUAIS.md)
- [APIs e tentativas](docs/APIS.md)
- [Metodologia](docs/METHODOLOGY.md)
- [Inventário do Diário Oficial](docs/DIARIO_OFICIAL.md)
- [Dossiês de documentos legislativos](docs/DOCUMENTOS_LEGISLATIVOS.md)
- [Referência geográfica e limitações](docs/REFERENCIA_GEOGRAFICA.md)
- [Resultados da investigação financeira](docs/FINANCE_API_RESULTADO.md)
- [Auditoria e correções](docs/AUDITORIA.md)
- [Replicação em outras cidades](docs/REPLICACAO.md)
- [Pedido LAI enviado — protocolo pendente](docs/PEDIDO_LAI_PROTOCOLO.md)
- [Entrada de arquivos legislativos em quarentena](docs/ENTRADA_LEGISLATIVA.md)
- [Estado](docs/STATUS.md)
- [Roteiro de homologação](docs/HOMOLOGACAO.md)

## Execução
`python -m http.server 8000 --directory site`
`python -m unittest discover -s tests -v`
`python collector/probe.py` (sondagem, não publicação).
A prévia usa GitHub Pages; CI valida os arquivos antes do deploy. Existe workflow mensal de diagnóstico da folha, agendado para dia 20; não publica valores individuais. Um workflow semanal inventaria o Diário Oficial, também sem publicação automática. A coleta legislativa integral ainda não está implementada.
Código publicamente visível; licença de código aberto formal ainda pendente. Fotografias e documentos de terceiros não estão automaticamente licenciados pelo projeto.

O monitor semanal de diferenças do Diário Oficial registra novas entradas, remoções e alterações de URL comparadas ao catálogo revisado. Artefatos não são fatos publicados; revisão exigida. Busca histórica de atos de subsídio separada do acervo da legislatura.

Atualização incremental DOE: agendamento semanal na rotina de publicação, metadados e hashes apenas. O coletor identifica inclusões em índices oficiais; exige texto extraído de PDFs e bloqueia divergências. CI testa antes de persistir e publicar catálogo. Não publica proposições nem valores do coletor financeiro. Consulte [metodologia](docs/DIARIO_OFICIAL.md).

O monitor legislativo de notícias compara identificadores explícitos de matérias com as referências já revisadas. Exporta CSV de candidatos com URL e hashes, além do JSON de auditoria. Os identificadores candidatos não significam novos atos, nem são publicados automaticamente. A base oficial integral continua não localizada.
