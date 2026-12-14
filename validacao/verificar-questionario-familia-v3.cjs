'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),c={};c.window=c;
for(const f of ['questionario-familia-modelo.js','questionario-familia-modelo-v3.js','questionario-familia-documento.js'])vm.runInNewContext(fs.readFileSync(path.join(root,f),'utf8'),c);
const M=c.window.QuestionarioFamiliaModelos.atual;
assert.equal(M.itens.length,122);assert.equal(M.areas.length,9);assert.equal(new Set(M.itens.map(q=>q.id)).size,122);
assert.equal(c.window.QuestionarioFamiliaModelos.obter(2).itens.length,58);
assert.deepEqual(Object.values(M.opcoes),['Sim','Não','Às vezes (parcial)','Não sei responder']);
const d={responsavel:'Família fictícia',vinculo:'Responsável',ciencia:true,contexto:'',observacoes:'',respostas:{},observacoesPerguntas:{}};
assert.equal(M.validar(d),'');assert.equal(M.pendentes(M.itens,d).length,122);
assert.equal(Object.values(M.prepararRespostas(d)).every(v=>v===null),true);
for(const q of M.itens)d.respostas[q.id]='parcial';assert.equal(M.validar(d),'');
d.respostas.oralidade_0='observa';assert.ok(M.validar(d));d.respostas.oralidade_0='nao_sabe';assert.equal(M.validar(d),'');d.respostas.oralidade_0='sim';
d.observacoesPerguntas.numeros_4='Até 20';assert.equal(M.validar(d),'');
for(const versao of [2,3]){const model=c.window.QuestionarioFamiliaModelos.obter(versao),r={...d,versao,alunoId:'ficticio',respostas:Object.fromEntries(model.itens.map(q=>[q.id,versao===3?'parcial':'nao_sabe']))};const html=c.window.QuestionarioFamiliaDocumento.html({aluno:{id:'ficticio',nome:'Estudante fictício'},resposta:r});assert.ok(html.includes(model.itens.at(-1).pergunta));assert.ok(html.includes(versao===3?'Às vezes (parcial)':'Não sei'));}
console.log('Modelo v3: 122 itens, validação, opções, leitura v2 e exportação v2/v3 aprovadas.');
