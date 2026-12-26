# Estado em 16/12/2026 — prévia técnica

- Cadastro institucional: 21 registros exibidos; mudanças de mandato exigem histórico documental.
- Produção legislativa: amostra de notícia institucional, sem cobertura integral, votos nominais ou frequência validados.
- Diário Oficial: índice anual de 2025 e 2026 localizado; inventário piloto executado com sucesso: 185 entradas (106 de 2025, 79 de 2026), quatro PDFs com hash; rotina semanal configurada, ainda sem execução agendada comprovada. Não representa uma contagem de proposições.
- Folha: CSV oficial conciliado para 22 competências (2025 fevereiro–dezembro, 2026 janeiro–novembro); 462 registros exatos de VEREADOR; soma parcial de salário-base R$ 4.164.673,57. Não corresponde a despesa efetivamente paga. Janeiro/2025 não identificado; dezembro/2026 ainda não observado; identidade nominal 2025 pendente.
- Identidade: 231 registros de 2026 conciliados, 22 pessoas distintas ao longo de 11 meses. Não inferir mandato contínuo.
- Rotina mensal financeira ativa, próxima execução agendada ainda a confirmar.
- Divulgação: dados individuais e agregados financeiros novos ainda não incorporados à prévia; não divulgar como auditoria completa.
- Documentos: [financeiro](FINANCE_API_RESULTADO.md), [DOE](DIARIO_OFICIAL.md), [fontes](SOURCES.md), [minuta LAI](PEDIDO_LAI.md).

## Avanço adicional — 16/12/2026
- Diário Oficial: regra ampliada validada em 2 páginas candidatas dos oito PDFs de piloto.
- Legislação: primeiro dossiê contém minuta vinculada a PL-197-2025, dois nomes de autores e cinco grupos territoriais verificados no PDF; número deriva da notícia, minuta tem campo vazio. API WordPress retornou 41 publicações e dois PDFs, apenas um de teor de proposta.
- Geografia: 1.917 linhas e 97 rótulos do cadastro postal oficial de 2026; 7 de 13 rótulos contextuais conciliados; inconsistência dos campos CEP e LOCALIDADE, não usados. Entrada CSV pelo navegador interativo confirmada; runner GitHub recebe 403 mesmo pela interface pública. Automação geográfica não validada; último cadastro auditado preservado.
- [Dossiês](DOCUMENTOS_LEGISLATIVOS.md) e [referência geográfica](REFERENCIA_GEOGRAFICA.md).

## Avanço da prévia v0.8 — 16/12/2026
- Triagem do primeiro trimestre de 2025: 37 PDFs, 57 páginas, uma página candidata revisada. Pauta de 21/01/2025 com quatro proposições, três do Executivo e uma da Mesa Diretora, cruzada com notícia posterior de aprovação; três manifestações associadas a fichas, não como autorias, frequência ou votos. A triagem do restante do índice foi iniciada.
- Folha de 2025: CSV recuperado via interface pública, hash idêntico à exportação anterior. Todos os 231 registros de fevereiro a dezembro conciliados nominalmente, sem conflitos/ambiguidades; junto aos 231 conciliados em 2026, são 462 registros pessoa-competência, não pessoas distintas. Publicada somente a cobertura agregada. Auditoria de exercício e pagamento efetivo pendente; sem valores públicos.


## 16/12/2026 — v0.9

- Triagem automatizada integral do catálogo de 185 PDFs (229 páginas, três páginas candidatas, sem falhas), com manifesto verificável por edição. Não equivale à cobertura integral de atividades parlamentares.
- Oito referências numeradas de duas notícias da Câmara, isoladas da base primária; duas menções ao Alto sem contagem de pedidos.
- Revisão agregada financeira fora de `site/`: 22 competências coletadas, 462 registros, soma parcial em centavos; janeiro/2025 e dezembro/2026 sem referência identificada. Auditoria independente e publicação de valores seguem bloqueadas.

## 17/12/2026 — v0.10
- Dez referências numeradas em notícias (incluindo requerimento de apoio e projeto de 2024 lido em 2025); três referências sem número, separadas dos totais, incluindo sugestão na Beiralinha. Todas com fonte oficial.
- Monitor semanal de diferenças do catálogo oficial (novas entradas, removidas, URL alterada), com artefato para revisão. Não publica alterações automaticamente. Busca histórica de atos de subsídio em julho–outubro de 2024 em execução inicial; sem confirmação do ato aplicável.
- Prévia de teste público: não representa uma auditoria integral. Consultar [roteiro de homologação](HOMOLOGACAO.md).

- Balanço anual 2025: três anexos oficiais com exercício e entidade confirmados, despesas empenhadas, liquidadas e pagas apresentadas separadamente da folha; sem inferência de salário individual.

- [Primeiro monitor](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50124861231): 185 entradas inalteradas, uma nova, nenhuma removida ou com URL alterada. Pesquisa histórica inicial interrompida por ambiguidades do catálogo de 2024; adaptador agora preserva variantes na janela pesquisada. Nova execução necessária.

