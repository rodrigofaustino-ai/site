# Formatação da providência adotada

Editor no campo Providência adotada / informações para o encaminhamento, com MAIÚSCULAS, Sublinhado, Marca-texto amarelo e Limpar formatação. Sublinhado/marcador alternam na seleção; sem seleção orientam a selecionar. Maiúsculas atua na seleção ou no campo inteiro. Desfazer/refazer no editor; entrada de parágrafo e colagem em texto simples. Limite de 5.000 caracteres preservado, inclusive expansão ao converter para maiúsculas.

O textarea original permanece como ponte para IA/Trechos e validação do modelo, sincronizado com o editor. Alterações externas remapeiam os estilos dos trechos que permanecem iguais. Edição fica bloqueada durante o salvamento/geração; os listeners são removidos ao fechar.

Estilos não são HTML salvo: `encaminhamento.formatacaoDescricao` contém intervalos UTF-16 com início, fim e flags booleanas de sublinhado e marca-texto. A descrição continua em texto simples, com validação dos limites e remapeamento ao remover espaços externos. Campo opcional, compatível com documentos antigos. Recuperação de tentativa pendente e abertura do histórico restauram os intervalos. Não exige novas regras Firebase.

HTML de exportação é construído com texto escapado e tags restritas u/mark. DOCX/ODT suportam os estilos nos runs. A prévia, PDF, impressão e imagens salvas usam o mesmo gerador raster com sublinhado e fundo amarelo; o alinhamento dos parágrafos continua justificado. Demais documentos mantêm o gerador anterior de texto simples quando não há formatação.

Verificações: intervalos/normalização/limites/escape; seleção, sobreposição, maiúsculas, desfazer/refazer e sincronização externa; DOCX real com u/highlight; imagem raster com contagem comparativa de pixels amarelos; salvar/reabrir; tela estreita. Regressão de alertas, falha/repetição, cópias, assinaturas e isolamento por conta; dez exportações reais dos formulários; sintaxe/configuração oficial.

Prévia com dados fictícios: `previas/etapa-99/providencia-formatada.png`. Ainda não publicado no Netlify.
