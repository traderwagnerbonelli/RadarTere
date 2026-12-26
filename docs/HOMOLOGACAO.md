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
A prévia é construída e publicada por GitHub Actions após testes. A execução de monitoramento gera artefatos; a rotina incremental publica apenas novas entradas do catálogo DOE após validação técnica. Fatos legislativos e valores da folha exigem revisão. Em falha, preservar a versão anterior. O README contém referências e instruções para replicação. O pedido foi encaminhado por e-mail institucional em 26/12/2026; confirmação de recebimento e protocolo formal ainda pendentes. Ver [registro](PEDIDO_LAI_PROTOCOLO.md).

## Monitoramento mensal do TCE-RJ — 17/12/2026
Conferência programada para dia 23 às 04h de Brasília (7h UTC), após a coleta SIP do dia 20. O monitor consulta exercícios iniciados da legislatura 2025–2028 (em janeiro, até o último exercício encerrado), compara cada agregado com a última referência revisada e classifica competências novas, não retornadas, alteradas e inalteradas. Mudança de hash sem alteração nos agregados é registrada separadamente; não implica mudança financeira. Compara somente com o CSV revisado disponível no repositório, não com o último artefato automático não revisado. Exercícios sem CSV revisado são marcados como tais. Artefato agregado, sem dados nominais; permissão somente leitura, sem publicar ou alterar a base. A primeira execução em horário agendado ainda precisa ser observada.

## 17/12/2026 — dezembro de 2026 localizado
[Execução conjunta 50206151565](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50206151565) bem-sucedida; CSV 27.011 bytes, 253 linhas de grade, 252 registros mensais de cargo exato VEREADOR, 12 competências de 2026, todos conciliados nominalmente, sem ambiguidades ou conflito de matrícula; SHA-256 f1ce8722f6f385ebbc2c3204a711754b509edb8b54b75f1d61674c8500df4c43. Dezembro contém 21 registros e R$ 189.399,00 de salário-base agregado. Soma parcial dos 23 meses de CSV de 2025–2026: R$ 4.354.072,57; não é pagamento efetivo nem total da legislatura. Janeiro/2025 continua sem folha nominal. A consulta TCE do ciclo encontrou 10 coincidências e duas competências somente CSV (novembro e dezembro de 2026), sem divergência em 2026. Preservada referência TCE revisada anterior; matriz atualizada com a cobertura de dezembro e comprovação conjunta. Não liberar valores individuais.