- Hashes de três PDFs do balanço recuperados com sucesso e vinculados à prévia. Monitor confirmou edição 78/2026 (16/12), ainda pendente de incorporação ao catálogo revisado.

## 17/12/2026 — v0.11
- Pesquisa histórica jul–out/2024: [execução 50125271901](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50125271901), 28/28 PDFs lidos, nenhuma página candidata; nenhum resultado comprova ausência ou valor de subsídio. A folha individual permanece bloqueada.
- Catálogo DOE: atualização incremental automática de metadados e hashes, teste e versionamento, com bloqueio de alteração/remoção e falha. Novos textos não são classificados automaticamente como atividades. Primeira execução de atualização e publicação em validação.

- Nove referências da notícia institucional de 06/10/2026 incorporadas em seção sem número; cinco localidades mencionadas; não representam pedidos formalizados nem fatos confirmados independentemente.
- Primeira execução incremental 50140211678 leu a nova edição 78 e produziu 186 metadados/230 páginas localmente; teste antigo com total fixo bloqueou o commit e publicação. Corrigida a asserção para admitir apenas expansão consistente, com preservação do acervo histórico. Nova tentativa.


- [Atualização incremental 50140568616](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50140568616) aprovada: 95 testes, commit automatizado de dois arquivos e publicação confirmada; 186 entradas (106 de 2025, 80 de 2026), 230 páginas, três páginas candidatas históricas. A rotina não verifica novamente bytes de edições antigas na mesma URL.
- [Monitor de notícias 50140946227](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50140946227) consultou 41 publicações pela API oficial; 26 com sinais e 21 URLs sem referências na coleção. Não é API de proposições. [Prévia 50140946441](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50140946441): 98 testes e publicação bem-sucedida. Horários configurados: DOE segunda 04h30, notícias quinta 05h (Brasília); primeira execução agendada ainda não observada.
- Revisão de mais três notícias: 11 referências numeradas e 22 sem número, total da coleção contextual. Cinco referências a Água Quente em uma mesma sessão, com apenas um requerimento aprovado relatado. Não contam como cinco requerimentos. O histórico do PL-022/2026 teve nova notícia de aprovação em 24/03/2026; registro inicial de apresentação mantido, sem duplicar a proposição. Documentação primária continua pendente.

