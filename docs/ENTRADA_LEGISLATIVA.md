# Entrada legislativa em quarentena — 26/12/2026

Pedido de dados oficiais enviado ao protocolo da Câmara. Não há ainda resposta/protocolo formal confirmado. Esta ferramenta não é API municipal, nem extrator de dados oficiais; prepara a validação quando houver exportação ou documentação recebida.

1. Receber o arquivo original pelo órgão, conservar localmente em pasta privada e confirmar sua procedência (URL oficial, resposta autenticada ou protocolo). Não publicar anexos brutos nem identificadores pessoais desnecessários.
2. Mapear os campos reais para o formato interno JSON abaixo, sem inventar IDs, autoria, datas, etapas ou registros. O adaptador de CSV/XLSX/JSON do órgão só pode ser implementado após conhecer o arquivo real.
3. Executar o validador em quarentena. O formato normalizado deve conter `schema_version: 1` e cinco listas: `sources`, `propositions`, `sessions`, `attendance`, `votes`. Cada linha legislativa exige `evidence_id` (referência a sources.id) e `reference` (página, linha ou identificador de origem verificável).
   - sources: id, official_url, file (nome local do original), sha256 (hash do arquivo original).
   - propositions: id, date (ISO, data da apresentação), type, number, year (texto), summary, author_ids (lista de IDs canônicos revisados); se lista vazia, author_description explicitamente documentada.
   - sessions: id, date (ISO), type.
   - attendance: session_id, person_id, status (presente, ausente, ausencia_justificada).
   - votes: session_id, proposition_id, ballot_id (identifica etapa/votação distinta), person_id, nominal (true somente para voto individual registrado), vote (sim, nao, abstencao, outro; outro exige original_vote).
4. Executar localmente: `python -m collector.legislative_intake /pasta-privada/pacote.json /pasta-privada/originais /pasta-privada/pessoas.json --cutoff 2026-12-26`. O arquivo de pessoas é lista JSON de IDs canônicos, conciliada com cadastro oficial e históricos revisados, não apenas vereadores atuais. Ajustar cutoff à data da coleta.
5. Conferir conteúdo original, vínculo nominal, exercício efetivo, escopo da cobertura, correções e regras de votação. O resultado estrutural nunca declara o conjunto completo e não altera `site/`. Somente depois de revisão documental será implementada projeção para cards.

Limites: permite somente hosts oficiais já identificados da Câmara; um novo host oficial ou resposta LAI sem URL exigirá revisão explícita da forma de proveniência. O hash comprova integridade dos bytes locais, não autenticidade. Não processa diretamente o formato original, não interpreta textos, não certifica mandatos nem autorias, não identifica a ausência de registro como falta ou voto contrário. A v1 abrange matérias apresentadas na legislatura; matérias anteriores votadas durante a legislatura exigirão extensão controlada do modelo. Não fazer inferência a partir de placares coletivos, nem duplicar a mesma matéria por etapa. Contagens de entrada são apenas linhas recebidas, não totais de atividade.

Testes locais: 14 casos sintéticos aprovados (sem registros reais), incluindo voto não nominal, segundo turno de votação distinto, duplicidade de matéria, pessoa desconhecida, data futura, hash divergente, fonte externa e travessia de diretórios. CI remoto ainda pendente de verificação. Nenhum indicador novo publicado.
