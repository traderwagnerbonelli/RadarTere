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
