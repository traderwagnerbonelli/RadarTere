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
