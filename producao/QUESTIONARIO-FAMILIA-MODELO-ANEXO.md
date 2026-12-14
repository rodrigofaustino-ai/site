# Questionário da família — modelo completo do anexo

O novo modelo contém os 122 itens do arquivo “Modelo Diagnóstica.docx”, na ordem do anexo, distribuídos em nove áreas e telas com até cinco itens. Cada item oferece Sim, Não, Às vezes (parcial) e Não sei responder. Observações são opcionais; os dois itens sobre leitura e contagem de numerais permitem registrar até qual número na observação.

A introdução sobre a finalidade do questionário foi preservada. As instruções de quantidade e alternativas foram atualizadas. Não sei responder é uma resposta explícita, diferente de deixar o item em branco. Um aviso permite revisar omissões antes de avançar/enviar.

Novos convites são versão 3. Convites versão 2 ainda ativos continuam com as perguntas e alternativas originais. Respostas v1/v2 permanecem legíveis, sem reinterpretar marcações. A consulta e a exportação selecionam o modelo pela versão salva; as respostas familiares não preenchem automaticamente a avaliação do professor.

## Publicação futura

Esta alteração não foi publicada em Firebase ou Netlify. Antes de publicar o site, publicar no projeto salamulti o arquivo `salamulti-questionario-rascunhos-completo.rules`. Ele deriva do conjunto completo da etapa 104, preservando exclusão de aluno e turmas fixas; se houver alterações externas posteriores, comparar antes de substituir.

As regras passam a aceitar convites v3 e validam os 122 itens nas nove áreas. Mantêm envio único e atômico com sentinela, acesso privado do professor, revogação/expiração e bloqueio durante exclusão do aluno. Continuam aceitando v1/v2. Nenhuma alteração no projeto paee-3fea6 é necessária.

## Validação

- Comparação de todos os 122 itens com o DOCX anexado.
- Modelo, alternativas, omissões e documento exportado para versões 2 e 3.
- Chromium: navegação completa, troca/limpeza de resposta, observação, falha e repetição de envio, tela de celular, regressão do questionário anterior.
- Emulador Firestore: convites, envio, imutabilidade, campos/alternativas inválidos, incompletude, vínculos, acesso de outro professor, expiração, revogação e compatibilidade v2/v3.
- PDF de análise capturado das próprias telas, com dados de exemplo e sem acessar registros reais.


## Continuação posterior

O modelo v3 salva rascunhos no servidor somente após a família informar nome, vínculo e confirmar a leitura das informações. Cada edição é salva após breve pausa; o botão “Salvar e continuar depois” confirma o salvamento antes de fechar. A retomada usa o mesmo link ativo, inclusive em outro aparelho, e recupera a etapa, respostas e observações. O aviso repetido sobre acessibilidade foi retirado das telas v3 por solicitação do usuário.

A interface diferencia alterações pendentes, salvamento, confirmação e falha. Se houver erro de leitura inicial, bloqueia o preenchimento para evitar sobrescrever um rascunho inacessível. Revisões concorrentes são detectadas, inclusive no envio final; exige reabrir a versão atual em vez de sobrepor respostas. Sem conexão, o preenchimento da página é mantido e há tentativa de salvamento ao reconectar; fechar antes da confirmação pode perder mudanças pendentes.

Os rascunhos não aparecem na consulta/exportação de respostas recebidas e não geram documentos da avaliação. Somente o envio final gera as respostas recebidas e remove atomicamente o rascunho. As regras bloqueiam leitura/gravação pelo link depois do envio, revogação, expiração ou início de exclusão do aluno. A exclusão definitiva do aluno limpa também os rascunhos vinculados antes de apagar os convites. Convites v2 mantêm o comportamento anterior.

Os testes adicionais exercitam o serviço de rascunho contra Firestore emulado, a interface no Chromium, retomada em outra sessão, falhas de conexão/leitura, confirmação perdida, conflitos e limpeza no envio/exclusão.
