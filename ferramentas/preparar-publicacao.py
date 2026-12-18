"""Gera uma pasta nova e um ZIP de publicação, sem tocar em serviços remotos."""
from pathlib import Path
import argparse, datetime, hashlib, json, re, shutil, subprocess, zipfile
from zoneinfo import ZoneInfo
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

class Referencias(HTMLParser):
    def __init__(self):
        super().__init__(); self.refs=[]
    def handle_starttag(self, tag, attrs):
        for chave, valor in attrs:
            if chave in ('src','href') and valor:
                self.refs.append(valor)

def validar(pasta):
    faltantes=[]
    for arq in pasta.rglob('*'):
        if arq.suffix not in ('.html','.js','.css'): continue
        texto=arq.read_text()
        if arq.parent == pasta and 'ambienteteste-e368e' in texto:
            raise ValueError('Configuração de teste no pacote: '+arq.name)
        refs=[]
        if arq.suffix=='.html':
            parser=Referencias();parser.feed(texto);refs=parser.refs
        refs+=re.findall(r'''["']((?:vendor|modelos)/[^"']+)["']''',texto)
        for ref in refs:
            if not ref or ref.startswith(('#','data:','blob:','javascript:','mailto:','//')):continue
            if urlsplit(ref).scheme:continue
            if any(x in ref for x in ('+','{','<','\\')):continue  # fonte de HTML dinâmico, não uma URL literal
            caminho=unquote(urlsplit(ref).path)
            if not caminho:continue
            target=(pasta/caminho.lstrip('/')) if caminho.startswith('/') else arq.parent/caminho
            if not target.exists():faltantes.append((str(arq.relative_to(pasta)),ref))
    if faltantes:raise ValueError('Referências locais ausentes: '+repr(faltantes))

