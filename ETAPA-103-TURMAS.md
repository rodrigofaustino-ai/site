# Turmas — etapa 103

Aba após Frequência, exclusiva do UID xF20nknLCsZxk0giHFso8NqV8KH3 e e-mail rodrigofaustino@gmail.com, mesma conta dos comunicados. Sem mudar o administrador geral legado.

24 vagas A1-A3, B4-B6 até H4-H6. Um aluno por semana; limpar libera a vaga. Busca apenas alunos ativos da conta. Escolhas antigas de cadastros arquivados ou ausentes permanecem indicadas até remoção explícita. Organização semanal de segunda a sexta nos horários matutinos do modelo, sem ligação automática à agenda ou frequência. Selecionar uma data abre a segunda-feira correspondente.

Persistência por semana em turmasOrganizacao/UID/semanas/AAAA-MM-DD. Salvar explicitamente usa transação com versão para evitar sobrescrever outra janela. Logout limpa a tela e invalida operações. Falha de carregamento bloqueia edição/salvamento. Sem gravações locais de dados de alunos.

## Publicar

Antes de usar, acrescente producao/turmas-firestore-acrescimo.rules dentro do match principal das regras atuais do Cloud Firestore salamulti. Não substitua regras existentes nem altere paee-3fea6 ou Storage. As regras validam conta, esquema, IDs únicos e versão. O pacote Netlify não publica regras Firebase. A aba só carrega após a regra ser publicada.
