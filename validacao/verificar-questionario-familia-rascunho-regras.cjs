'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const {initializeTestEnvironment,assertSucceeds,assertFails}=require('@firebase/rules-unit-testing');
const {doc,collection,getDoc,getDocs,setDoc,updateDoc,deleteDoc,writeBatch,runTransaction,serverTimestamp,Timestamp,setLogLevel}=require('firebase/firestore');setLogLevel('silent');
const c={firebase:{firestore:{FieldValue:{serverTimestamp}}}};c.window=c;
for(const file of ['questionario-familia-modelo.js','questionario-familia-modelo-v3.js','questionario-familia-rascunho.js'])new Function('window','firebase',fs.readFileSync(path.join(__dirname,'..',file),'utf8'))(c,c.firebase);
const M=c.QuestionarioFamiliaModelos.atual;
(async()=>{
 const env=await initializeTestEnvironment({projectId:'demo-colaboracao',firestore:{host:'127.0.0.1',port:8087,rules:fs.readFileSync(path.join(__dirname,'../producao/salamulti-questionario-rascunhos-completo.rules'),'utf8')}});let checks=0;
 const yes=async p=>{await assertSucceeds(p);checks++;},no=async p=>{await assertFails(p);checks++;};
 try{
  await env.clearFirestore();const a=env.authenticatedContext('a').firestore(),anon=env.unauthenticatedContext().firestore(),token='A'.repeat(43),convite={professorUid:'a',alunoId:'aluno-a',versao:3};
  await env.withSecurityRulesDisabled(async ctx=>{const db=ctx.firestore();await setDoc(doc(db,'alunos/aluno-a'),{professorUid:'a'});await setDoc(doc(db,'convitesFamilia/'+token),{...convite,apelido:'Exemplo fictício',periodo:'Ano fictício',ativa:true,expiraEm:Timestamp.fromMillis(Date.now()+86400000)});});
  function ref(p){return {_ref:doc(anon,p),collection:k=>({doc:id=>ref(p+'/'+k+'/'+id)}),async get(){const snap=await getDoc(this._ref);return {exists:snap.exists(),data:()=>snap.data()};}};}
  const adapter={collection:k=>({doc:id=>ref(k+'/'+id)}),runTransaction:fn=>runTransaction(anon,tx=>fn({get:async r=>{const s=await tx.get(r._ref);return {exists:s.exists(),data:()=>s.data()};},set:(r,d)=>tx.set(r._ref,d)}))};
  const draft='rascunhosFamilia/'+token,session=new c.RascunhoFamilia(adapter,token,convite,M),dados={responsavel:'Família fictícia',vinculo:'Responsável',contexto:'',observacoes:'',ciencia:true,respostas:{oralidade_0:'nao_sabe'},observacoesPerguntas:{oralidade_0:'Exemplo com apoio.'}};
  assert.equal(await session.carregar(),null);checks++;
  await yes(session.salvar(dados,1));assert.equal(session.revisao,1);checks++;
  const nova=new c.RascunhoFamilia(adapter,token,convite,M),salvo=await nova.carregar();assert.equal(salvo.etapa,1);assert.equal(salvo.dados.respostas.oralidade_0,'nao_sabe');assert.equal(salvo.dados.observacoesPerguntas.oralidade_0,'Exemplo com apoio.');checks+=3;
  await no(getDocs(collection(anon,'rascunhosFamilia')));await no(getDocs(collection(a,'rascunhosFamilia')));await no(getDocs(collection(anon,draft+'/areas')));
  const meta=(await getDoc(doc(anon,draft))).data();
  await no(updateDoc(doc(anon,draft),{responsavel:'Nome inválido sem revisão',atualizadoEm:serverTimestamp()}));
  await no(updateDoc(doc(anon,draft),{professorUid:'outro',revisao:2,atualizadoEm:serverTimestamp()}));
  await no(updateDoc(doc(anon,draft),{etapa:31,revisao:2,atualizadoEm:serverTimestamp()}));
  await no(updateDoc(doc(anon,draft),{ciencia:false,revisao:2,atualizadoEm:serverTimestamp()}));
  await no(updateDoc(doc(anon,draft),{extra:true,revisao:2,atualizadoEm:serverTimestamp()}));
  await no(deleteDoc(doc(anon,draft)));
  const ar=(await getDoc(doc(anon,draft+'/areas/oralidade'))).data();
  await no(setDoc(doc(anon,draft+'/areas/oralidade'),{...ar,atualizadoEm:serverTimestamp()}));
  async function adulterar(fn){const b=writeBatch(anon),ts=serverTimestamp(),r={...meta,revisao:2,atualizadoEm:ts},area={...ar,respostas:{...ar.respostas},observacoesPerguntas:{...ar.observacoesPerguntas},atualizadoEm:ts};fn(area);b.set(doc(anon,draft),r);b.set(doc(anon,draft+'/areas/oralidade'),area);return b.commit();}
  await no(adulterar(d=>d.respostas.oralidade_0='invalido'));await no(adulterar(d=>d.respostas.extra='sim'));await no(adulterar(d=>d.observacoesPerguntas.oralidade_0='x'.repeat(1001)));await no(adulterar(d=>delete d.respostas.oralidade_0));
  dados.respostas.oralidade_0='sim';await yes(nova.salvar(dados,2));await assert.rejects(()=>session.salvar(dados,1),/rascunho-conflito/);checks++;
  assert.equal((await getDoc(doc(anon,draft))).data().etapa,2);checks++;
  await yes(updateDoc(doc(a,'convitesFamilia/'+token),{ativa:false}));await no(getDoc(doc(anon,draft)));await no(nova.salvar(dados,3));await yes(updateDoc(doc(a,'convitesFamilia/'+token),{ativa:true}));
  // Envio real de 21 operações: documento, nove áreas, sentinela e limpeza dos dez documentos de rascunho.
  const b=writeBatch(anon),ts=serverTimestamp(),r={...convite,...dados,envioId:'a'.repeat(32),enviadoEm:ts};delete r.respostas;delete r.observacoesPerguntas;
  b.set(doc(anon,'respostasFamiliaCompletas/'+token),r);
  const respostas=M.prepararRespostas(dados);for(const area of M.areas){b.set(doc(anon,'respostasFamiliaCompletas/'+token+'/areas/'+area.key),{respostas:Object.fromEntries(area.itens.map(q=>[q.id,respostas[q.id]])),observacoesPerguntas:area.key==='oralidade'?dados.observacoesPerguntas:{},enviadoEm:ts});b.delete(doc(anon,draft+'/areas/'+area.key));}
  b.set(doc(anon,'enviosFamilia/'+token),{envioId:r.envioId,enviadoEm:ts});b.delete(doc(anon,draft));await yes(b.commit());
  await no(getDoc(doc(anon,draft)));await no(nova.salvar(dados,3));await yes(getDoc(doc(a,'respostasFamiliaCompletas/'+token)));
  await env.withSecurityRulesDisabled(async ctx=>{assert.equal((await getDoc(doc(ctx.firestore(),draft))).exists(),false);assert.equal((await getDocs(collection(ctx.firestore(),draft+'/areas'))).size,0);});checks+=2;
  // Rascunho de outro aluno é limpo na exclusão confirmada antes de apagar o convite.
  await env.withSecurityRulesDisabled(async ctx=>{const db=ctx.firestore();await deleteDoc(doc(db,'enviosFamilia/'+token));await setDoc(doc(db,draft),meta);await setDoc(doc(db,draft+'/areas/oralidade'),ar);await updateDoc(doc(db,'alunos/aluno-a'),{exclusaoEmAndamento:true});});
  await no(getDoc(doc(anon,draft)));await yes(getDocs(collection(a,draft+'/areas')));await yes(deleteDoc(doc(a,draft+'/areas/oralidade')));await yes(deleteDoc(doc(a,draft)));
  console.log(checks+' verificações de rascunho no emulador aprovadas, incluindo envio final e exclusão.');
 }finally{await env.cleanup();}
})().catch(e=>{console.error(e);process.exitCode=1;});
