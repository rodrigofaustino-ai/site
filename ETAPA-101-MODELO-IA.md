# Etapa 101 — modelo explícito da IA

A captura da etapa 100 mostra a categoria modelo-indisponivel. As chamadas não especificavam modelo e dependiam da escolha padrão do Puter. A causa interna na conta do usuário não pôde ser observada.

O transporte agora solicita `gpt-4.1-mini`, identificado no catálogo oficial do Puter em `src/backend/drivers/ai/providers/openai/chat/models.ts`, consultado em 06/12/2026. Não há troca automática de provedor ou modelo. As três consultas CID do Diário passam pelo mesmo transporte. Os campos de revisão de Diário, PAEE, PEI, Diagnóstica e Relatório já usam este transporte.

Mantém conexão explícita, revisão antes de aplicar e mensagens de limite/sessão. Não altera exportações, alunos ou regras. Nenhuma chamada com dados reais ou conta do professor foi efetuada. A publicação permite confirmar a disponibilidade real na conta; testes simulados não garantem a autorização do provedor.
