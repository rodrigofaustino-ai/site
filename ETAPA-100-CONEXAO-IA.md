# Revisão da conexão de IA — Cambé

O site usa Puter.js diretamente no navegador. A mensagem genérica anterior não distinguia falha de autenticação, acesso negado, limite de uso, conexão ou erro do provedor. O parser também só aceitava formatos de resposta anteriores.

Ajustes: conector compartilhado com timeout de 45 segundos, leitura dos formatos message.content, choices.message.content, output_text e blocos output/content; respostas de erro não viram sugestões. Mensagens por categoria, incluindo sessão, limite/saldo, muitas solicitações, modelo indisponível e resposta vazia. Erros brutos e texto do campo não são exibidos no diagnóstico nem guardados.

Botão Conectar IA no diálogo de revisão e no Diário; no PEI, aparece quando necessário. O acesso ao Puter é separado do Firebase. Quando o SDK informa sessão desconectada, a revisão aguarda conexão explícita; o botão chama signIn a partir do clique do usuário, sem enviar o conteúdo do campo. Depois de conectar, o professor solicita a revisão. A sugestão nunca é aplicada ou salva automaticamente. Sem troca de provedor, modelo, chave de API ou regras Firebase; sem fallback para serviços diferentes.

Diagnóstico disponível neste ambiente: o SDK ao vivo em js.puter.com não pôde ser acessado pela política de rede. O contrato foi conferido no código público oficial de HeyPuter/puter (src/puter-js/src/modules/Auth.js, ai/chat.js e lib/utils.js). Não houve autenticação real na conta do professor nem envio de dados de alunos ao serviço. Portanto, a causa específica da mensagem mostrada nas imagens não foi confirmada. Limites, saldo e disponibilidade da conta só podem ser verificados no serviço real após a atualização; a nova mensagem os distingue.

Verificação: testes de conexão, sessão, erros estruturados, limites, timeout e parsing; navegador no campo Recursos visuais do Relatório, com conexão sem envio de texto, resposta em formato atual, aplicação explícita e preservação do original em falhas; regressão dos campos e do mecanismo de IA; sintaxe/configuração oficial. Os testes da IA usam serviço simulado, sem cobrança nem dados reais.
