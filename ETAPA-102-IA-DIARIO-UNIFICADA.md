# Etapa 102 — revisão do relato na janela compartilhada

O botão Melhorar com IA do relato principal agora abre o mesmo diálogo de ia-campos.js usado nos formulários. O bloco antigo de sugestão e sua implementação separada foram removidos. Conectar IA fica dentro do diálogo.

A sugestão só altera o relato ao clicar em Aplicar sugestão. Mantém eventos de input/change e contagem de caracteres, além de impedir aplicação após mudança de texto, aluno, sessão ou bloqueio de salvamento. A invalidação do registro fecha apenas a revisão do relato, sem interferir em outros campos. O transporte e modelo da etapa 101 permanecem.

Validação Chromium do registro tradicional/assistido, cobertura dos campos e configuração oficial, com Firebase/Puter simulados. Não foi realizada chamada na conta real do professor. Não muda documentos exportados nem regras Firebase.
