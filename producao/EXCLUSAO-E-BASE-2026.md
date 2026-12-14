# Exclusão por ano e atualização dos documentos existentes para 2026

O usuário autorizou corrigir para 2026 todos os documentos existentes, incluindo os que estavam marcados com outro ano, e exigiu indicação do ano para novos documentos.

## Uso

- Nos cartões, selecione o ano e use Excluir. A confirmação identifica o ano e o aluno. Dentro do formulário também há Excluir documento deste ano.
- A operação remove somente o documento selecionado. Para PEI, remove também a representação atual correspondente se estiver ligada ao documento apagado. O cadastro e os demais anos permanecem. As cópias de salvamento no histórico continuam geridas pelo histórico já existente.
- Ao abrir a lista de cada formulário, a correção dos dados existentes para 2026 ocorre automaticamente na conta conectada e naquele formulário. O conteúdo só aparece após a conferência. Não há botão de correção nem bloco técnico. Os dados reais da nuvem não foram alterados durante o desenvolvimento.
- A atualização considera os documentos existentes até 14/12/2026 13:58:30 UTC. Documentos criados depois dessa referência são preservados. Os já processados não são reclassificados ao repetir o botão.
- Conteúdos e assinaturas existentes são preservados. Se um aluno tiver duas versões, ambas continuam disponíveis como documentos de 2026, com identificadores distintos; nenhuma substitui a outra.
- A migração libera identificadores de anos futuros que estavam ocupados por cópias antigas, mantendo o vínculo do aluno e da família documental. Isso permite criar corretamente um documento de 2027 depois. O ano e o identificador anteriores ficam registrados nos metadados da correção.
- Novos documentos exigem Ano do documento antes de salvar ou exportar. O ano não é preenchido automaticamente. A janela de nova versão também exige informar o ano novo.

## Verificação e publicação

Testes em memória, navegador e Firestore emulado verificam propriedade, preservação de conteúdo, exclusão de um ano, PEI atual/vínculo anual, repetição da atualização, proteção dos novos documentos e criação posterior de 2027. Não há alteração de regras além das permissões de versões anuais que já são usadas pelo site. A publicação no Netlify e a abertura das listas de formulários ainda são necessárias para aplicar a melhoria aos registros reais.


## Correção da comparação de conteúdo

A atualização não compara mais o JSON inteiro entre a consulta e a leitura transacional. A ordem dos campos pode diferir sem representar uma edição. A rotina usa o conteúdo mais recente lido na transação e valida separadamente proprietário, ano e vínculo. Uma alteração recente apenas no texto é preservada; alteração de ano ou de vínculo impede a operação naquele documento. O processamento é automático e não apresenta mensagens técnicas ou identificadores internos na tela. Se a consulta não puder ser concluída, apresenta somente uma mensagem de carregamento indisponível e a opção de tentar novamente, sem exibir anos incorretos. Os testes reproduzem a ordem diferente dos mesmos campos, a alteração recente de texto e a mudança real de ano.
