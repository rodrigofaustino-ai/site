# Seleção do ano dos documentos e do histórico

PAEE, PEI, Diagnóstica e Relatório passam a exibir Ano do documento no cartão do aluno. A seleção abre a versão escolhida, preservando todas as outras. PAEE/Diagnóstica/Relatório atualizam também os metadados e os destinos das ações do cartão. O seletor oferece as versões do aluno mesmo quando a lista está filtrada por série. Os anos não informados permanecem identificados, sem usar a data de atualização para presumir um ano.

O PEI consulta as versões anuais na lista, evitando repetir o espelho atual. O ano escolhido dirige a abertura e a exportação no cartão. A exclusão usa o ano selecionado. Quando corresponde à cópia atual do PEI, remove também o vínculo correspondente, preservando os documentos dos outros anos.

Exportar Documentos oferece Ano para exportar, Todos os anos e Ano não informado. O ano vigente é a seleção inicial quando existe na lista; se não existe, são exibidos todos. Todos os documentos exibidos reúne as versões vinculadas, em arquivos distintos. Documentos legados sem vínculo continuam exigindo confirmação individual para evitar misturar homônimos. A geração relê os registros e revalida o vínculo/ano, limita o lote expandido a 100 arquivos e utiliza nomes únicos. Pacote de transferência mantém todos os anos conforme sua finalidade.

O histórico do Diário oferece Ano do histórico e Todos os anos, combináveis com a busca e os filtros já existentes. O ano escolhido é levado para a exportação da ficha; os demais filtros continuam apenas de consulta. Na central de exportações o ano é escolhido independentemente. Históricos de um ano anterior incluem o ano completo; no vigente, incluem registros até hoje. Todos os anos reúne os registros salvos com datas válidas. Registros inválidos não são atribuídos a um ano por suposição. Faltas manuais de um ano não são somadas nem reaproveitadas em outro ou no consolidado sem total correspondente.

Nenhuma mudança de coleção ou de regras Firebase. A data de emissão continua independente do ano do documento. A atualização ainda precisa ser empacotada/publicada no Netlify para aparecer no site oficial.

Validação: navegação dos quatro formulários por ano; preservação das cópias anuais; metadados e acesso por conta; histórico por ano/todos; DOCX/ODT reais, ZIP com quatro arquivos de versões diferentes, nomes únicos e confirmação de documentos legados; carregamento e sintaxe das páginas.
