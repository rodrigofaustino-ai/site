# Data de emissão opcional

Controle no alto do Diário e dos formulários, também nas janelas de exportação, termos e encaminhamentos. Campo vazio = data atual de São Paulo. Aceita data real anterior/futura sem limite relativo ao dia atual; Usar data de hoje limpa a escolha. Sem persistência no navegador ou alteração do relógio; troca de conta restaura o padrão.

A escolha vale para cópias geradas na página. Lote congela a data no início da geração e a transmite ao gerador por mensagem de origem/janela/token conferidos. Não altera nascimento, registros, período anual da frequência, avaliações, datas semestrais de assinaturas ou data de envio da família. Relatório, PEI, histórico, termos e encaminhamentos usam a data de emissão selecionada; PAEE/Diagnóstica recebem linha específica de emissão perto das assinaturas. Questionário da família recebe emissão separada do envio. PEI importado sem campo reconhecido recebe linha de emissão separada na cópia.

Termos salvos mantêm emissão escolhida no conteúdo emitido e timestamps reais do registro. Recuperação de tentativa pendente mantém o snapshot original, para não criar duas cópias distintas no mesmo identificador. Não altera regras Firebase ou conteúdo dos documentos previamente exportados.

Verificação: 20 arquivos reais DOCX/ODT (PAEE, PEI, Diagnóstica, Relatório e PEI importado) com datas de 2020 e 2030; interface, retorno ao dia atual, validação de calendário e histórico real com nascimento original preservado; termos; exportação em lote e sintaxe/configuração oficial.