## 17/12/2026 — Registros detalhados nos cards
A interface usa filtros por assunto, tipo de evidência e texto. Cada linha mantém a data, o número quando conhecido, o vínculo parlamentar e o link da notícia, minuta ou pauta oficial (não inventa permalink de processo). Assuntos são etiquetas editoriais do Radar, não classificações oficiais. Contagens são de registros da amostra, não de indicações protocoladas, obras ou produtividade; etapas da mesma referência numerada não são duplicadas.
Foram revisadas nove referências adicionais sem número nas notícias oficiais de [03/03/2026](https://camarateresopolis.com.br/camara-de-teresopolis-aprova-reajuste-salarial-dos-servidores-e-debate-educacao-saude-e-obras/) e [28/04/2026](https://camarateresopolis.com.br/camara-aprova-por-unanimidade-revogacao-da-lei-dos-20-andares-e-celebra-chegada-da-radioterapia-a-teresopolis/). Testar André do Gás → Referências nos bairros → Vias e trânsito; buscar Pimenteiras; a notícia deve identificar André e Paulinho, sem converter a cobrança conjunta em dois protocolos. Testar Hygor Faraco → Projetos numerados: PL-022-2026 aparece uma vez, com duas notícias.

## 21/12/2026 — votação eleitoral oficial e rotinas agendadas
[Auditoria TSE 50901482699](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50901482699): arquivo oficial de votação nominal município/zona de 2024, 48.273.771 bytes, SHA-256 46b12e024d821468ef319774d433175d41698108d978d0c86e6844450feee559. Filtro exato ano, UF, município (59153), cargo e turno; 738 pares candidato/zona, 22 perfis conciliados por nome civil e de urna previamente auditados; todos nas zonas 38 e 195. Exibir somente identificador interno, total de votos recebidos e zonas; não publicar nomes civis nem confundir a votação eleitoral com plenário. Testar André do Gás (1.500 votos) e ficha histórica Totó Online (780 votos), fontes e hash.
[Rotina mensal SIP 50593068824](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50593068824): executada em 20/12, CSV 2026 reproduzido com hash idêntico, 252 registros, 12 competências e 10 coincidências numéricas com SIGFIS; novembro e dezembro somente CSV. Mantido bloqueio de pagamento individual. [Atualização DOE 50761825935](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50761825935): 187 entradas (106 de 2025, 81 de 2026), inclusão de edição 79 de 17/12 com publicação automática.

## 21/12/2026 — comparação por finalidade
Painel geral e linhas individuais de cinco categorias editoriais (melhorias e serviços, fiscalização, homenagens, propostas de lei, outras). Apenas atos expressamente identificados em evidência revisada;  número oficial quando informado, atos noticiados sem número à parte na explicação. Manifestações e sugestões não contam. Identificações únicas no total geral; autoria conjunta aparece em cada perfil sem multiplicar o total geral. Não calcular proporções da legislatura até obter cobertura oficial completa. Três votos de congratulações de Dr. Raimundo Amorim em 20/02/2025 constam de [notícia oficial](https://camarateresopolis.com.br/camara-de-teresopolis-estabelece-comissoes-e-homenageia-personalidades/); números não informados. Os 54 e 85 agraciados de cerimônias oficiais de abril e julho de 2025 são contexto, não contagem de proposições. Testar Homenagens → Ver todas → Parabéns e congratulações; testar o mesmo filtro no card do Dr. Raimundo Amorim. A fonte de notícia não equivale à íntegra da proposição. A comparação é da amostra, não uma avaliação de eficiência.

## Ampliação de evidências — sessões de 15/05 e 07/08/2025
Revisadas 13 referências adicionais, 11 atos classificados e duas manifestações territoriais. [Notícia de 15/05](https://camarateresopolis.com.br/sessao-da-camara-destaca-projetos-sociais-infraestrutura-e-combate-a-violencia-infantil/) identifica requerimento conjunto RJ-130 (Rangel, Vitinho), projeto Sala Laranja (Calé, Márcia, Cacau) e autoria indicada de sete PLs em pauta para 20/05. [Notícia publicada em 21/05](https://camarateresopolis.com.br/camara-de-teresopolis-aprova-projetos-nas-areas-de-saude-educacao-e-inclusao-social/) registra primeira votação favorável desses sete temas; vínculo por objeto, sem número, não comprova aprovação final, sanção ou vigência. Um projeto de data comemorativa (Teatro) é classificado em homenagens; hipismo no calendário e patrimônio cultural em legislação. [Notícia de 07/08](https://camarateresopolis.com.br/camara-de-teresopolis-destaca-agosto-lilas-e-avanca-em-projetos-para-mulheres-esporte-e-infraestrutura/) atribui dois requerimentos aprovados a Erika Marra e Dr. Amorim; classificados em outras proposições institucionais. Não atribuir moção de iluminação a Paulinho sem fonte de autoria. Cobranças de Cacau em Vivendas Três Marias e Pimentel não entram na contagem de atos por finalidade. Total: 30 atos identificados (9 numerados, 21 sem número), nunca total da legislatura. Testar o filtro de bairro Motas e o popup de homenagens da Erika com links às duas notícias.

## 21/12/2026 — metodologia e votos individuais noticiados

A notícia institucional de 21/01/2025 identifica Marcos Rangel como o voto contrário ao PR 001/2025 (alteração do art. 151 do Regimento Interno). O placar coletivo não identifica nominalmente os votos favoráveis. A pauta do DOE 07, p. 1, identifica a matéria; não é ata nominal. Registro em data/reported-votes.json, projetado separadamente e limitado ao fato explicitamente informado. Testar card Rangel → Ver quando não votou sim → fonte oficial; filtros Sim e Abstenção não devem sugerir zero. Rodapé apresenta critérios e fontes. Novo monitor de sinais textuais da API institucional duas vezes por semana, sem publicar automaticamente candidatos, com hashes e teste de presença do trecho explícito. Ainda é necessária base de atas e votação nominal por matéria.


## Entrada de dados — 26/12/2026
[Validador de quarentena](ENTRADA_LEGISLATIVA.md): 14 testes locais sintéticos aprovados. Não equivale a validação de uma base oficial real. Projeção pública ainda bloqueada.
