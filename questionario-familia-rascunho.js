/* Rascunho privado pelo mesmo link; não integra a consulta de respostas recebidas. */
(()=>{
'use strict';
class RascunhoFamilia {
 constructor(db,token,convite,modelo){this.db=db;this.token=token;this.convite=convite;this.modelo=modelo;this.revisao=0;this.ref=db.collection('rascunhosFamilia').doc(token);}
 async carregar(){
  for(let tentativa=0;tentativa<2;tentativa++){
   const snap=await this.ref.get({source:'server'});if(!snap.exists){this.revisao=0;return null;}
   const d=snap.data();if(d.versao!==this.convite.versao||d.professorUid!==this.convite.professorUid||d.alunoId!==this.convite.alunoId)throw Error('rascunho-incompativel');
   const areas=await Promise.all(this.modelo.areas.map(a=>this.ref.collection('areas').doc(a.key).get({source:'server'})));
   const atual=await this.ref.get({source:'server'});if(!atual.exists||atual.data().revisao!==d.revisao)continue;
   const dados={responsavel:d.responsavel,vinculo:d.vinculo,contexto:d.contexto,observacoes:d.observacoes,ciencia:d.ciencia,respostas:{},observacoesPerguntas:{}};
   areas.forEach(a=>{if(a.exists){Object.assign(dados.respostas,a.data().respostas||{});Object.assign(dados.observacoesPerguntas,a.data().observacoesPerguntas||{});}});
   if(this.modelo.validar(dados))throw Error('rascunho-incompativel');this.revisao=d.revisao;
   return {dados,etapa:d.etapa};
  }
  throw Error('rascunho-conflito');
 }
 async salvar(dados,etapa){
  const copia=JSON.parse(JSON.stringify(dados));if(this.modelo.validar(copia))throw Error('rascunho-incompleto');
  const esperado=this.revisao,rev=esperado+1,ts=firebase.firestore.FieldValue.serverTimestamp();
  try{
   await this.db.runTransaction(async tx=>{
    const snap=await tx.get(this.ref),atual=snap.exists?snap.data().revisao:0;if(atual!==esperado)throw Error('rascunho-conflito');
    tx.set(this.ref,{professorUid:this.convite.professorUid,alunoId:this.convite.alunoId,versao:this.convite.versao,responsavel:copia.responsavel,vinculo:copia.vinculo,contexto:copia.contexto,observacoes:copia.observacoes,ciencia:true,etapa,revisao:rev,atualizadoEm:ts});
    const respostas=this.modelo.prepararRespostas(copia);
    for(const area of this.modelo.areas){const r={},notas={};for(const q of area.itens){r[q.id]=respostas[q.id];if(copia.observacoesPerguntas[q.id]?.trim())notas[q.id]=copia.observacoesPerguntas[q.id];}tx.set(this.ref.collection('areas').doc(area.key),{respostas:r,observacoesPerguntas:notas,atualizadoEm:ts});}
   });
  }catch(e){
   // Reconhece uma confirmação de rede perdida somente se a revisão e todo o conteúdo forem nossos.
   if(e.message==='rascunho-conflito')throw e;
   try{const snap=await this.ref.get({source:'server'});if(snap.exists&&snap.data().revisao===rev){
    const meta=snap.data(),keys=['responsavel','vinculo','contexto','observacoes'];
    const areas=await Promise.all(this.modelo.areas.map(a=>this.ref.collection('areas').doc(a.key).get({source:'server'})));
    const esperadas=this.modelo.prepararRespostas(copia);let igual=keys.every(k=>meta[k]===copia[k])&&meta.etapa===etapa;
    areas.forEach((a,i)=>{const d=a.exists?a.data():null;if(!d){igual=false;return;}for(const q of this.modelo.areas[i].itens)if(d.respostas[q.id]!==esperadas[q.id]||(d.observacoesPerguntas[q.id]||'')!==(copia.observacoesPerguntas[q.id]?.trim()?copia.observacoesPerguntas[q.id]:''))igual=false;});
    if(igual){this.revisao=rev;return;}
   }}catch(_){}throw e;
  }
  this.revisao=rev;
 }
 apagarNoEnvio(batch){batch.delete(this.ref);for(const a of this.modelo.areas)batch.delete(this.ref.collection('areas').doc(a.key));}
}
window.RascunhoFamilia=RascunhoFamilia;
})();
