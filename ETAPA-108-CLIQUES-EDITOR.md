# Correção do editor da folha timbrada

Reproduzido no Chromium: clicar no segundo parágrafo depois de usar Negrito gerava um segundo evento de clique no botão, sem ação intencional na barra. Causa: toda a área rica estava dentro de um label; o primeiro botão labellable era Negrito. A ativação padrão do label também interferia no nome acessível do botão.

O campo richtext usa contêiner div próprio; labels dos demais campos foram preservados. A área mantém papel textbox, nome acessível, seleção e conteúdo editável. CSS mantém apresentação e disposição anteriores. Não usa stopPropagation indiscriminado nem muda a geração/exportação ou dados persistidos.

Regressão com o editor real: selecionar e aplicar/remover negrito, itálico e sublinhado; clicar em outro parágrafo não dispara botões e mantém escrita normal; células e imagens não disparam Negrito; redimensionamento/remoção de imagem e remoção de tabela não produzem ações extras. O teste completo de imagens, tabelas, DOCX/PDF, salvamento/reabertura e celular também é executado, com dados fictícios e Firebase simulado. Sem novas regras.
