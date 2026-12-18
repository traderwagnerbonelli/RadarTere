# Replicação municipal
O núcleo do portal deve consumir um esquema comum, independente da origem. Adaptadores planejados: SAPL/API, HTML institucional, diário oficial/PDF, exportações LAI e dados financeiros. Não se presume que todos existam em todas as cidades.
1. Criar configuração municipal com nome, UF, legislatura, domínios oficiais e endpoints candidatos.
2. Validar cada fonte por amostra, documentar paginação, limites, cobertura e erros.
3. Extrair registros candidatos com URL, data do documento e da coleta, identificador, trecho de referência, versão do extrator e hash SHA-256 do documento quando houver bytes disponíveis.
4. Revisar identidade/autoria, deduplicar por município + legislatura + tipo + número + ano; registrar conflitos sem sobrescrever evidência.
5. Separar notícia, proposição formal, ata, voto nominal e pedido verbal. Dados desconhecidos permanecem nulos.
6. Publicar apenas após validação e preservar versão anterior em falhas. Não extrapolar totais de amostras.
7. Configurar canal de correções, licença do código e direitos de imagens antes da divulgação definitiva.
O adaptador SAPL e a configuração genérica ainda são projetos, não funcionalidades concluídas.

## Rotina incremental de catálogo
O adaptador DOE de Teresópolis usa `collector/doe_update.py`, índices anuais e GitHub Actions. Para replicar, ajustar domínios oficiais, esquema e legislação de referência, testar parser, validar uma primeira amostra completa, definir limites de coleta, manter catálogo versionado e rejeitar remoções e alterações de URL. A rotina não é um adaptador universal; não pressupõe que o DOE contenha todas as proposições. O workflow usa permissão de escrita restrita à etapa de persistência de dois arquivos de metadados no repositório, sem credenciais de portais oficiais.

## Monitoramento mensal do TCE-RJ — 17/12/2026
Conferência programada para dia 23 às 04h de Brasília (7h UTC), após a coleta SIP do dia 20. O monitor consulta exercícios iniciados da legislatura 2025–2028 (em janeiro, até o último exercício encerrado), compara cada agregado com a última referência revisada e classifica competências novas, não retornadas, alteradas e inalteradas. Mudança de hash sem alteração nos agregados é registrada separadamente; não implica mudança financeira. Compara somente com o CSV revisado disponível no repositório, não com o último artefato automático não revisado. Exercícios sem CSV revisado são marcados como tais. Artefato agregado, sem dados nominais; permissão somente leitura, sem publicar ou alterar a base. A primeira execução em horário agendado ainda precisa ser observada.

### Integração do ciclo mensal SIP + TCE
O ciclo do dia 20 passa a cruzar o diagnóstico anual SIP recém-coletado com a consulta TCE do mesmo exercício. Valida origem, hash, competências, soma e estado de revisão do diagnóstico SIP, sem importar linhas pessoais. Em janeiro consulta o ano anterior; no restante do ano o exercício atual, limitado à legislatura 2025–2028. O ciclo TCE do dia 23 permanece independente e confronta a última referência revisada; ambos preservam a prévia. Se uma fonte falhar, não se produz conferência de sucesso. Nenhum artefato implica equivalência contábil ou publicação. O teste real do monitor TCE 50205899418 confirmou 22 agregados inalterados, embora os dois hashes tenham mudado; nova execução conjunta em validação.
