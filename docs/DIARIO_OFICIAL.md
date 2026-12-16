# Inventário do Diário Oficial — 16/12/2026

A página de [transparência](https://camarateresopolis.com.br/transparencia/) remete ao Diário Oficial;
também existe um [índice anual oficial](https://camarateresopolis.com.br/diario-oficial/) com páginas
[2025](https://camarateresopolis.com.br/diario-oficial-2025/) e
[2026](https://camarateresopolis.com.br/diario-oficial-2026/), que listam títulos, datas, tipos e PDFs.

Exemplos verificados por leitura web:
- [Edição 101 de 16/12/2025](https://camarateresopolis.com.br/wp-content/uploads/2025/12/DOE_101.-ASSINADO.pdf): 2 páginas.
- [Edição 77 de 08/12/2026](https://camarateresopolis.com.br/wp-content/uploads/2026/12/DOE_077.ASSINADO.pdf): 1 página.

O índice preserva edições regulares e extraordinárias separadamente, mesmo com número igual.
O novo coletor registra URL, data declarada pelo índice, tipo, número e SHA-256 da página;
para duas edições de cada ano, consulta PDF direto, verifica assinatura de formato %PDF e calcula SHA-256.
Não comprova assinatura digital, integridade jurídica, completude do acervo nem conteúdo legislativo.
Dados de pessoal eventualmente presentes nos documentos não são copiados nem republicados.
O artefato do GitHub contém só metadados e links, sem os documentos brutos. O piloto precisa ser
confirmado pela execução real. Não há publicação no site.

Próximas etapas: identificar documentos de sessões e proposições que estejam efetivamente no acervo,
extrair referências com página e hash, submeter a revisão humana; caso faltantes, usar o e-SIC.
Não contar edições, portarias administrativas, notícias ou assinaturas como produtividade de vereadores.

## Primeiro processamento efetivo — 16/12/2026

[Execução 49818991862](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49818991862) concluída com sucesso; 55 testes passaram. O inventário de metadados foi salvo no [artefato de auditoria](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49818991862/artifacts/17008608829) (retenção 90 dias).

| Ano | Entradas no índice | PDFs amostrados |
|---|---:|---:|
| 2025 | 106 | 2 |
| 2026 | 79 | 2 |
| Total | 185 | 4 |

| Edição | Bytes | SHA-256 |
|---|---:|---|
| 101/2025 | 2836337 | f83cda13fb609e9350839ec699f3457a85650af04dc52d1912c99d6f13f0ab20 |
| 100/2025 | 1613921 | 60088808787e62e03cd74a4c8bd1c3589e1a2bd60d7192a2622b1391a0422aec |
| 77/2026 | 2222138 | 9a982b2b5a0cd85a758d82bdb14ea46805857252c0b6ea3f609a214cf9620470 |
| 76/2026 | 2712654 | 84e6bb7c1eb8967f15f23396e7b36707ebc75c2d2b49bf31e3827222753de0da |

O número de entradas não equivale a total de edições efetivamente publicadas, documentos de sessão, proposições ou atividades. Somente 4 PDFs foram baixados no piloto. A atualização semanal do inventário está configurada para segunda-feira às 03h35 de Brasília, horário escolhido para o projeto. Primeira execução agendada ainda não comprovada; o workflow deriva os anos da legislatura até o ano corrente (limitado a 2028).

## Evidência primária de alteração de mandato

- [DOE 65 regular, 08/08/2025, p. 1](https://camarateresopolis.com.br/wp-content/uploads/2025/08/DOE_65-ASSINADO.pdf): Portaria 197/2025, processo 0575/2025, licença de Erika Maria Rebello Marra com efeitos em 07/08/2025.
- [DOE 65 extraordinário, 08/08/2025, p. 1](https://camarateresopolis.com.br/wp-content/uploads/2025/08/DOE_65.-EXTRAORDINARIA-ASSINADO.pdf): Edital de Convocação 001/2025, mesmo processo, convocação temporária do suplente Anderson dos Santos Aguiar Faria (Totó Online, nome conciliado com o TSE).
- [Notícia da Câmara de 13/08/2025](https://camarateresopolis.com.br/toto-online-assume-mandato-na-camara-de-teresopolis-em-sessao-com-criticas-a-enel-e-fiscalizacao-de-rodovias/): posse ocorrida em 12/08/2025, distinguindo convocação e exercício.
- [Notícia da Câmara de 15/04/2026](https://camarateresopolis.com.br/camara-de-teresopolis-reinaugura-mulheres-no-poder-municipal-e-homenageia-mulheres-que-fizeram-historia-na-politica-do-municipio/): indica licença ainda na cerimônia de 14/04/2026. O término da licença não está determinado.

Registrado em data/mandate-evidence.json, fora do site público. Esses fatos não estabelecem salários, frequência ou períodos posteriores.

## Triagem documental piloto

Novo workflow visita exclusivamente edições do índice oficial em janelas de 08–15/08/2025 e 04–12/03/2026, baixa até 16 PDFs, calcula hashes e usa pdftotext para localizar páginas com termos relacionados a proposições, votações e mandatos. Não exporta texto integral, nomes ou identificadores internos. Ocorrências são pistas para revisão, não fatos ou estatísticas; ausência de termos não comprova ausência de documentos. Sem OCR. [Execução real inicial 49819453922](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49819453922) concluída com sucesso: 60 testes, 8 PDFs, 9 páginas com texto extraído, uma página sinalizada. [Artefato de auditoria](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49819453922/artifacts/17010391907). A Portaria 197/2025 foi localizada manualmente, mas a primeira regra automatizada não sinalizou sua formulação formal. Ampliada a expressão e criado teste específico; a nova regra ainda precisa de execução real. Uma página sinalizada não equivale a uma proposição ou único ato. As oito edições não permitem concluir que os demais documentos do período não existam.

## Revalidação de triagem
[Execução 49819940361](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49819940361) concluída: 61 testes, oito arquivos, nove páginas com texto extraído, duas páginas sinalizadas (regular e extraordinária de 08/08/2025). Confirma funcionamento da regra ampliada naquele exemplo, não sensibilidade de busca para outros atos. [Artefato](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49819940361/artifacts/17009993171).

## Triagem por períodos — 16/12/2026
A rotina passou a aceitar intervalos de datas da legislatura, em execução sequencial com pausa de três segundos entre documentos, até 200 entradas por execução. O disparo inicial cobre janeiro a março de 2025; outros intervalos podem ser executados pelo mesmo workflow. Registra índice e hashes, páginas candidatas e páginas sem texto, além de falhas e entradas não tentadas; interrompe a coleta após bloqueio HTTP ou três falhas consecutivas, sem repetir requisições. O artefato de auditoria é salvo também em falha parcial. Não há OCR, classificação automática de atos, inferência de mandato ou publicação automática. O resultado da primeira execução ampliada permanece pendente.

## Catálogo público de edições — prévia v0.7
O arquivo `site/data/doe-catalog.json` é a projeção de metadados do artefato oficial de inventário GitHub 17008608829 (SHA-256 do ZIP `464c8a97162eccfc2337a59fb785d44b4edb6c6803e68c7af2b076c9ffbe0fbc`, conferido). O catálogo preserva 185 URLs PDF distintas: 101 regulares e 5 extraordinárias de 2025; 77 regulares e 2 extraordinárias de 2026. O novo módulo `collector/doe_catalog.py` valida URL, tipo, data, contagem e duplicidade antes de gerar a projeção, sem copiar textos. A página `diario.html` filtra metadados por ano, mês, tipo e número; não pesquisa conteúdo, não comprova integridade de todos os PDFs e não atualiza automaticamente sem revisão. A rotina de triagem é separada e seus candidatos não são divulgados como fatos.
