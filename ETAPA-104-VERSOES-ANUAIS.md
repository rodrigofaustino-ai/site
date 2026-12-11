# Etapa 104 — documentos por ano e turmas fixas

PAEE, Diagnóstica, Relatório e PEI ganham seletor Ano / versão e Novo documento do mesmo aluno dentro do editor. A criação copia o preenchimento atualmente na tela e mantém o conteúdo salvo do anterior. O ano anterior é informado explicitamente se ausente. Metadados anoDocumento/familiaDocumento são separados da série e da data de emissão. A lista agrupa o mesmo aluno e o seletor permite consultar/editar versões anteriores. A nova versão não carrega imagens de assinatura nem data de assinatura; mantém nomes e cargos. Alterar a versão com texto não salvo exige confirmação.

Criação transacional com ID determinístico por família/ano impede duplicidade entre abas. Os três formulários continuam nas mesmas coleções, com alunoId preservado. Os documentos anuais do PEI ficam na subcoleção pei e atual espelha a versão mais recente para compatibilidade. Editar um ano anterior não altera o espelho recente. O histórico de salvamentos continua separado. PEIs importados somente como HTML/Word permanecem no histórico; precisam de formulário estruturado preenchido/salvo para iniciar cópias anuais editáveis, conforme aviso na interface. Não há conversão arbitrária de HTML em campos.

Exportar Documentos permite escolher o ano do PEI e identifica anos nos demais documentos. Layouts de exportação permanecem. Exclusão definitiva pelo alunoId e pela subcoleção pei inclui as versões anuais.

Turmas agora é fixa: turmasOrganizacao/UID/configuracao/atual. Sem seletor de semana. Na ausência de organização fixa, recupera a última organização semanal salva para conferência e solicita Salvar organização para fixar. Não apaga semanas anteriores, nem altera agenda/frequência.

## Regras

Antes de usar, acrescentar turmas-fixas-firestore-acrescimo.rules no Firestore salamulti, preservando regras anteriores. salamulti-turmas-fixas-completo.rules foi preparado a partir do último arquivo completo enviado pelo usuário, com os blocos das etapas 103 e 104. No projeto paee-3fea6, acrescentar versoes-anuais-paee-acrescimo.rules dentro do match principal, preservando todas as permissões. Permite apenas consultar IDs anuais inexistentes para controlar duplicidade. Leitura de documentos existentes continua restrita pelas regras atuais. Não alterar Storage ou Realtime Database. O pacote Netlify não publica regras.

## Testes

Firestore emulado dos dois projetos: criação nos quatro documentos, originais preservados, imagens e datas de assinatura vazias na cópia, ano duplicado bloqueado, isolamento de conta, contexto/sessão, PEI recente e antigo, Turmas fixas e acesso às semanas antigas. Chromium: criação/troca de anos nos quatro formulários, edição do PEI antigo sem alterar atual; seleção, recuperação e persistência das turmas; fluxos de exportação e vínculo de alunos. Nenhum dado real ou banco de produção foi alterado.

## Pacote de transferência

Opção exclusiva em Exportar Documentos, com um aluno por ZIP. Reutiliza autenticação separada do projeto paee-3fea6 pelo mesmo e-mail, sem supor UID igual entre projetos. Faz apenas leituras: não altera documentos, não migra cadastro nem marca o Check-list. Inclui cadastro, histórico de todos os anos/turnos (sem o filtro anual da exportação habitual), metas, marcações de frequência somente do aluno, laudos/imagens/PDFs originais (inclusive o armazenamento antigo no perfil), termos e encaminhamentos, todos os PAEE/Diagnósticas/Relatórios vinculados, todos os PEIs e versões, questionários respondidos e acompanhamentos compartilhados vinculados ao aluno. Não consulta convites nem exporta links de acesso a questionários.

Arquivo INDICE.html, relatórios HTML imprimíveis, cópias editáveis DOCX/ODT, originais binários e JSONs para conferência, LEIA_PRIMEIRO.txt e MANIFESTO.json. Relatório de frequência distingue marcações de faltas de faltas justificadas, registros legados sem dia e quantidade manual da ficha. Não conta registros de ausência novamente. Não interpreta falta onde não houve lançamento.

Legados por nome sem alunoId precisam de confirmação individual, mesmo quando há um documento diretamente vinculado. Outros alunos e suas marcações de frequência são removidos antes de montar os arquivos, inclusive IDs com prefixos sobrepostos. Token de convite, autenticação e contexto do navegador não são incluídos. Até 150 MB descompactados e 5.000 arquivos: exceder ou falhar na leitura aborta sem ZIP parcial. Se uma conversão DOCX/ODT falhar, o HTML/JSON original continua no pacote e a ocorrência aparece no índice/README e na tela. Arquivos binários inválidos são identificados como ocorrências, não apresentados como cópias bem-sucedidas.

Validação do ZIP real em Chromium: histórico 2024 e 2026, duas versões anuais de PAEE e de PEI em ODT, PDF nativo, cadastro, índice, faltas, legado excluído por falta de confirmação, limite de tamanho e sessão, zero gravações; busca de marcadores privados de outros alunos e tokens nos HTML/JSON/TXT do pacote. Serviço de leitura do pacote validado também no emulador sob as regras combinadas dos dois projetos.
