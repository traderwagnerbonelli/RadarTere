# Homologação técnica — Radar Terê

[Prévia](https://traderwagnerbonelli.github.io/RadarTere/). Iniciativa independente, não um portal oficial da Câmara.

| Verificar | Critério |
|---|---|
| Cadastro e ficha | Abrir perfil institucional; conferir nome, foto, partido, fonte e histórico datado. |
| Proposições | Buscar 197, 001, 022, Amanda e Alto; conferir origem e diferença entre minuta, pauta e notícia. No PL-022/2026, conferir duas etapas com fontes individuais e uma única identificação numérica. |
| Bairros | Buscar Alto e Beiralinha; distinguir menção, sugestão e pedido formal. Sem ranking não validado. |
| DOE | Filtrar por ano, mês, número e tipo; abrir PDF, hash e execução de coleta. |
| Financeiro | Conferir calendário 2025/2026, significado de competência ausente e acesso ao portal oficial. Conferir despesas empenhadas, pagas e pessoal/encargos nos Anexos 02, 11 e 12. Não interpretar despesas institucionais como remuneração parlamentar. |
| Correções | Registrar URL, identificador e inconsistência em [Issues](https://github.com/traderwagnerbonelli/RadarTere/issues); não anexar identificadores privados. |
| Responsividade | Testar celular, teclado, contraste e navegação; comunicar falhas. |

## Pendências que impedem declarar cobertura integral
- Base estruturada de proposições, atas, votos e históricos de exercício, por fonte oficial; coletor ainda não validado.
- Auditoria independente de folha, janeiro/2025 e dezembro/2026, distinção entre salário-base e pagamento.
- Contagem de pedidos distintos por bairro e critérios de recorrência.
- Execuções periódicas: confirmar publicação incremental de metadados DOE e coleta de folha; publicação automática de fatos legislativos não liberada.
- Licença de código e direitos de arquivos de terceiros antes de distribuição formal como software livre.

## Operação
A prévia é construída e publicada por GitHub Actions após testes. A execução de monitoramento gera artefatos; a rotina incremental publica apenas novas entradas do catálogo DOE após validação técnica. Fatos legislativos e valores da folha exigem revisão. Em falha, preservar a versão anterior. O README contém referências e instruções para replicação. O pedido LAI está preparado e não foi submetido.

## Monitoramento mensal do TCE-RJ — 17/12/2026
Conferência programada para dia 23 às 04h de Brasília (7h UTC), após a coleta SIP do dia 20. O monitor consulta exercícios iniciados da legislatura 2025–2028 (em janeiro, até o último exercício encerrado), compara cada agregado com a última referência revisada e classifica competências novas, não retornadas, alteradas e inalteradas. Mudança de hash sem alteração nos agregados é registrada separadamente; não implica mudança financeira. Compara somente com o CSV revisado disponível no repositório, não com o último artefato automático não revisado. Exercícios sem CSV revisado são marcados como tais. Artefato agregado, sem dados nominais; permissão somente leitura, sem publicar ou alterar a base. A primeira execução em horário agendado ainda precisa ser observada.
