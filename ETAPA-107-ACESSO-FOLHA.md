# Acesso direto à Folha Timbrada

A etapa 106 contém a folha no catálogo Preencher documentos online, enquanto a biblioteca de uploads não recebe um registro Firestore automaticamente. Para tornar a opção visível no local procurado, a aba Doc. Modelos agora tem botão direto Folha Timbrada — preencher online, independente do cadastro de arquivo na biblioteca. O catálogo segue disponível pelo botão geral.

O carregamento do catálogo usa cache no-store e uma referência versionada; o script no index também está versionado. É preciso recarregar a página após publicar. Não se confirmou que cache era a causa no site público: a tentativa de consulta HTTP retornou 403 neste ambiente. O pacote anterior foi conferido e a nova opção foi testada pelo clique real no botão da aba, com edição, tabela, imagem, prévia, DOCX/PDF e reabertura.

Nenhuma mudança de regras Firebase, dados persistidos, modelos anteriores ou permissões. O novo botão não grava um documento compartilhado na biblioteca. O preenchimento continua privado por aluno, quando salvo.