## 17/12/2026 — Histórico de tramitação noticiada
- PL-022/2026: apresentação em 03/03 e aprovação relatada em 24/03 pela [Câmara](https://camarateresopolis.com.br/camara-de-teresopolis-recebe-mobilizacao-do-crefito-e-vereador-pede-apoio-formal-a-valorizacao-de-fisioterapeutas-e-terapeutas-ocupacionais/); uma identificação e duas etapas, não dois projetos. Não há comprovação de sanção, vigência ou votação nominal.
- PLC-018/2025: aprovação relatada na sessão de 24/06/2025, [notícia oficial](https://camarateresopolis.com.br/camara-de-teresopolis-aprova-emprestimo-para-quitacao-de-precatorios-e-alivio-fiscal/), autoria do Executivo segundo a fonte. A autorização relatada não comprova contratação ou execução do empréstimo.
- Coleção: 12 identificações numeradas e 13 etapas noticiadas, 22 referências sem número. O monitor considera também fontes posteriores, sem duplicar a identificação. O portal de atos municipais não carregou na tentativa desta sessão; documentação primária pendente.

## 17/12/2026 — auditoria cruzada TCE-RJ
[Execução 50204860559](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50204860559) bem-sucedida. Fonte SIGFIS agregada: 22 competências da Câmara identificadas (12 em 2025 e 10 em 2026); 21 competências em comum com CSV, 20 coincidentes e uma divergente (agosto/2025). Janeiro/2025 apenas TCE, novembro/2026 apenas CSV, dezembro/2026 nenhuma. Matriz pública de cobertura sem valores; não comprova equivalência de rubricas ou pagamento nem resolve exercício nominal.

## Monitoramento mensal do TCE-RJ — 17/12/2026
Conferência programada para dia 23 às 04h de Brasília (7h UTC), após a coleta SIP do dia 20. O monitor consulta exercícios iniciados da legislatura 2025–2028 (em janeiro, até o último exercício encerrado), compara cada agregado com a última referência revisada e classifica competências novas, não retornadas, alteradas e inalteradas. Mudança de hash sem alteração nos agregados é registrada separadamente; não implica mudança financeira. Compara somente com o CSV revisado disponível no repositório, não com o último artefato automático não revisado. Exercícios sem CSV revisado são marcados como tais. Artefato agregado, sem dados nominais; permissão somente leitura, sem publicar ou alterar a base. A primeira execução em horário agendado ainda precisa ser observada.

### Integração do ciclo mensal SIP + TCE
O ciclo do dia 20 passa a cruzar o diagnóstico anual SIP recém-coletado com a consulta TCE do mesmo exercício. Valida origem, hash, competências, soma e estado de revisão do diagnóstico SIP, sem importar linhas pessoais. Em janeiro consulta o ano anterior; no restante do ano o exercício atual, limitado à legislatura 2025–2028. O ciclo TCE do dia 23 permanece independente e confronta a última referência revisada; ambos preservam a prévia. Se uma fonte falhar, não se produz conferência de sucesso. Nenhum artefato implica equivalência contábil ou publicação. O teste real do monitor TCE 50205899418 confirmou 22 agregados inalterados, embora os dois hashes tenham mudado; nova execução conjunta em validação.

## 17/12/2026 — dezembro de 2026 localizado
[Execução conjunta 50206151565](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/50206151565) bem-sucedida; CSV 27.011 bytes, 253 linhas de grade, 252 registros mensais de cargo exato VEREADOR, 12 competências de 2026, todos conciliados nominalmente, sem ambiguidades ou conflito de matrícula; SHA-256 f1ce8722f6f385ebbc2c3204a711754b509edb8b54b75f1d61674c8500df4c43. Dezembro contém 21 registros e R$ 189.399,00 de salário-base agregado. Soma parcial dos 23 meses de CSV de 2025–2026: R$ 4.354.072,57; não é pagamento efetivo nem total da legislatura. Janeiro/2025 continua sem folha nominal. A consulta TCE do ciclo encontrou 10 coincidências e duas competências somente CSV (novembro e dezembro de 2026), sem divergência em 2026. Preservada referência TCE revisada anterior; matriz atualizada com a cobertura de dezembro e comprovação conjunta. Não liberar valores individuais.

## 26/12/2026 — verificação de rotinas agendadas e bloqueio de produção
- [Monitor legislativo de 24/12](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/51561002271): 41 publicações, 17 identificadores candidatos, 23 pares fonte/ID, zero novos IDs ou pares pendentes. Confirma apenas a cobertura da API institucional, não a cobertura integral de proposições ou votos.
- [Inventário de notícias de 24/12](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/51548696555): 26 publicações com sinais, 14 sem referência reconhecida naquela coleção. Identificada duplicidade da fila para fontes já vinculadas a sessão, dossiê ou mandato; unificada a identificação de matérias e cruzadas as coleções revisadas. Reconhecimento de uma referência não comprova a revisão integral da notícia.
- [Conferência TCE de 23/12](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/51280968060) falhou por timeout TLS, sem alteração de dados. Ajuste limitado a uma nova tentativa em timeout, nunca em bloqueio HTTP ou dado inválido.
- Produção permanece bloqueada: acervo estruturado de proposições, atas/presença, votação nominal completa, conciliação de exercício dos mandatos e remuneração individual ainda não confirmados. A prévia revisada não é uma versão de produção. A minuta de solicitação de registros públicos continua não enviada.

Resultados da atualização: [inventário 51947928843](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/51947928843) concluiu 41 publicações/26 sinais/8 fontes sem referência revisada, sem publicar novos indicadores. [Prévia 51947928837](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/51947928837) concluída com 134 testes. [TCE 51947928831](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/51947928831) aprovou 12 testes, mas voltou a falhar em timeout TLS após uma tentativa adicional; nenhuma atualização financeira. [Minuta consolidada de protocolo](PEDIDO_LAI_PROTOCOLO.md) pronta, não enviada.


## 26/12/2026 — envio do pedido e preparação da entrada legislativa
- Solicitação LAI encaminhada por e-mail institucional; confirmação de recebimento e protocolo formal ainda pendentes. [Registro](PEDIDO_LAI_PROTOCOLO.md).
- Criado validador estrutural de pacote normalizado, com 14 testes sintéticos locais, para proposições, sessões, presença e voto nominal explícito, com referência documental e SHA-256. Não prova autenticidade ou cobertura, não publica dados e ainda depende do formato oficial real. [Procedimento](ENTRADA_LEGISLATIVA.md).

## 26/12/2026 — triagem das oito fontes restantes do monitor
- [Validação CI 51954396970](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/51954396970) concluiu com sucesso após a entrada legislativa em quarentena.
- [Inventário oficial monitorado](https://github.com/traderwagnerbonelli/RadarTere/actions/runs/51947928843): oito notícias sem vínculo reconhecido. Revisadas as evidências relevantes, não a íntegra de atas ou vídeos. [Triagem](TRIAGEM_NOTICIAS_2026-12-26.md).
- [Notícia de 13/12/2025](https://camarateresopolis.com.br/plenario-da-camara-reprova-as-contas-do-governo-municipal-de-2023-seguindo-parecer-do-tribunal-de-contas-do-estado/) informa ausência de Márcia Valentim na votação de 11/12/2025. Justificativa não informada; não foi atribuída falta injustificada ou voto aos demais. Registro individual separado e popup no card, sem calcular frequência. Validação remota da nova projeção em andamento.