def main():
    p=argparse.ArgumentParser();p.add_argument('destino',type=Path);p.add_argument('zip',type=Path);p.add_argument('--etapa',type=int,default=115);args=p.parse_args()
    destino=args.destino.resolve();arquivo_zip=args.zip.resolve()
    if destino==ROOT or destino.is_relative_to(ROOT):raise ValueError('Use uma pasta nova fora do repositório de fonte.')
    if destino.exists() and any(destino.iterdir()):raise ValueError('A pasta de destino precisa estar vazia ou não existir.')
    if arquivo_zip.exists():raise ValueError('O arquivo ZIP já existe. Escolha outro nome.')
    destino.mkdir(parents=True,exist_ok=True)
    for arq in ROOT.iterdir():
        if arq.is_file() and arq.suffix in ('.html','.js','.css'):
            if arq.name.startswith('backup-documentos') or arq.name=='firebase-ambiente-teste.js':continue
            shutil.copyfile(arq,destino/arq.name)
    for nome in ('vendor','modelos','manual'):shutil.copytree(ROOT/nome,destino/nome)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    (destino/'LEIA-ME-PUBLICACAO.txt').write_text('''PACOTE DO SITE OFICIAL — saladerecursos.netlify.app

Inclui as melhorias acumuladas até a etapa 33.
Conexões: salamulti (Diário/PEI) e paee-3fea6 (PAEE/Diagnóstica/Relatório).
Não é uma cópia isolada de teste.
ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA
Antes de publicar esta versão, guarde as regras atuais e atualize somente as regras
DO CLOUD FIRESTORE do projeto salamulti com o arquivo completo revisado:
https://github.com/rodrigofaustino-ai/site/blob/melhorias/etapa-37-questionario-opcional/producao/salamulti.rules
Não altere o projeto paee-3fea6, Storage ou Realtime Database nesta etapa.
As regras são preparadas no código; a publicação delas no Firebase é manual.

PARA PUBLICAR
1. Guarde o endereço/identificador do deploy oficial atual para eventual retorno.
2. Extraia o ZIP inteiro. Abra a pasta que contém index.html, vendor e modelos.
3. No Netlify, abra o site saladerecursos, endereço saladerecursos.netlify.app.
4. Em Deploys, arraste essa pasta inteira. Não arraste somente index.html.
5. Aguarde Published e atualize o site com Ctrl + Shift + R.
6. Confira com sua conta e outra conta de professor: alunos, documentos antigos,
   atendimentos, frequência, arquivamento/reativação, Meu dia e exportação.
7. Em uma ficha de aluno fictício, abra Questionário da família, gere e copie um
   link. Abra-o em janela anônima/celular, responda e envie. Retorne ao professor e
   clique em Atualizar respostas para conferir o relato e os itens correspondentes.
   Confira também a desativação do link. Não use dados reais nesse teste.
8. Confira o aviso no primeiro Continuar com perguntas em branco e a confirmação
   no segundo clique. Ao enviar, os campos pulados ficam como Sem resposta.
9. No botão Exportar Documentos, selecione Questionário da família e confira um
   DOCX/ODT com as respostas salvas. Se houver várias, escolha a versão desejada.
10. Na aba Alunos, mude a data do encontro e confira o quadro Agenda do Dia, no turno
    escolhido. A edição do conteúdo continua na aba Planner.
11. No chat, use 📎 com um arquivo fictício de até 10 MB e clique em Enviar.
    Confira prévia/download com outra conta e Apagar pelo autor.

DOCUMENTOS DOS PROFESSORES
Exportar Documentos oferece DOCX/ODT individuais por padrão. ZIP é opcional.
A associação de documentos antigos únicos pelo nome ocorre na primeira abertura:
ela grava apenas alunoId, sem exigir Salvar e sem alterar o texto do documento.

ASSINATURAS
No Relatório, o nome da coordenação fica na seção Identificação. Preencha e salve
para o nome aparecer também na exportação em lote. PEI e Relatório reservam
espaço para assinatura e centralizam linha, nome e cargo, sem quadro de bordas.

OBSERVAÇÕES
Os backups de dados e arquivos devem ser guardados separadamente. Este ZIP contém
somente o código do site e seus recursos estáticos; não contém registros do banco.
A transferência administrativa permanece temporariamente bloqueada.
Uma reversão de deploy retorna o código, mas não desfaz gravações feitas no banco.
Os testes foram locais, com dados fictícios; não validam credenciais reais, índices,
serviços externos de IA ou a configuração remota atual de todos os serviços.
'''.replace('etapa 33','etapa '+str(args.etapa)))
    if args.etapa in (38,39):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+"ETAPA 38 — AJUSTE VISUAL\nEsta etapa mantém as regras da etapa 37. Se ela já está publicada e funcionando,\nnão é necessário alterar Firebase. Publique somente este pacote no Netlify.\nA Agenda do Dia fica no topo; a conferência de frequência fica oculta.\n\n"+texto[fim:]
        guia.write_text(texto.replace('ETAPA 38 — AJUSTE VISUAL','ETAPA '+str(args.etapa)+' — AJUSTE VISUAL'))
    if args.etapa == 40:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+"ETAPA 40 — ANEXOS NO CHAT\nAntes do Netlify, atualize as duas regras do projeto salamulti:\nFirestore: https://github.com/rodrigofaustino-ai/site/blob/melhorias/etapa-40-chat-anexos/producao/salamulti.rules\nStorage: https://github.com/rodrigofaustino-ai/site/blob/melhorias/etapa-40-chat-anexos/producao/salamulti-storage.rules\nO Storage mantém as permissões de planos de aula fornecidas pelo usuário.\nSe o Console pedir habilitar a consulta ao Firestore pelas regras do Storage,\nsiga a autorização apresentada. Não altere Realtime Database ou paee-3fea6.\n\n"+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 41:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+"ETAPA 41 — AVISOS E MENSAGENS AOS PROFESSORES\nAntes do Netlify, atualize as regras completas do Firestore no projeto salamulti:\nhttps://github.com/rodrigofaustino-ai/site/blob/melhorias/etapa-41-avisos-mensagens/producao/salamulti.rules\nEsta atualização preserva as regras do chat com anexos da etapa 40.\nMantenha Storage e Realtime Database como já estão publicados.\nOs botões exclusivos de rodrigofaustino@gmail.com ficam depois de Exportar Documentos.\nAvisos pedem Entendi; Mensagens têm Fechar. A conclusão fica salva por conta.\n\n"+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 42:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+"ETAPA 42 — IMAGENS EM AVISOS E MENSAGENS\nAntes do Netlify, atualize as duas regras completas do projeto salamulti:\nFirestore: https://github.com/rodrigofaustino-ai/site/blob/melhorias/etapa-42-imagens-comunicados/producao/salamulti.rules\nStorage: https://github.com/rodrigofaustino-ai/site/blob/melhorias/etapa-42-imagens-comunicados/producao/salamulti-storage.rules\nNo Storage, use o bucket salamulti.firebasestorage.app. As permissões de planos e chat são preservadas.\nSe o Console pedir habilitar acesso ao Firestore pelas regras do Storage, siga a autorização apresentada.\nNão altere Realtime Database nem paee-3fea6.\nNa conta rodrigofaustino@gmail.com, abra Avisos aos professores ou Mensagens.\nPreencha título e texto ou imagem. Uma imagem JPG, PNG, GIF ou WEBP de até 10 MB.\nConfira a prévia e publique. Avisos mantêm Entendi; Mensagens mantêm Fechar.\n\n"+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 43:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+"ETAPA 43 — EXPORTAR HISTÓRICO DE ATENDIMENTOS\nEsta etapa acrescenta Histórico de atendimentos em Exportar Documentos.\nEscolha DOCX ou ODT e um ou mais alunos; ZIP continua opcional.\nInclui todos os atendimentos salvos, sem aplicar os filtros da ficha.\nNão requer alteração nas regras do Firebase. Mantenha as regras da etapa 42.\nPublique somente este pacote completo no Netlify.\n\n"+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 44:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+"ETAPA 44 — FORMATAÇÃO DO HISTÓRICO\nExportar Documentos usa o mesmo gerador DOCX do perfil do aluno.\nMantém cabeçalho, tabelas verdes, fonte, margens, borda da página e assinaturas.\nODT preserva o layout a partir desse DOCX, sem conversão por HTML simplificado.\nNão requer alteração nas regras do Firebase. Mantenha as regras já publicadas.\nPublique somente este pacote completo no Netlify.\n\n"+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 45:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+"ETAPA 45 — MELHORAR CAMPOS COM IA\nAmplia a revisão de texto para os campos de redação das áreas dos professores.\nInclui planner, notas, metas, próximo passo, roteiro, observações da Diagnóstica, descrições e comunicação.\nPreserva os controles já existentes do relato e do PEI, sem duplicação.\nNão inclui nomes, datas, telefones, endereços, assinaturas, buscas ou códigos.\nO questionário das famílias permanece sem IA, conforme escolha do usuário.\nClique em Melhorar com IA, confira a prévia e escolha Aplicar sugestão ou Manter meu texto.\nSomente o campo solicitado é enviado ao serviço de IA já usado pelo site.\nNão requer alteração nas regras do Firebase. Publique somente este pacote completo no Netlify.\n\n"+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 46:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 46 — REFORMULAÇÃO COM IA EM NOTAS E PLANNER\nReforça o pedido de outra redação, mantendo os fatos do texto original.\nSe houver repetição, a segunda rodada inclui a resposta anterior e pede outra construção.\nCópias com apenas pontuação, maiúsculas, rótulos ou formatação não são oferecidas como nova sugestão.\nO original fica em Ver texto original para comparar. A nova redação aparece em área separada.\nOs testes locais usam IA simulada. Após publicar, confira uma nota e um dia do planner com o serviço real.\nNão precisa alterar Firebase. Publique somente este pacote completo no Netlify.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 47:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 47 — FREQUÊNCIA NO HISTÓRICO E REFORMULAÇÃO DA IA\nInclui Atendimentos previstos e Faltas abaixo de Laudo/Diagnóstico e CID.\nUsa todo o histórico salvo de frequência, em todos os turnos: previstos = P + F + J, faltas = F.\nSem atendimento pedagógico e campos vazios ficam fora. As observações no documento explicam registros antigos.\nA mesma linha aparece na ficha e em Exportar Documentos, preservando a formatação.\nInclui a correção da etapa 46 para a IA de notas e planner, sem aceitar cópias como nova redação.\nOs testes da IA são locais e simulados; após publicar, confira a resposta real em uma nota e no planner.\nNão precisa alterar Firebase. Publique este pacote completo no Netlify, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 48:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 48 — PADRÃO ÚNICO PARA MELHORAR TEXTOS COM IA\nRelato do Diário, PEI e demais campos dos professores usam o mesmo mecanismo de revisão.\nA regra de reformulação, a detecção de cópias e a segunda tentativa são compartilhadas.\nNada é aplicado sem a escolha do professor. Nomes/dados pessoais e questionário das famílias continuam excluídos.\nPreserva os controles e telas existentes. Os totais de frequência do histórico da etapa 47 estão incluídos.\nOs testes usam IA simulada: confira a resposta real após publicar.\nNão precisa alterar Firebase. Publique este pacote completo no Netlify, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 49:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 49 — EXCLUIR VERSÕES ANTERIORES DO PEI\nEm Documentos anteriores e versões salvas, cada versão anterior tem Visualizar e Excluir.\nA exclusão pede confirmação e apaga somente a versão escolhida. O PEI atual e o rascunho são mantidos.\nO documento atual, inclusive importado, não pode ser excluído por esse botão.\nNão precisa alterar as regras do Firebase. Publique este pacote completo no Netlify.\nAguarde Published e atualize com Ctrl + Shift + R. As melhorias anteriores estão incluídas.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 50:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 50 — AÇÕES DA LISTA DE PEI\nA lista de PEIs atuais salvos oferece Editar, Exportar DOCX, Exportar ODT e Excluir PEI.\nExcluir remove somente o PEI atual escolhido, após confirmação. Cadastro, outros documentos e versões anteriores permanecem.\nUse Todos os alunos do Diário para preencher um novo PEI ou consultar versões anteriores.\nNão precisa alterar regras do Firebase. As melhorias anteriores estão incluídas.\nPublique a pasta completa no Netlify, aguarde Published e atualize com Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 51:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 51 — LISTA DO PEI COMO OS DEMAIS FORMULÁRIOS\nAbre com todos os alunos em atendimento e separa os arquivados do Diário.\nCartões com Editar e, quando há PEI salvo, botão de exportação DOCX/ODT e lixeira.\nA lixeira exclui somente o PEI atual, preservando o cadastro e as versões anteriores.\nA lista é atualizada ao retornar à janela ou trocar o filtro. Cadastros excluídos não são listados.\nPacote cumulativo. Não precisa alterar Firebase. Publique a pasta completa no Netlify e atualize com Ctrl + Shift + R após Published.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 52:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 52 — LISTA DE DOCUMENTOS PEI\nA lista principal mostra somente PEIs salvos, como PAEE, Diagnóstica e Relatório.\nCadastros sem PEI não aparecem como cartões. Excluir PEI remove o documento atual e seu cartão.\nNovo PEI / Consultar histórico abre a seleção de aluno para preencher ou consultar versões anteriores.\nExcluir PEI preserva o cadastro no Diário e outros documentos.\nPacote cumulativo. Sem mudanças no Firebase. Publique a pasta completa no Netlify, aguarde Published e atualize com Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 53:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 53 — HISTÓRICO ANUAL E FALTAS MANUAIS\nAtendimentos previstos corresponde ao número de registros do histórico exportado.\nConsidera somente o ano vigente, de janeiro até o último atendimento registrado até a emissão.\nFaltas são informadas manualmente na ficha do aluno, no campo Faltas no histórico — ano vigente.\nSalve a ficha para usar o valor em Exportar Documentos. Em branco, sai uma linha para preencher.\nNão usa marcações da Frequência para esses totais. Não altera registros antigos.\nPacote cumulativo. Sem atualização de regras Firebase. Publique no Netlify, aguarde Published e atualize com Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 54:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 54 — BIBLIOTECA DE ASSINATURAS E PEI\nPrimeira etapa: cadastro privado de imagens e inserção explícita nas três assinaturas do PEI.\nA imagem fica incorporada no documento salvo e nos arquivos DOCX/ODT.\nExcluir da biblioteca não apaga as cópias já inseridas. Remover imagem no PEI mantém espaço para assinatura manual.\nANTES de usar a biblioteca no site publicado, acrescente as regras de producao/assinaturas-biblioteca-acrescimo.rules às regras existentes de salamulti.\nA alteração das regras e a publicação NÃO foram executadas. O usuário optou por acumular melhorias.\nOs demais formulários ainda não têm seletor de imagens nesta etapa.\nPacote cumulativo; publique somente quando desejar, após conferir as permissões pendentes.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa == 55:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 55 — ASSINATURAS EM TODOS OS DOCUMENTOS\nPacote completo: inclui as melhorias anteriores, biblioteca e assinaturas do PEI, PAEE, Diagnóstica, Relatório e Histórico.\nA biblioteca é única e privada na conta do Diário. Nos formulários, entre na janela com a conta do Diário se solicitado.\nA imagem escolhida entra apenas no local selecionado; salve o documento normalmente.\nDOCX e ODT incorporam as imagens; sem imagem, permanece espaço para assinar à mão.\nANTES DA PUBLICAÇÃO: leia PERMISSOES-ASSINATURAS-FIRESTORE.txt e acrescente o bloco nas regras EXISTENTES de salamulti.\nNão altere paee-3fea6, Storage ou Realtime Database para esta melhoria.\nDepois, publique a pasta completa no Netlify, aguarde Published e use Ctrl + Shift + R.\nO assistente NÃO aplicou regras nem publicou no Netlify.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text((ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 56:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 56 — PESSOAS ADICIONAIS PARA ASSINAR\nEm PEI, PAEE, Diagnóstica, Relatório e Histórico, use Outras pessoas que assinam → Adicionar pessoa para assinar.\nPreencha nome e cargo/função. A imagem é opcional; sem imagem, o documento mantém espaço para assinatura manual.\nPermite incluir pedagoga, direção, pais e outros responsáveis, preservando os campos originais.\nSalve cada documento ou a ficha do Histórico para incluir também nas exportações pela lista e por Exportar Documentos.\nAs assinaturas adicionais são próprias de cada documento. Excluir uma pessoa deste preenchimento não apaga a biblioteca.\nNÃO há novas regras de Firebase nesta etapa. Se as permissões da etapa 55 já foram publicadas, não precisa atualizá-las novamente.\nPacote cumulativo com todas as melhorias anteriores. Publique a pasta completa no Netlify, aguarde Published e use Ctrl + Shift + R.\nO assistente não publicou no Netlify nem alterou dados reais.\n\n'+texto[fim:]
        guia.write_text(texto)
        nota='ETAPA 56: se as permissões de assinaturas da etapa 55 já foram publicadas, NÃO precisa alterar o Firebase novamente. O guia abaixo é mantido apenas para quem ainda não habilitou a biblioteca.\n\n'
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text(nota+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text().replace('etapa 55.','etapa 56.'))
    if args.etapa == 57:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 57 — CAMPOS DE ASSINATURA PADRONIZADOS\nToda pessoa adicionada em PEI, PAEE, Diagnóstica, Relatório e Histórico usa nome e cargo lado a lado, botões de imagem e prévia abaixo do nome.\nO Relatório não tem mais o bloco fixo de coordenação nem o campo separado de coordenação na Identificação.\nA coordenação preenchida nos relatórios antigos é preservada na lista de pessoas com nome, cargo e imagem, sem duplicar assinaturas.\nSalve normalmente para confirmar a atualização do documento. Nenhuma conversão foi gravada automaticamente no banco.\nSem nova alteração de Firebase. As permissões de assinaturas já publicadas continuam suficientes.\nPacote cumulativo: inclui todas as melhorias anteriores. Publique a pasta completa no Netlify, aguarde Published e use Ctrl + Shift + R.\nO assistente não publicou no Netlify nem alterou dados reais.\n\n'+texto[fim:]
        guia.write_text(texto)
        nota='ETAPA 57: não há nova alteração de Firebase para quem já publicou as permissões das assinaturas. O guia abaixo é apenas para quem ainda não habilitou a biblioteca.\n\n'
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text(nota+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text().replace('etapa 55.','etapa 57.'))
    if args.etapa == 58:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 58 — AVISO DE NOVA MENSAGEM NO CHAT\nAviso pequeno no canto inferior esquerdo, com autor e trecho da nova mensagem. Fecha após 3 segundos; clicar abre o chat.\nAvisa mensagens de outras pessoas enquanto você usa o site, com o chat fechado ou lendo mensagens anteriores.\nNão avisa histórico inicial, mensagens próprias, edições, exclusões ou repetição da conexão. Se já estiver vendo o fim da conversa, não repete o aviso.\nMensagens em sequência são agrupadas, reiniciando os 3 segundos a partir da última chegada.\nO aviso não marca a mensagem como lida. Anexos são indicados pelo nome do arquivo.\nSem novas regras de Firebase. Inclui as assinaturas padronizadas e todas as melhorias anteriores.\nPublique a pasta completa no Netlify, aguarde Published e use Ctrl + Shift + R. O assistente não publicou no Netlify.\n\n'+texto[fim:]
        guia.write_text(texto)
        nota='ETAPA 58: não há nova alteração de Firebase. Quem já publicou as permissões das assinaturas não precisa repeti-las. O guia abaixo é apenas para quem ainda não habilitou a biblioteca.\n\n'
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text(nota+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text().replace('etapa 55.','etapa 58.'))
    if args.etapa == 59:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 59 — NOTIFICAÇÕES DO NAVEGADOR\nNo chat, clique em 🔔 → Ativar notificações → Permitir. Cada professor ativa para sua conta e navegador.\nAvisa novas mensagens em outra aba ou programa enquanto o Diário permanecer aberto, conectado e com sessão ativa.\nNão envia notificações com o site ou navegador fechado. A duração do aviso é controlada pelo navegador e sistema.\nO aviso externo não mostra nomes nem texto da conversa; clicar abre o chat. No site, permanece o aviso de 3 segundos.\nNão requer novas regras de Firebase. Pacote cumulativo com todas as melhorias anteriores.\nPublique a pasta completa no Netlify, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 59: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 60:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 60 — TOTAIS DO ALUNO E ATALHOS DE FALTA\nNa identificação, ao lado do turno, consulte Atendimentos previstos/ofertados, Faltas (F) e Justificadas (J).\nO total ofertado corresponde aos relatos salvos, inclusive faltas e justificadas. F/J são contados por data na Frequência, em todos os turnos.\nUse Selecionar período para aplicar duas datas ou voltar a Todo o histórico. Atualizar faltas refaz a consulta.\nAo lado do título do relato, Falta e Falta justificada preenchem o texto, sem salvar automaticamente. Atendimento desmarca o tipo sem apagar o texto.\nAo salvar F/J, o relato e a Frequência são gravados juntos. Semana ausente, sobreposta ou alterada exige conferência antes de salvar.\nTexto existente e marcação diferente pedem confirmação para substituir. Não altera relatos antigos nem a regra das exportações.\nInclui notificações do navegador: Chat → sino → Ativar notificações → Permitir. O Diário precisa permanecer aberto e conectado.\nNão requer novas regras de Firebase. Pacote cumulativo com todas as melhorias anteriores.\nPublique a pasta completa no Netlify, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 60: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 61:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 61 — FJ E HISTÓRICO AUTOMÁTICO NA AGENDA\nAlunos do Dia e Frequência usam P = Presente, F = Falta e FJ = Falta justificada. Sem atendimento pedagógico permanece.\nFJ substitui visualmente o antigo J; os dados existentes são preservados.\nNa agenda, F/FJ gravam a Frequência e um relato de ausência na data selecionada, em uma única transação.\nCliques repetidos e dois horários no mesmo dia não duplicam o registro automático. A ficha usa o mesmo registro de ausência.\nCorrigir F para FJ atualiza esse registro; P/SAP podem removê-lo após confirmação. Relatos com texto próprio são protegidos.\nMantém os totais previstos/ofertados com faltas incluídas, o filtro por período, assinaturas e notificações do navegador.\nNão requer novas regras de Firebase. Pacote cumulativo com todas as melhorias anteriores.\nExtraia o ZIP, publique a pasta que contém index.html no Netlify, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 61: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 62:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 62 — FICHA COMPACTA E UNIFICADA\nIdentificação, escola e horários vêm antes da Visão geral, no mesmo bloco.\nEspaços entre títulos, campos e informações foram reduzidos; o celular preserva campos maiores para toque.\nA mensagem de cadastro arquivado foi removida desta tela. O arquivamento e os dados permanecem preservados.\nInclui P/F/FJ, histórico automático das ausências pela agenda, totais por período e todas as melhorias anteriores.\nInclui popup do chat de 3 segundos e notificações do navegador: Chat → sino → Ativar notificações → Permitir.\nNotificações externas exigem Diário aberto, autenticado e conectado.\nNão requer novas regras de Firebase.\nExtraia o ZIP e publique a pasta que contém index.html no Netlify. Aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 62: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 63:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 63 — MENU LATERAL DA FICHA\nO menu Nesta ficha oferece atalhos locais para identificação, escola, horários, visão geral, metas, laudo, responsáveis, registro, assinaturas e histórico.\nNo computador acompanha a rolagem; no celular abre e recolhe sem cobrir os campos.\nNavegar pelo menu não salva, troca de aluno nem apaga o rascunho.\nPacote cumulativo: ficha compacta, P/F/FJ, histórico automático das faltas, totais por período e avisos do chat estão incluídos.\nNotificações do navegador continuam exigindo ativação no sino do chat e Diário aberto e conectado.\nSem novas regras de Firebase. Publique a pasta completa com index.html no Netlify, aguarde Published e atualize com Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 63: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 64:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 64 — FREQUÊNCIA ANUAL NO RELATÓRIO\nEm Identificação do Relatório, use Preencher pela Frequência do Diário — ano vigente.\nSe solicitado, entre com a conta do Diário do mesmo e-mail. O vínculo do aluno é conferido pelo identificador.\nPrevistos = P + F + FJ + Sem atendimento pedagógico; realizados = P. Considera as datas de janeiro a dezembro do ano vigente.\nDias sem marcação ficam fora. Marcações antigas sem dia/data válida são informadas à parte. Datas duplicadas iguais não duplicam o total; conflitos exigem correção na Frequência.\nSubstituir números existentes exige confirmação. Depois de consultar, salve o Relatório para manter os totais e exportar.\nNão altera a regra de contagem dos outros documentos. Inclui menu lateral, ficha compacta, P/F/FJ, histórico automático de faltas e avisos do chat.\nNão requer novas regras de Firebase. Publique a pasta completa com index.html no Netlify, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 64: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 65:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 65 — DATA ATUAL E LOGO DO RELATÓRIO\nOs campos de data junto às assinaturas do Relatório e PEI saem com a data da exportação, no fuso de Brasília. O Histórico também usa a data atual.\nO local preenchido é preservado. Datas de nascimento, atendimentos e dados salvos não são alterados.\nSomente o Relatório exportado recebe a logo municipal já usada no PEI, centralizada no topo da primeira página, uma única vez.\nDOCX e ODT incluem data e imagem. Inclui o preenchimento anual do Relatório pela Frequência, menu lateral, avisos do chat e todas as melhorias anteriores.\nSem novas regras Firebase. Publique a pasta inteira com index.html no Netlify, aguarde Published e atualize com Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 65: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 66:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 66 — LOGO NOS DOCUMENTOS\nPAEE, Diagnóstica, Histórico de atendimentos, Questionário da família e relatório de Frequência recebem a logo municipal centralizada no início, somente na primeira página.\nPEI e Relatório mantêm a logo, sem duplicação. DOCX e ODT incorporam a imagem no próprio arquivo.\nA logo não altera o formulário, os dados salvos ou as assinaturas. Mantém a data final de emissão atual, preservando todas as demais datas.\nPacote cumulativo com menu lateral, ficha compacta, frequência anual no Relatório e avisos do chat.\nSem novas regras Firebase. Extraia o ZIP e publique a pasta inteira com index.html no Netlify, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 66: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 67:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 67 — CORREÇÃO DA LOGO EM EXPORTAÇÕES ANTIGAS\nO passo final da exportação HTML incorpora a logo municipal local mesmo se o conteúdo salvo não a possui.\nCorrige especialmente o PEI antigo/importado, pela ficha e por Exportar Documentos. Logos municipais reconhecidas são substituídas pela cópia local, evitando duplicação ou URL externa quebrada.\nPAEE, Diagnóstica, Histórico, Questionário da família, relatório de Frequência e Relatório mantêm os geradores com logo incorporada.\nDOCX e ODT: logo centralizada no início do corpo, sem cabeçalho repetido. A correção não regrava documentos no banco.\nPacote cumulativo, com data final de emissão, menu lateral e avisos do chat. Sem novas regras Firebase.\nPublique a pasta completa com index.html no Netlify, aguarde Published e use Ctrl + Shift + R antes de exportar um arquivo novo. Arquivos baixados anteriormente não mudam.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 67: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 68:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 68 — VOLTAR ALUNOS NO MENU\nNovo botão Voltar Alunos abaixo dos atalhos de Nesta ficha, mantendo o botão Voltar superior.\nUsa a mesma ação original e preserva a confirmação de rascunho não salvo. No celular fica dentro do menu recolhível.\nPacote cumulativo: correção das logos, data de emissão, frequência anual, menu lateral e avisos do chat estão incluídos.\nSem novas regras Firebase. Publique a pasta com index.html no Netlify, aguarde Published e atualize com Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 68: nenhuma nova regra de Firebase. Guia apenas para quem ainda não habilitou a biblioteca.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 69:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 69 — DOC. MODELOS\nNova aba antes de Exportar Documentos. Todos os professores podem cadastrar DOCX/PDF de até 10 MB e baixar modelos.\nCada autor exclui os próprios modelos; a conta administrativa pode excluir qualquer modelo. Arquivos mantêm o conteúdo original.\nANTES DE USAR: acrescente as permissões de Firestore E Storage de salamulti conforme GUIA-DOC-MODELOS-FIREBASE.txt.\nOs dois arquivos PERMISSOES-DOC-MODELOS são blocos de acréscimo: não substituem suas regras inteiras. Não altere Realtime Database nem paee-3fea6.\nO assistente não aplicou regras nem publicou o site. Depois das permissões, publique a pasta completa no Netlify, aguarde Published e use Ctrl + Shift + R.\nPacote cumulativo com todas as melhorias anteriores, correção das logos e avisos do chat.\n\n'+texto[fim:]
        guia.write_text(texto)
        for fonte,alvo in [('GUIA-DOCUMENTOS-MODELOS-FIREBASE.txt','GUIA-DOC-MODELOS-FIREBASE.txt'),('documentos-modelos-firestore-acrescimo.rules','PERMISSOES-DOC-MODELOS-FIRESTORE.txt'),('documentos-modelos-storage-acrescimo.rules','PERMISSOES-DOC-MODELOS-STORAGE.txt')]:
            (destino/alvo).write_text((ROOT/'producao'/fonte).read_text())
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 69: a biblioteca de assinaturas não exige nova atualização. Para Doc. Modelos, leia GUIA-DOC-MODELOS-FIREBASE.txt.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 70:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 70 — AUTOPREENCHIMENTO DOS QUATRO FORMULÁRIOS\nAbra PAEE, PEI, Relatório ou Diagnóstica pelo aluno no Diário. Dados compatíveis do cadastro completam somente campos vazios.\nNos formulários de documentos, mantenha o Diário conectado com o mesmo e-mail; se necessário, use Conectar ao Diário.\nNome, nascimento, escola, turma, período, laudo/NEE, município, CIDs, dias/horários e responsáveis/contatos são aproveitados quando disponíveis e compatíveis.\nPais e contatos ficam em campos próprios de identificação, também exportados; não entram na tabela de responsáveis por recursos do PAEE.\nConfira os dados e salve normalmente. A consulta não grava automaticamente nem substitui campos editados, pareceres ou avaliações.\nNão há novas regras Firebase. As permissões de Doc. Modelos da etapa 69 já aplicadas continuam suficientes. Os guias dessa biblioteca permanecem no pacote para quem ainda não a habilitou.\nPacote cumulativo com logos, data final de emissão, menu lateral, modelos e avisos do chat. Publique a pasta inteira com index.html, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        for fonte,alvo in [('GUIA-DOCUMENTOS-MODELOS-FIREBASE.txt','GUIA-DOC-MODELOS-FIREBASE.txt'),('documentos-modelos-firestore-acrescimo.rules','PERMISSOES-DOC-MODELOS-FIRESTORE.txt'),('documentos-modelos-storage-acrescimo.rules','PERMISSOES-DOC-MODELOS-STORAGE.txt')]:
            (destino/alvo).write_text('ETAPA 70: não repita permissões já aplicadas na etapa 69.\n\n'+(ROOT/'producao'/fonte).read_text())
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 70: nenhuma nova regra. A biblioteca de assinaturas já habilitada permanece suficiente.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa == 71:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'ETAPA 71 — REGISTRO RÁPIDO E MELHOR USO DA TELA\nEm Alunos do Dia, Registrar atendimento abre/recolhe relato, IA, humor e Salvar no histórico abaixo de cada aluno.\nUsa a data selecionada. Salvar grava no histórico da ficha; recolher/digitar não salva. Rascunhos ficam na sessão, por aluno/data/turno, e a saída da conta os limpa.\nP/F/FJ/SAP continuam pelos botões existentes. Salvar um relato com ausência marcada pede confirmação e preserva o histórico já personalizado.\nDiário/ficha usam melhor as laterais no computador; os quatro formulários têm espaços compactos e controles maiores no celular. A formatação das exportações não mudou.\nSem novas regras Firebase. As permissões já publicadas de Doc. Modelos continuam suficientes; seus guias permanecem apenas para quem ainda não habilitou a biblioteca.\nPacote cumulativo: autopreenchimento, logos, data final de emissão, modelos, menu e avisos do chat preservados. Publique a pasta completa, aguarde Published e use Ctrl + Shift + R.\n\n'+texto[fim:]
        guia.write_text(texto)
        for fonte,alvo in [('GUIA-DOCUMENTOS-MODELOS-FIREBASE.txt','GUIA-DOC-MODELOS-FIREBASE.txt'),('documentos-modelos-firestore-acrescimo.rules','PERMISSOES-DOC-MODELOS-FIRESTORE.txt'),('documentos-modelos-storage-acrescimo.rules','PERMISSOES-DOC-MODELOS-STORAGE.txt')]:
            (destino/alvo).write_text('ETAPA 71: não repita permissões já aplicadas na etapa 69.\n\n'+(ROOT/'producao'/fonte).read_text())
        (destino/'PERMISSOES-ASSINATURAS-FIRESTORE.txt').write_text('ETAPA 71: nenhuma nova regra.\n\n'+(ROOT/'producao'/'GUIA-ASSINATURAS-FIRESTORE.txt').read_text())
    if args.etapa in (72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        inicio=texto.index('ATENÇÃO — QUESTIONÁRIO DA FAMÍLIA')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'''ETAPA 72 — DOCUMENTOS PREENCHIDOS ONLINE
Na aba Doc. Modelos, use Preencher documentos online ou Preencher online nos sete modelos reconhecidos. O formulário usa os modelos enviados; não converte automaticamente qualquer arquivo cadastrado pela equipe.
Selecione o aluno, confira os dados compatíveis, complete os campos e escolha as assinaturas da biblioteca. Nome e cargo são editáveis, com imagem opcional e espaço para assinatura manual.
Salvar documento na ficha cria uma versão privada em Documentos salvos deste aluno. O preenchimento não altera o cadastro nem a Frequência. As quantidades de faltas são manuais.
Com a opção de cópia marcada, cada página vira uma imagem em Imagens do laudo (fotos ou digitalizações), com nome, data e página. PDF e imagens usam a mesma paginação; o DOCX é editável e pode paginar diferente no Word.
O PDF original de uso de imagem também está disponível como DOCX editável. Os modelos originais da biblioteca continuam disponíveis para baixar.
Não exige novas regras Firebase: utiliza as subcoleções privadas já existentes sob alunos e a biblioteca de assinaturas já liberada. Não repita permissões já aplicadas.
Pacote cumulativo, incluindo registro rápido, formulários compactos, autopreenchimento, logos e avisos do chat. Publique a pasta completa, aguarde Published e use Ctrl + Shift + R.

'''+texto[fim:]
        guia.write_text(texto)
        for fonte,alvo in [('GUIA-DOCUMENTOS-MODELOS-FIREBASE.txt','GUIA-DOC-MODELOS-FIREBASE.txt'),('documentos-modelos-firestore-acrescimo.rules','PERMISSOES-DOC-MODELOS-FIRESTORE.txt'),('documentos-modelos-storage-acrescimo.rules','PERMISSOES-DOC-MODELOS-STORAGE.txt'),('GUIA-ASSINATURAS-FIRESTORE.txt','PERMISSOES-ASSINATURAS-FIRESTORE.txt')]:
            (destino/alvo).write_text('ETAPA 72: nenhuma regra nova; não repita permissões já aplicadas.\n\n'+(ROOT/'producao'/fonte).read_text())
    if args.etapa in (73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text(guia.read_text().replace('ETAPA 72 — DOCUMENTOS PREENCHIDOS ONLINE','ETAPA 73 — DADOS DO DIÁRIO E TOTAIS DO ANO VIGENTE').replace('As quantidades de faltas são manuais.','Nos termos com contagens, Faltas vem de F e dias de atendimento de P + F + FJ, de 01/01 do ano vigente até hoje. Sem atendimento pedagógico não entra nessas contagens. Datas repetidas em turnos distintos contam uma vez. As quantidades continuam editáveis. Use Atualizar dados do Diário para consultar novamente; versões salvas só mudam mediante atualização explícita. Professor vem do cadastro/nome da conta; o responsável pode ser escolhido entre os contatos do aluno.'))
        for alvo in ('GUIA-DOC-MODELOS-FIREBASE.txt','PERMISSOES-DOC-MODELOS-FIRESTORE.txt','PERMISSOES-DOC-MODELOS-STORAGE.txt','PERMISSOES-ASSINATURAS-FIRESTORE.txt'):
            arq=destino/alvo
            arq.write_text(arq.read_text().replace('ETAPA 72:','ETAPA 73:'))
    if args.etapa in (74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 73 — DADOS DO DIÁRIO E TOTAIS DO ANO VIGENTE','ETAPA 74 — ALERTAS DE FREQUÊNCIA E TEXTOS JUSTIFICADOS')
        texto=texto.replace('Não exige novas regras Firebase: utiliza as subcoleções privadas já existentes sob alunos e a biblioteca de assinaturas já liberada. Não repita permissões já aplicadas.','ATENÇÃO: antes de publicar esta etapa, acrescente as permissões dos critérios de alertas no Firestore de salamulti. Siga GUIA-ALERTAS-FREQUENCIA-FIREBASE.txt e PERMISSOES-ALERTAS-FREQUENCIA-FIRESTORE.txt. Preserve todas as regras atuais.')
        texto=texto.replace('PARA PUBLICAR','ALERTAS DE FREQUÊNCIA\nNa aba Frequência, configure o período móvel (60 dias), F seguidas (3) ou F acumuladas (7). FJ e SAP não somam nem quebram a sequência; P quebra. Nomes destacados indicam pendência até registrar a providência. Encaminhamentos têm histórico, assinaturas, impressão, DOCX/PDF e cópias opcionais das páginas na ficha. Imprimir/exportar não encerra o alerta. Nenhuma mensagem é enviada automaticamente.\nTextos dos parágrafos também são justificados nas páginas PDF/imagem dos modelos online; títulos e assinaturas mantêm alinhamento próprio.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
        (destino/'GUIA-ALERTAS-FREQUENCIA-FIREBASE.txt').write_text((ROOT/'producao/GUIA-ALERTAS-FREQUENCIA-FIREBASE.txt').read_text())
        (destino/'PERMISSOES-ALERTAS-FREQUENCIA-FIRESTORE.txt').write_text((ROOT/'producao/alertas-frequencia-firestore-acrescimo.rules').read_text())
        for alvo in ('GUIA-DOC-MODELOS-FIREBASE.txt','PERMISSOES-DOC-MODELOS-FIRESTORE.txt','PERMISSOES-DOC-MODELOS-STORAGE.txt','PERMISSOES-ASSINATURAS-FIRESTORE.txt'):
            arq=destino/alvo
            linhas=arq.read_text().splitlines()
            linhas[0]='ETAPA 74: estas permissões antigas não precisam ser repetidas. O NOVO bloco dos alertas está em PERMISSOES-ALERTAS-FREQUENCIA-FIRESTORE.txt.'
            arq.write_text('\n'.join(linhas)+'\n')
    if args.etapa in (75,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 74 — ALERTAS DE FREQUÊNCIA E TEXTOS JUSTIFICADOS','ETAPA 75 — MENU LATERAL DE ALUNOS')
        texto=texto.replace('PARA PUBLICAR','MENU LATERAL DE ALUNOS\nNa aba Alunos, use o menu lateral para localizar o cartão de cada aluno. Os nomes intermediários aparecem abreviados; a busca considera o nome completo. O menu acompanha conta, turno e filtro de alunos e é recolhível no celular. Não abre nem salva a ficha automaticamente.\nNão há regra nova nesta etapa. Se já publicou as regras completas dos alertas da etapa 74, não precisa repetir. Se ainda não publicou, siga o GUIA-ALERTAS-FREQUENCIA-FIREBASE.txt antes de usar os alertas.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa in (76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text(guia.read_text().replace('ETAPA 75 — MENU LATERAL DE ALUNOS','ETAPA 76 — MENU DE ALUNOS COMPACTO').replace('MENU LATERAL DE ALUNOS\n','MENU LATERAL DE ALUNOS\nFonte menor e menos espaço entre nomes, título e busca; caixa mais baixa e rolagem interna quando necessária. Sem novas permissões em relação à etapa 74.\n',1))
    if args.etapa in (77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text(guia.read_text().replace('ETAPA 76 — MENU DE ALUNOS COMPACTO','ETAPA 77 — VOLTAR AO TOPO').replace('MENU LATERAL DE ALUNOS\n','MENU LATERAL DE ALUNOS\nO botão Voltar ao topo fica abaixo da caixa, fora da rolagem interna dos nomes, e acompanha o menu. Retorna ao início da página sem abrir ou salvar fichas. Sem regras novas.\n',1))
    if args.etapa in (78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text(guia.read_text().replace('ETAPA 77 — VOLTAR AO TOPO','ETAPA 78 — DESTAQUE DO ALUNO LOCALIZADO').replace('MENU LATERAL DE ALUNOS\n','MENU LATERAL DE ALUNOS\nAo localizar um aluno pelo menu, o cartão inteiro recebe fundo amarelo suave. O destaque sai ao voltar ao topo (botão ou rolagem manual), escolher outro aluno, sair da aba ou abrir a ficha e retornar. Não altera dados nem o vermelho dos alertas de faltas.\n',1))
    if args.etapa in (79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text(guia.read_text().replace('ETAPA 78 — DESTAQUE DO ALUNO LOCALIZADO','ETAPA 79 — CARTÕES DE ALUNOS COMPACTOS').replace('MENU LATERAL DE ALUNOS\n','CARTÕES DE ALUNOS\nPrimeiro e último nome por extenso, nomes intermediários abreviados nos cartões. Nome completo ao passar o mouse e ao abrir a ficha. Espaços compactos, botões alinhados e texto à esquerda. Dados, nomes salvos e documentos exportados preservados; não há regras novas.\n\nMENU LATERAL DE ALUNOS\n',1))
    if args.etapa in (80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text(guia.read_text().replace('ETAPA 79 — CARTÕES DE ALUNOS COMPACTOS','ETAPA 80 — NÚMERO CGM NO DIÁRIO').replace('PARA PUBLICAR','CGM DOS MEUS ALUNOS\nCampo Número CGM na Identificação do aluno. Para preencher em lote, use Alunos > Preencher CGMs dos meus alunos. Selecione seu CSV privado, confira os nomes/números e salve as linhas selecionadas. Consulta somente a conta conectada; não cria cadastros, não aproxima nomes e não substitui CGM existente sem seleção e autorização explícita. Nomes ambíguos/não encontrados/duplicidades são bloqueados. O pacote NÃO contém a lista pessoal dos alunos; os dados devem vir do arquivo privado do professor. Nenhuma regra nova.\n\nPARA PUBLICAR',1))
    if args.etapa in (81,82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 80 — NÚMERO CGM NO DIÁRIO','ETAPA 81 — CGM AO LADO DO NOME')
        inicio=texto.index('CGM DOS MEUS ALUNOS\n')
        fim=texto.index('PARA PUBLICAR',inicio)
        texto=texto[:inicio]+'CGM MANUAL\nO campo Número CGM fica à direita do nome na Identificação do aluno no computador; no celular aparece abaixo do nome. Preencha e use Salvar na ficha. O botão de importação foi retirado da tela. Nenhum número foi importado automaticamente. Depois de salvo no Diário, o CGM preenche o campo vazio do Relatório vinculado ao aluno e sai no documento exportado; campos já preenchidos no formulário são preservados. Não há regras novas.\n\n'+texto[fim:]
        guia.write_text(texto)
    if args.etapa in (82,83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text(guia.read_text().replace('ETAPA 81 — CGM AO LADO DO NOME','ETAPA 82 — SALVAR ALTERAÇÕES GERAL').replace('PARA PUBLICAR','SALVAR ALTERAÇÕES GERAL\nNovo botão no topo da Identificação, acima do CGM, com a mesma função do botão Salvar informações. Salva os dados cadastrais da ficha, incluindo CGM. O botão original foi mantido; os dois respeitam o bloqueio durante a gravação e a mesma validação. Não registra relatos de atendimento nem altera formulários separados. Sem permissões novas.\n\nPARA PUBLICAR',1))
    if args.etapa in (83,84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 82 — SALVAR ALTERAÇÕES GERAL','ETAPA 83 — BIBLIOTECA PRIVADA DE TRECHOS')
        texto=texto.replace('PARA PUBLICAR','TRECHOS FREQUENTES\nUse o botão Trechos ao lado da IA ou nos campos de texto compatíveis, inclusive nome da escola, cidade e nome do professor. Cadastre título e conteúdo, busque, edite, exclua ou insira no cursor/seleção. A biblioteca é privada por conta e compartilhada com os formulários pelo acesso do Diário. Quando necessário, entre com a mesma conta do Diário na janela. O restante do campo é preservado. Use Salvar no documento para gravar o preenchimento. Os textos já inseridos não dependem do cadastro original.\nPERMISSÃO NOVA: o bloco bibliotecaTrechos deve estar publicado no Firestore do projeto salamulti. Se já substituiu as regras completas revisadas desta etapa, não repita a alteração. Leia GUIA-TRECHOS-FIREBASE.txt. Storage e o projeto paee-3fea6 não precisam de alteração.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
        for fonte,alvo in [('GUIA-TRECHOS-FIREBASE.txt','GUIA-TRECHOS-FIREBASE.txt'),('trechos-firestore-acrescimo.rules','PERMISSOES-TRECHOS-FIRESTORE.txt')]:
            shutil.copyfile(ROOT/'producao'/fonte,destino/alvo)
    if args.etapa in (84,85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 83 — BIBLIOTECA PRIVADA DE TRECHOS','ETAPA 84 — MANUAL DE USO E PERGUNTAS FREQUENTES')
        texto=texto.replace('PARA PUBLICAR','MANUAL E DÚVIDAS\nNova aba no Diário com manual passo a passo, perguntas frequentes por assunto, busca, imagens fictícias ampliáveis e impressão completa. O mapa de dependências explica o que preencher/salvar antes de cada tarefa. A ajuda pode abrir em outra aba; há links nos quatro formulários e no login. Conteúdo estático de consulta, sem novas permissões Firebase. Não altera preenchimentos nem modelos de exportação.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa in (85,86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 84 — MANUAL DE USO E PERGUNTAS FREQUENTES','ETAPA 85 — TAMANHO DA FONTE NA TELA')
        texto=texto.replace('PARA PUBLICAR','TAMANHO DA FONTE NA TELA\nControles A−, percentual, A+ e Padrão no canto superior direito do Diário e das páginas principais dos formulários. De 85% a 130%, em passos de 5%; Padrão retorna a 100%. A preferência é guardada neste navegador e não altera cadastros. Textos, menus e cartões reorganizam a visualização.\nA preferência não modifica modelos de exportação: impressão usa tamanho padrão e a geração em lote ignora o ajuste visual. Partes Word e imagens do Relatório DOCX e páginas dos sete termos foram comparadas em 100% e 130%. Nenhuma regra Firebase nova.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa in (86,87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 85 — TAMANHO DA FONTE NA TELA','ETAPA 86 — PLANNER E FREQUÊNCIA SEM BOTÕES DESNECESSÁRIOS')
        texto=texto.replace('PARA PUBLICAR','PLANNER E FREQUÊNCIA\nOs nomes das semanas da Frequência não oferecem Trechos. Os campos diários do Planner não oferecem IA nem Trechos. Edição das semanas, controles de data/remoção e salvamento automático do planejamento foram mantidos. As ferramentas continuam nos demais campos compatíveis. O pacote preserva o ajuste de fonte, o Manual como última aba, chat, notificações e exportações anteriores. Nenhuma regra Firebase nova.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa in (87,88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 86 — PLANNER E FREQUÊNCIA SEM BOTÕES DESNECESSÁRIOS','ETAPA 87 — ÚLTIMO REGISTRO NA AGENDA')
        texto=texto.replace('PARA PUBLICAR','ÚLTIMO REGISTRO NO ATENDIMENTO RÁPIDO\nAo expandir Registrar atendimento em Alunos do Dia, o bloco mostra data e texto do último registro salvo até a data selecionada. Quando há vários na mesma data, usa o mais recente pelo horário de criação disponível. F/FJ/SAP são identificados quando presentes. Textos longos têm Ver relato completo e Recolher relato. É apenas consulta: não preenche o novo relato, não grava no histórico e não altera a frequência.\nA consulta confere o vínculo do aluno e a conta, descarta respostas de contextos antigos e distingue falta de histórico de falha de conexão. Depois de salvar um novo relato, a referência é atualizada nos blocos abertos daquele aluno. Nenhuma regra Firebase nova.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa in (88,89,90,91,92,93,94,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115):
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 87 — ÚLTIMO REGISTRO NA AGENDA','ETAPA 88 — RECOLHER ATENDIMENTO APÓS SALVAR')
        texto=texto.replace('PARA PUBLICAR','RECOLHIMENTO APÓS SALVAR\nAo confirmar Salvar no histórico, o bloco Registrar atendimento se recolhe automaticamente. Se houver erro ou confirmação pendente, permanece aberto com o texto preservado. Ao reabrir, consulta novamente o último registro. As demais melhorias e as exportações foram preservadas. Nenhuma regra Firebase nova.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 89:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 88 — RECOLHER ATENDIMENTO APÓS SALVAR','ETAPA 89 — BANCO DE METAS')
        texto=texto.replace('PARA PUBLICAR','BANCO DE METAS\n399 metas adaptáveis em sete áreas e três etapas, com consulta às 48 páginas originais, apoios, frases e exemplos. Salvar cria uma cópia individual na ficha do aluno.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 90:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 89 — BANCO DE METAS','ETAPA 90 — CHECK-LIST DE DOCUMENTOS')
        texto=texto.replace('PARA PUBLICAR','CHECK-LIST\nLista privada por aluno: PAEE, Diagnóstica, Relatório final e SERE. Períodos de 7, 15 e 30 dias e marcação manual. Novas exportações dos três formulários e do assistente marcam o Check-list; SERE é manual. Exportações antigas não são recuperadas. Confira a pasta Downloads. Banco de Metas e Check-list usam as permissões existentes das subcoleções do aluno; nenhuma regra Firebase nova nesta atualização. Manual e dúvidas continua como última aba.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 91:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 90 — CHECK-LIST DE DOCUMENTOS','ETAPA 91 — REMOÇÃO DO BANCO DE METAS')
        inicio=texto.index('BANCO DE METAS\n')
        fim=texto.index('CHECK-LIST\n',inicio)
        texto=texto[:inicio]+texto[fim:]
        texto=texto.replace('Banco de Metas e Check-list usam','O Check-list usa')
        texto=texto.replace('PARA PUBLICAR','REMOÇÃO DO BANCO DE METAS\nA aba Banco de Metas e seus arquivos de consulta foram removidos. As metas individuais já salvas nas fichas e o Check-list permanecem disponíveis. Não altera dados existentes, formulários nem exportações.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 92:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 91 — REMOÇÃO DO BANCO DE METAS','ETAPA 92 — CALENDÁRIO LETIVO DE CAMBÉ')
        texto=texto.replace('PARA PUBLICAR','CALENDÁRIO LETIVO DE CAMBÉ — 2026\nBotão abaixo de Voltar ao topo no menu dos alunos. Abre em outra aba uma versão digital de consulta baseada no calendário enviado, com meses, legenda, identificação das datas e impressão. O Check-list permanece e o Banco de Metas continua removido. Nenhuma regra Firebase nova.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 93:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 92 — CALENDÁRIO LETIVO DE CAMBÉ','ETAPA 93 — FILTRO DE ALUNOS POR SÉRIE')
        texto=texto.replace('PARA PUBLICAR','FILTRO POR SÉRIE\nFiltro ao lado de Mostrar alunos, combinável com situação e turno. Campo Turma / Série do perfil com seleção de 1º a 5º. Valores anteriores são preservados e reconhecidos quando compatíveis, como 3º ano A. Nenhuma migração de dados nem alteração de regras Firebase.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 94:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 93 — FILTRO DE ALUNOS POR SÉRIE','ETAPA 94 — FILTROS NAS LISTAS DOS FORMULÁRIOS')
        texto=texto.replace('PARA PUBLICAR','FILTROS NOS DOCUMENTOS\nSituação e série nas listas PAEE, PEI, Relatório e Diagnóstica do Diário e nos formulários independentes. Consulta ao perfil atual, com mesmo e-mail da sessão do Diário nos formulários separados. Documentos sem vínculo confirmado permanecem em Todos + Todas as séries. Check-list aceita situação e série; seleção para exportação ganha filtro por série. Não altera documentos ou regras Firebase.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 95:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 94 — FILTROS NAS LISTAS DOS FORMULÁRIOS','ETAPA 95 — DATA DE EMISSÃO OPCIONAL')
        texto=texto.replace('PARA PUBLICAR','DATA DE EMISSÃO\nCampo opcional no Diário e formulários, também nas janelas de termos, encaminhamentos e exportação em lote. Em branco usa o dia atual de São Paulo; permite datas anteriores e futuras. Usar data de hoje restaura o padrão. A escolha vale para as cópias dessa página e não altera nascimento, avaliações, registros, períodos de frequência ou datas reais de gravação. Nenhuma regra Firebase nova.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 96:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 95 — DATA DE EMISSÃO OPCIONAL','ETAPA 96 — DATA SOMENTE AO EXPORTAR OU IMPRIMIR')
        texto=texto.replace('Campo opcional no Diário e formulários, também nas janelas de termos, encaminhamentos e exportação em lote.','A opção não fica mais no topo do Diário ou dos formulários. Surge ao exportar ou imprimir, ou dentro do assistente Exportar Documentos.')
        texto=texto.replace('A escolha vale para as cópias dessa página e não altera nascimento','Cada exportação individual inicia com a data do dia. A escolha vale para a geração e não altera nascimento')
        guia.write_text(texto)
    if args.etapa >= 97:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 96 — DATA SOMENTE AO EXPORTAR OU IMPRIMIR','ETAPA 97 — CIDADE E DATA POR EXTENSO')
        texto=texto.replace('PARA PUBLICAR','CIDADE E DATA NOS DOCUMENTOS\nOs documentos exportados/impressos apresentam apenas cidade e data por extenso, sem o rótulo Data de emissão. Exemplo: Cambé, 18 de dezembro de 2026. A escolha da data continua somente na ação de exportar/imprimir. Nenhuma alteração de regras Firebase.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 98:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 97 — CIDADE E DATA POR EXTENSO','ETAPA 98 — EXCLUSÃO DEFINITIVA DO ALUNO')
        aviso='IMPORTANTE — NOVAS REGRAS PARA A EXCLUSÃO\nEsta etapa precisa das regras revisadas do Cloud Firestore do projeto salamulti. Antes de aplicar, copie as regras atuais do console para comparar e preservar alterações externas. Sem a liberação, a nova função bloqueia o início da exclusão e não apaga dados. Não altere Storage, Realtime Database ou as regras do projeto paee-3fea6 nesta etapa.\n\n'
        texto=aviso+texto
        texto=texto.replace('PARA PUBLICAR','EXCLUIR CADASTRO\nBotão na ficha, ao lado de Salvar Alterações Geral. Exige conta dos formulários, conferência, nome completo e confirmação explícita. Remove dados e documentos vinculados nos dois projetos. Não há desfazer; exclusão com falha pode ser retomada. Arquivar continua separado e reversível.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 99:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 98 — EXCLUSÃO DEFINITIVA DO ALUNO','ETAPA 99 — FORMATAÇÃO DA PROVIDÊNCIA')
        texto=texto.replace('PARA PUBLICAR','FORMATAÇÃO DA PROVIDÊNCIA\nCampo Providência adotada com MAIÚSCULAS, Sublinhado, Marca-texto amarelo e Limpar formatação. Estilos preservados ao registrar/reabrir, na prévia, impressão, PDF e DOCX. IA e Trechos continuam disponíveis. Nenhuma regra Firebase nova para esta melhoria; a exclusão da etapa 98 ainda depende das regras específicas já entregues.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 100:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 99 — FORMATAÇÃO DA PROVIDÊNCIA','ETAPA 100 — CONEXÃO E REVISÃO COM IA')
        texto=texto.replace('PARA PUBLICAR','CONEXÃO E REVISÃO COM IA\nUse Conectar IA se necessário e depois Gerar sugestão. A conexão não envia o texto. Revisão compatível com outros formatos de resposta do Puter e mensagens específicas para sessão, limite de uso e conexão. Nenhuma regra Firebase nova para esta melhoria. Testes com serviço simulado; o acesso real depende da conta Puter e deve ser confirmado no navegador.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 101:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 100 — CONEXÃO E REVISÃO COM IA','ETAPA 101 — MODELO EXPLÍCITO DA IA')
        texto=texto.replace('PARA PUBLICAR','MODELO DA IA\nAs chamadas usam gpt-4.1-mini explicitamente no Puter, sem depender do modelo padrão. Inclui revisão dos campos e consultas auxiliares CID. Não exige novas regras Firebase. Disponibilidade e limites dependem da conta Puter; validação real após publicar.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 102:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 101 — MODELO EXPLÍCITO DA IA','ETAPA 102 — IA DO DIÁRIO COMO NOS FORMULÁRIOS')
        texto=texto.replace('PARA PUBLICAR','IA DO RELATO NO DIÁRIO\nMelhorar com IA abre a mesma janela dos formulários: comparar original, conectar, gerar, aplicar sugestão ou manter texto. Sem substituição automática. Preserva a proteção de contexto, texto modificado e salvamento. Nenhuma regra Firebase nova.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 103:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 102 — IA DO DIÁRIO COMO NOS FORMULÁRIOS','ETAPA 103 — ORGANIZAÇÃO PRIVADA DAS TURMAS')
        texto='TURMAS — REGRA FIREBASE NECESSÁRIA\nAntes de usar a aba, acrescente o bloco turmas-firestore-acrescimo.rules dentro do match principal das regras atuais de Cloud Firestore salamulti. Preserve todas as regras existentes. Não altere Storage ou paee-3fea6. A regra é entregue separadamente; o ZIP do Netlify não a publica.\n\n'+texto
        texto=texto.replace('PARA PUBLICAR','TURMAS\nAba após Frequência, exclusiva da conta Rodrigo que administra os comunicados. Organização por semana, 24 vagas sem repetir alunos, gravação explícita em Salvar organização. A grade de atendimento e a frequência não são alteradas.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 104:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 103 — ORGANIZAÇÃO PRIVADA DAS TURMAS','ETAPA 104 — VERSÕES ANUAIS, TURMAS FIXAS E TRANSFERÊNCIA')
        texto=texto.replace('Organização por semana, 24 vagas sem repetir alunos','Organização fixa, 24 vagas sem repetir alunos')
        texto='ETAPA 104 — REGRAS ANTES DE USAR\nNo Cloud Firestore salamulti, acrescente turmas-fixas-firestore-acrescimo.rules às regras atuais, preservando as demais. No Cloud Firestore paee-3fea6, acrescente versoes-anuais-paee-acrescimo.rules às regras atuais. Os blocos são entregues separadamente. Não altere Storage ou Realtime Database. O ZIP do Netlify não publica regras Firebase.\n\n'+texto
        texto=texto.replace('PARA PUBLICAR','NOVAS FUNÇÕES\nPAEE, PEI, Diagnóstica e Relatório: seletor Ano / versão e Novo documento do mesmo aluno. Copia os dados da tela e mantém o anterior salvo. Informe o ano anterior caso ainda não esteja identificado. Assinaturas em imagem e sua data ficam em branco na nova versão. Exporte o ano escolhido. PEI somente importado em HTML permanece no histórico; precisa de formulário estruturado preenchido/salvo para cópias anuais editáveis.\nTurmas: fixa, sem semana. Recupera a organização semanal anterior para conferência e salvamento como fixa.\nExportar Documentos: Pacote de transferência, um aluno por ZIP, com cadastro, histórico completo de todos os anos, frequência, imagens/PDFs e todas as versões dos formulários salvos. Extraia e abra INDICE.html. Confirme documentos antigos sem vínculo antes de incluí-los. Confira as ocorrências no índice. Não altera nem transfere o cadastro automaticamente.\n\nPARA PUBLICAR',1)
        guia.write_text(texto)
    if args.etapa >= 105:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 104 — VERSÕES ANUAIS, TURMAS FIXAS E TRANSFERÊNCIA','ETAPA 105 — CORES DAS VAGAS EM TURMAS')
        texto='ETAPA 105 — CORES DAS VAGAS\nAmarelo suave identifica vaga com aluno e vermelho suave identifica vaga vazia. As cores mudam imediatamente ao selecionar ou retirar aluno. Nenhuma regra Firebase nova para as cores; continuam necessárias as regras da etapa 104 para Turmas fixas e versões anuais.\n\n'+texto
        guia.write_text(texto)
    if args.etapa >= 106:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 105 — CORES DAS VAGAS EM TURMAS','ETAPA 106 — FOLHA TIMBRADA COM IMAGENS E TABELAS')
        texto='ETAPA 106 — FOLHA TIMBRADA\nDoc. Modelos > Preencher documentos online > Folha Timbrada. Título, texto com formatação, inserção/remoção/tamanho de imagens e tabelas editáveis. Exporta Word e PDF, permite salvar/reabrir na ficha e arquivar páginas nas imagens do laudo. Cabeçalho extraído do arquivo enviado. Nenhuma regra Firebase nova para esta melhoria. As regras da etapa 104 continuam necessárias para Turmas fixas e versões anuais.\n\n'+texto
        guia.write_text(texto)
    if args.etapa >= 107:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 106 — FOLHA TIMBRADA COM IMAGENS E TABELAS','ETAPA 107 — ACESSO DIRETO À FOLHA TIMBRADA')
        texto='ETAPA 107 — FOLHA TIMBRADA VISÍVEL\nNa aba Doc. Modelos, clique em Folha Timbrada — preencher online. Botão direto para o modelo pronto, sem cadastrar arquivo na biblioteca. Catálogo com atualização sem cache. Após publicar o pacote, recarregue a página. Nenhuma regra Firebase nova.\n\n'+texto
        guia.write_text(texto)
    if args.etapa >= 108:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text().replace('ETAPA 107 — ACESSO DIRETO À FOLHA TIMBRADA','ETAPA 108 — CORREÇÃO DOS CLIQUES NO EDITOR')
        texto='ETAPA 108 — EDITOR DA FOLHA TIMBRADA\nCorrige o rótulo que acionava Negrito ao clicar no texto, nas células e nas imagens. Negrito, Itálico e Sublinhar agora respondem apenas ao botão/atalho solicitado. Mantém seleção, digitação, imagens e tabelas. Recarregue o site após publicar. Nenhuma regra Firebase nova.\n\n'+texto
        guia.write_text(texto)
    if args.etapa >= 109:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        texto=guia.read_text()
        texto='ETAPA 109 — QUESTIONÁRIO DA FAMÍLIA E CONTINUAÇÃO POSTERIOR\nAntes de publicar no Netlify, publique no Cloud Firestore do projeto salamulti as regras completas salamulti-questionario-rascunhos-completo.rules, entregues separadamente. Este arquivo substitui as orientações antigas do questionário listadas abaixo. Guarde uma cópia das regras atuais antes de substituir. Nenhuma alteração nova em paee-3fea6, Storage ou Realtime Database.\n\nNovos links: todos os itens do modelo enviado, com Sim, Não, Às vezes (parcial) e Não sei responder. Introdução preservada, sem quantidade de itens e sem o aviso repetido retirado. Rascunho automático após identificação e ciência, botão Salvar e continuar depois e retomada pelo mesmo link ativo, inclusive em outro aparelho. Aguarde a confirmação de salvamento antes de fechar. Uma aba por vez; alterações concorrentes são bloqueadas. O professor recebe apenas o envio final. Convites antigos mantêm seu modelo anterior; gere novo link para usar o novo modelo.\n\n'+texto
        guia.write_text(texto)
    if args.etapa >= 110:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text('ETAPA 110 — ESCOLHA DO ANO DOS DOCUMENTOS\nPAEE, PEI, Diagnóstica e Relatório: escolha o ano no cartão do aluno antes de abrir. Exportar Documentos: Ano para exportar, Todos os anos e Ano não informado; versões vinculadas podem ser reunidas em arquivos distintos. Histórico do Diário: Ano do histórico e Todos os anos, inclusive na exportação. Documentos sem ano permanecem identificados. As versões anteriores e a data de emissão são preservadas.\n\nEsta etapa não exige novas regras Firebase. Se as regras da etapa 109 já foram publicadas, mantenha-as. Envie a pasta com index.html ao Netlify e recarregue o site com Ctrl+Shift+R.\n\n'+guia.read_text())
    if args.etapa >= 111:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text('ETAPA 111 — EXCLUSÃO POR ANO, BASE 2026 E ANO OBRIGATÓRIO\nApós publicar no Netlify, recarregue com Ctrl+Shift+R. Na lista de cada formulário (PAEE, PEI, Diagnóstica e Relatório), clique em Atualizar documentos existentes para 2026 para corrigir os registros daquela conta. O botão considera documentos existentes até 14/12/2026 13:58:30 UTC e preserva os novos criados depois. Conteúdos distintos são mantidos em arquivos separados, mesmo quando ambos passam a ser de 2026. O pacote não altera os dados da nuvem antes de usar esse botão.\n\nSelecione o ano para excluir somente aquele documento; a confirmação informa o ano. No PEI, a cópia atual correspondente é removida junto quando vinculada. Cadastro e demais anos permanecem. Novos documentos e novas versões exigem informar o ano antes de salvar ou exportar, sem ano novo preenchido automaticamente. Nenhuma nova regra Firebase nesta etapa; mantenha as regras anuais e de rascunhos já publicadas.\n\n'+guia.read_text())
    if args.etapa >= 112:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text('ETAPA 112 — CORREÇÃO DA ATUALIZAÇÃO PARA 2026\nCorrige a comparação que podia indicar que todos os documentos haviam mudado durante a atualização, mesmo sem alteração real. A rotina preserva os conteúdos relidos dentro da transação e continua bloqueando mudanças de ano ou de vínculo. O ajuste dos documentos existentes para 2026 é feito automaticamente ao carregar a lista. Não exibe botão de correção, relatórios técnicos ou códigos de documentos. O seletor de ano permanece disponível.\n\nApós publicar, recarregue com Ctrl+Shift+R e abra a lista de cada formulário. Aguarde o carregamento: os documentos antigos passam a constar como 2026 automaticamente. Documentos já processados e novos documentos continuam preservados. Estas orientações substituem o procedimento manual da etapa 111. Não exige novas regras Firebase.\n\n'+guia.read_text())
    if args.etapa >= 113:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text('ETAPA 113 — GUIA ILUSTRADO DE CONEXÃO À IA\nNa aba Manual e dúvidas, use Como conectar à IA. Há opções de abrir o PDF em outra aba e baixar o manual de oito páginas. O assunto também aparece no índice, na busca e nas Perguntas frequentes. O mesmo guia está em manual-uso.html. A cópia publicada oculta os dados pessoais das capturas e não inclui imagens originais fora dos recortes. Nenhuma nova regra Firebase.\n\nApós enviar a pasta com index.html ao Netlify, recarregue o Diário com Ctrl+Shift+R.\n\n'+guia.read_text())
    if args.etapa >= 114:
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text('ETAPA 114 — MENSAGENS E AVISOS ANTIGOS\nNovo botão junto às abas permite reler mensagens fechadas e avisos confirmados pela própria conta, incluindo textos desativados. Releitura não cria recibos nem altera confirmações. Imagens continuam disponíveis enquanto a publicação estiver ativa; imagens desativadas seguem bloqueadas pelas regras existentes. Não exige novas regras Firebase.\n\n'+guia.read_text())
    if args.etapa >= 115:
        regra=(ROOT/'producao/professores-firestore-acrescimo.rules').read_text()
        (destino/'PERMISSOES-PROFESSORES-FIRESTORE.txt').write_text(regra)
        guia=destino/'LEIA-ME-PUBLICACAO.txt'
        guia.write_text('ETAPA 115 — AGENDA PRIVADA DE PROFESSORES\nAntes de usar, acrescente o bloco de PERMISSOES-PROFESSORES-FIRESTORE.txt DENTRO de match /databases/{database}/documents nas regras do Firestore salamulti. Preserve todas as regras atuais. Não substitua o arquivo inteiro por esse bloco. Não altera PAEE, Storage ou Authentication.\n\nPublique o site no Netlify e recarregue com Ctrl+Shift+R. A aba Professores aparece somente para rodrigofaustino@gmail.com (UID administrativo). Abra Importar lista de e-mails, cole o texto da lista do Authentication e clique Importar e-mails. Datas e códigos são ignorados; duplicados não apagam nomes. Depois use Editar nome. Esta é uma agenda manual, sem sincronização automática com Authentication. Remover um contato não remove a conta. Os e-mails não estão no código público do site.\n\n'+guia.read_text())


    guia=destino/'LEIA-ME-PUBLICACAO.txt'
    guia.write_text(guia.read_text().replace('até a etapa 33.',f'até a etapa {args.etapa}.'))
    if args.etapa >= 57:
        texto=guia.read_text()
        inicio=texto.index('ASSINATURAS\n',texto.index('DOCUMENTOS DOS PROFESSORES'))
        fim=texto.index('OBSERVAÇÕES',inicio)
        texto=texto[:inicio]+'ASSINATURAS\nUse Adicionar pessoa para assinar nos cinco documentos. No Relatório, coordenação e demais responsáveis ficam na lista de pessoas, sem campo fixo separado na Identificação. Nomes e imagens antigos são preservados ao abrir; salve para confirmar.\n\n'+texto[fim:]
        guia.write_text(texto)
    validar(destino)
    files={str(f.relative_to(destino)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(destino.rglob('*')) if f.is_file()}
    manifest={'versao':'etapa-'+str(args.etapa),'site':'https://saladerecursos.netlify.app/','commit_fonte':commit,'preparado_em':datetime.datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat(),'arquivos_sha256':files}
    (destino/'PUBLICACAO.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    with zipfile.ZipFile(arquivo_zip,'w',zipfile.ZIP_DEFLATED) as z:
        for arq in sorted(destino.rglob('*')):
            if arq.is_file():z.write(arq,Path('publicar-netlify')/arq.relative_to(destino))
    with zipfile.ZipFile(arquivo_zip) as z:
        if z.testzip():raise ValueError('Falha de integridade do ZIP.')
        for ref,digest in files.items():
            if hashlib.sha256(z.read('publicar-netlify/'+ref)).hexdigest()!=digest:raise ValueError('Arquivo divergente no ZIP: '+ref)
    print(json.dumps({'pasta':str(destino),'zip':str(arquivo_zip),'arquivos':len(files)+1,'bytes':arquivo_zip.stat().st_size,'sha256_zip':hashlib.sha256(arquivo_zip.read_bytes()).hexdigest()},indent=2))

if __name__=='__main__':main()
