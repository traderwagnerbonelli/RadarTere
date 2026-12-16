# APIs e fontes — 13/12/2026
Nenhuma API de dados legislativos está validada ou em uso nesta versão.
- https://camarateresopolis.com.br/wp-json/wp/v2/posts?per_page=1 — candidato WordPress REST, tentativa de abertura sem sucesso em 13/12/2026.
- https://camarateresopolis.com.br/wp-json/wp/v2/pages?slug=vereadores-2025-2028 — candidato WordPress REST, tentativa sem sucesso na mesma data.
- https://camarateresopolis.com.br/vereadores-2025-2028/ — HTML consultado via leitura web; nomes e partidos verificáveis; URLs individuais de fotos não expostas na representação textual.
- https://camarateresopolis.com.br/Categoria/sessoes/ — notícias HTML; cobertura parcial.
- https://doe.camarateresopolis.com.br/ — Diário Oficial, extração pendente.
- https://contabilidadeteresopolis.oppcloud.com.br/ — portal contábil, API não identificada.
- https://atos.teresopolis.rj.gov.br/ — normas, extração pendente.
- https://falabr.cgu.gov.br/ — canal para pedidos de informação, sem integração automatizada.
O acesso direto via curl falhou por resolução DNS no ambiente de execução; isso não comprova indisponibilidade pública. Não confundir a API GitHub de desenvolvimento com API de dados da Câmara.

## Atualização — 16/12/2026
O índice REST WordPress https://camarateresopolis.com.br/wp-json/ respondeu JSON em leitura web; endpoints de posts e categorias não retornaram conteúdo verificável nessa mesma leitura. Ainda não há API legislativa validada; WordPress não é sistema de tramitação. O link de Diário Oficial alternativo está disponível no próprio site: https://camarateresopolis.com.br/diario-oficial/. Ver [inventário](DIARIO_OFICIAL.md). A API financeira JSON foi mapeada mas folha retornou vazia; exportação CSV oficial funcionou por interface pública, conforme [relatório](FINANCE_API_RESULTADO.md).

## Verificação adicional — 16/12/2026
WordPress API confirmou 41 publicações na nova execução 49828148927 e dois anexos PDF. Ver [dossiê legislativo](DOCUMENTOS_LEGISLATIVOS.md). Não é API legislativa. CKAN da Prefeitura: catálogo e recurso geográfico confirmados em interface pública; consulta direta recebeu 403, download normal do CSV pelo navegador funcionou. A API CKAN específica de metadados não está validada. Ver [referência geográfica](REFERENCIA_GEOGRAFICA.md).
