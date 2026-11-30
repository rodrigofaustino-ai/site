# Exclusão definitiva do cadastro e documentos

Opção Excluir cadastro na identificação da ficha, ao lado de Salvar Alterações Geral. Arquivamento continua disponível e reversível. A exclusão exige conta dos formulários com mesmo e-mail, conferência dos vínculos/quantidades, nome completo digitado e ciência de que não há desfazer. Não exclui nada ao apenas abrir, conferir ou cancelar.

Escopo: documentos PAEE, Diagnóstica e Relatório do proprietário na conta dos formulários; registros, metas, laudos/imagens, PEI/versões, termos, alertas, encaminhamentos e Check-list do aluno no Diário; cópias de compartilhamento; convites e respostas da família; entradas individuais do aluno nos mapas de frequência. Preserva outros alunos, semanas e os modelos da equipe. Arquivos baixados fora do site não são apagados.

Associação por alunoId. Legados sem id só pelo nome normalizado único entre os alunos da conta; homônimos bloqueiam a ação e pedem associação prévia. Reconfere proprietário e vínculo nos documentos antes de excluir. Senha fica somente na sessão transitória dos formulários (persistência NONE); aplicativo separado e sessão eliminados ao fechar.

## Regras necessárias antes de habilitar

**Cloud Firestore do projeto salamulti**: versão preparada em `producao/salamulti.rules`. Não foi publicada no Firebase. O arquivo inclui a proteção de edição durante exclusão e permissões restritas ao dono do aluno para remover cópias/respostas antes imutáveis. Demais regras preservadas; projetos paee-3fea6, Storage e Realtime Database não precisam de mudança.

Uma sonda sem documento (`verificacaoExclusao/{uid}`) impede iniciar qualquer alteração se a nova liberação não estiver publicada. Antes de aplicar, compare as regras atuais do console com a versão-base e guarde uma cópia. Não substitua alterações externas que não constem desta fonte.

## Falhas e limites

A exclusão envolve dois projetos; não existe transação atômica entre eles. Após confirmação, o cadastro fica arquivado e com flag de exclusão. Novas gravações primárias são bloqueadas pelas regras enquanto a exclusão é feita; o documento principal é removido por último. Falhas podem deixar etapas concluídas, sem rollback. A mesma ação pode ser retomada; não recria itens nem remove dados de outro aluno. É necessário fechar outros editores, especialmente formulários do segundo projeto que ainda possam salvar documentos.

Não existem objetos individuais destes alunos em Storage nesta implementação: imagens e PEIs usados pelo Diário ficam em documentos/subcoleções. O serviço enumera as subcoleções conhecidas do aplicativo; futuras subcoleções devem ser acrescentadas explicitamente ao catálogo de exclusão.

## Verificação

- Serviço com bancos simulados: capacidade ausente sem gravação, titularidade, nome, sessão, e-mail diferente, homônimos, falha parcial, retomada, idempotência e frequência dos demais preservada.
- Chromium: botão, login/conferência, confirmação bloqueada até nome e ciência, cancelamento sem apagar dados e prévia com aluno fictício.
- Dois projetos Firestore emulados: regras reais, remoção de subcoleções, família e compartilhamento; edição bloqueada durante exclusão; documentos de outra conta preservados. Nunca usa dados reais.
- Regressões de cadastro/filtro/registro e regras de acesso, família e compartilhamento.

Prévia: `previas/etapa-98/exclusao-confirmacao.png`.
