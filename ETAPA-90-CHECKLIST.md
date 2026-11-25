# Check-list de documentos

Nova aba antes de Manual e dúvidas, com alunos ativos da conta, busca e colunas PAEE, Diagnóstica, Relatório final e SERE. Os períodos de 7, 15 e 30 dias incluem hoje, no calendário de São Paulo. Todos os alunos permanecem na lista; a última marcação precisa estar no período para aparecer ticada.

Cada professor pode marcar ou desmarcar manualmente. Uma nova exportação marca novamente. Data e origem aparecem na célula. As marcações ficam em `alunos/{alunoId}/checklistDocumentos/{tipo}`, protegidas pelas regras existentes de propriedade do aluno, sem novas regras Firebase.

Exportação individual no formulário: após `SRMExport.fromDocx`, uma janela interna usa a sessão existente do Diário, confere o mesmo e-mail e verifica o proprietário do aluno em transação. Falhas de marcação não interrompem o arquivo e são informadas na mensagem final. Documentos sem vínculo com aluno precisam de marcação manual. O gerador interno de lote não grava marcações: o coordenador registra somente os arquivos cujo download individual ou ZIP foi solicitado, sem incluir itens omitidos ou com erro.

SERE é manual, pois não há integração ou exportador SERE no site. O registro de exportação indica geração e solicitação de download, sem comprovar salvamento no computador, envio externo ou qualidade do documento. Exportações anteriores não são reconstruídas. A lista é atualizada ao abrir a aba ou clicar em Atualizar lista.

Validação: períodos inclusivos e limites do fuso, marcação/desmarcação, propriedade, mudança de conta, busca, geração real de DOCX/ODT e configuração/sintaxe de produção. Prévia em `previas/etapa-90/checklist.png`, com alunos fictícios.
