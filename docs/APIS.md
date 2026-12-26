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

## Atualização — 21/12/2026: cobertura real das fontes

| Fonte pública | O que foi comprovado | Limite |
|---|---|---|
| API institucional WordPress da Câmara | 41 publicações retornadas; monitor de notícias realizou triagem de cinco publicações e reconfirmou o trecho explícito de Rangel ([execução 50938628194](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50938628194)) | Não é registro integral de proposições, presença ou votos nominais. |
| Diário Oficial | Índices anuais, catálogo e PDFs oficiais; monitor incremental de metadados | Não representa necessariamente todas as matérias ou sessões. |
| Folha de pagamento | Exportação CSV oficial de 23 competências (fev/2025–dez/2026), 483 registros mensais, conforme auditorias | Janeiro/2025 pendente, natureza contábil e exercício do mandato exigem conciliação; consulta JSON não forneceu a folha. |
| Dados abertos TSE | Arquivo público oficial de resultados eleitorais de 2024, conciliado com os perfis | São votos recebidos nas eleições, não votos em plenário. |
| Proposições, presença, resultados nominais de plenário | Amostra de notícias e documentos publicados, com links | Não foi localizada base pública integral reutilizável; não presumir ausência nem totais. |

A Câmara disponibiliza [transparência/e-SIC](https://camarateresopolis.com.br/transparencia/) e [Diário Oficial](https://camarateresopolis.com.br/diario-oficial/). Dá-se preferência à obtenção de conjuntos de dados públicos publicados regularmente, em formato reutilizável, por meio de solicitação oficial quando ainda não publicados. A biblioteca legislativa antiga contém ressalva expressa de que suas transcrições não equivalem a documento oficial; tratá-la apenas como referência de localização de normas e conferir a publicação oficial. Ver [minuta LAI](PEDIDO_LAI.md). Não há autorização de acesso a sistemas internos, nem necessidade desse acesso para o projeto.


## 26/12/2026 — consulta ao catálogo institucional Interlegis
O [cadastro do Senado/Interlegis](https://www12.senado.leg.br/interlegis/orgaosatendidos?p=6&servico=LEGBR&tipocasa=CM&uf=RJ) identifica a Câmara Municipal de Teresópolis, convênio Projeto Interlegis 33024 e ACT 2025/0071 vigente de 17/03/2025 a 17/03/2030. Na tabela de serviços consultada constam domínio .LEG.br (verificação em 25/12/2026: funcionando) e E-mail Legislativo. Não consta SAPL nessa tabela. Isso não prova inexistência de sistema legislativo próprio, nem autoriza inferir uma API SAPL. A solicitação LAI já pede catálogo/API/exportação pública; aguardar indicação oficial. [Entrada em quarentena](ENTRADA_LEGISLATIVA.md).
