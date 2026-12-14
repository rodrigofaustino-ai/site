/* Cópia transacional: uma identidade por família/ano, sem substituir o conteúdo da origem. */
(()=>{'use strict';const M=VersoesAnuaisModelo;
async function idAno(familia,ano){const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(familia+'\n'+ano));return 'anual-'+Array.from(new Uint8Array(bytes),x=>x.toString(16).padStart(2,'0')).join('');}
async function criar({db,colecao,uid,origem,conteudo,anoOrigem,anoNovo,vigente,preparar=d=>d,pei=false}){const anterior=M.ano(anoOrigem),novo=M.ano(anoNovo);if(!anterior||!novo||anterior===novo)throw Error('Informe anos diferentes e válidos para os dois documentos.');if(!origem.id)throw Error('Salve o documento atual antes de criar uma nova versão.');const family=M.familia(origem),id=await idAno(family,novo),oldId=await idAno(family,anterior),source=colecao.doc(origem.id),dest=colecao.doc(id),archive=pei&&origem.id==='atual'?colecao.doc(oldId):null,mirror=pei?colecao.doc('atual'):null;let result;
await db.runTransaction(async tx=>{const refs=[source,dest,...(archive?[archive]:[]),...(mirror&&origem.id!=='atual'?[mirror]:[])],snaps=await Promise.all(refs.map(r=>tx.get(r)));if(!vigente())throw Error('A sessão ou o aluno mudou. Reabra o documento.');const [s,target]=snaps;if(!s.exists||s.data().professorUid!==uid)throw Error('O documento de origem não está disponível para esta conta.');const old=s.data();if(M.familia({...old,id:origem.id})!==family||(old.alunoId||null)!==(origem.alunoId||null)||M.ano(old.anoDocumento)&&M.ano(old.anoDocumento)!==anterior)throw Error('A origem foi alterada. Reabra o documento antes de criar a versão.');if(target.exists)throw Error('Já existe um documento para esse ano. Abra-o pelo seletor de anos.');if(archive&&snaps[2].exists&&old.documentoAnualId!==oldId)throw Error('Já existe um PEI para o ano anterior. Abra-o no seletor antes de continuar.');
const stamp=firebase.firestore.FieldValue.serverTimestamp();let payload=M.copiar(conteudo);payload=preparar({...payload,professorUid:uid,familiaDocumento:family,anoDocumento:novo,origemDocumento:origem.id,createdAt:stamp,updatedAt:stamp});if(pei)payload.documentoAnualId=id;if(window.AssinaturasAdicionais)AssinaturasAdicionais.validarDocumento(payload);
if(archive){if(!snaps[2].exists)tx.set(archive,{...old,anoDocumento:anterior,familiaDocumento:family});}else if(!M.ano(old.anoDocumento))tx.update(source,{anoDocumento:anterior,familiaDocumento:family});
tx.set(dest,payload);
if(pei){const current=origem.id==='atual'?old:snaps.at(-1)?.data();if(!current||novo>=(M.ano(current.anoDocumento)||anterior))tx.set(mirror,payload);}
result={id,data:()=>payload};});const confirmed=await dest.get({source:'server'});if(!confirmed.exists)throw Error('Não foi possível confirmar a criação. Reabra a lista de anos antes de tentar novamente.');return confirmed;}
async function excluir({colecao,db,uid,id,anoEsperado,vigente,pei=false,alunoId=null}){
 if(!uid||!id||!vigente())throw Error('A sessão mudou. Reabra o documento.');
 const source=colecao.doc(id),mirror=pei&&id!=='atual'?colecao.doc('atual'):null,parent=pei?db.collection('alunos').doc(alunoId):null;let removidos=[];
 await db.runTransaction(async tx=>{
  const [snap,atual,aluno]=await Promise.all([tx.get(source),mirror?tx.get(mirror):null,parent?tx.get(parent):null]);
  if(!vigente())throw Error('A sessão mudou.');
  if(parent&&(!aluno.exists||aluno.data().professorUid!==uid))throw Error('Aluno sem acesso para esta conta.');
  if(!snap.exists)return;const d=snap.data();if(d.professorUid!==uid)throw Error('Documento sem acesso para esta conta.');
  if(M.ano(d.anoDocumento)!==M.ano(anoEsperado))throw Error('O ano do documento mudou. Atualize a lista antes de excluir.');
  const refs=[source];
  if(pei&&id==='atual'&&/^anual-[a-f0-9]{64}$/.test(d.documentoAnualId||'')){
   const ref=colecao.doc(d.documentoAnualId),alias=await tx.get(ref);
   if(alias.exists){if(alias.data().professorUid!==uid||M.ano(alias.data().anoDocumento)!==M.ano(d.anoDocumento))throw Error('O vínculo anual mudou. Atualize a lista.');refs.push(ref);}
  }
  if(atual?.exists&&atual.data().documentoAnualId===id){if(atual.data().professorUid!==uid||M.ano(atual.data().anoDocumento)!==M.ano(d.anoDocumento))throw Error('O vínculo anual mudou. Atualize a lista.');refs.push(mirror);}
  if(!vigente())throw Error('A sessão mudou.');for(const ref of refs)tx.delete(ref);removidos=refs.map(r=>r.id);
 });return removidos;
}
const limiteBase2026=Date.parse('2026-12-14T13:58:30Z');
function existenteBase2026(d){if(d.anoBase2026)return false;const raw=d.createdAt||d.peiData||d.updatedAt;const data=raw?.toDate?.()||(typeof raw==='string'?new Date(raw):Number.isFinite(raw?.seconds)?new Date(raw.seconds*1000):Number.isFinite(raw?._seconds)?new Date(raw._seconds*1000):typeof raw==='number'?new Date(raw):null);return !data||!Number.isFinite(data.getTime())||data.getTime()<=limiteBase2026;}
async function definirBase2026({db,colecoes,uid,vigente}){
 const resultado={alterados:0,ignorados:0,ocorrencias:[]};
 for(const colecao of colecoes){
  if(!vigente())throw Error('A sessão mudou.');const snap=await colecao.where('professorUid','==',uid).get({source:'server'});
  const docs=snap.docs.slice().sort((a,b)=>(a.id==='atual'?1:0)-(b.id==='atual'?1:0)),movidos=new Map();
  for(const doc of docs){if(!vigente())throw Error('A sessão mudou.');const d=doc.data();if(d.professorUid!==uid)throw Error('Documento sem acesso.');if(!existenteBase2026(d)&&!movidos.has(d.documentoAnualId)){resultado.ignorados++;continue;}
   const canonical=await idAno(M.familia({...d,id:doc.id}),2026),destino=/^anual-[a-f0-9]{64}$/.test(doc.id)&&doc.id!==canonical?await idAno('base-2026:'+doc.id,2026):doc.id;
   try{const alterou=await db.runTransaction(async tx=>{
    const ref=colecao.doc(doc.id),fresh=await tx.get(ref),target=destino===doc.id?null:await tx.get(colecao.doc(destino));
    if(!vigente())throw Error('A sessão mudou.');if(!fresh.exists)return;const atual=fresh.data();
    if(atual.professorUid!==uid||!existenteBase2026(atual)&&!movidos.has(atual.documentoAnualId))return;
    if(M.ano(atual.anoDocumento)!==M.ano(d.anoDocumento)||M.familia({...atual,id:doc.id})!==M.familia({...d,id:doc.id})||(atual.alunoId||null)!==(d.alunoId||null))throw Error('O ano ou o vínculo do documento mudou. Atualize a lista e tente novamente.');
    if(target?.exists)throw Error('Já existe uma cópia de 2026 com este identificador; nenhum conteúdo foi substituído.');
    const data=existenteBase2026(atual)?{...atual,anoDocumento:2026,anoBase2026:{anoAnterior:M.ano(atual.anoDocumento),idAnterior:doc.id,definidoEm:firebase.firestore.FieldValue.serverTimestamp()}}:{...atual};
    if(destino!==doc.id){data.familiaDocumento=M.familia({...d,id:doc.id});if(Object.hasOwn(data,'id'))data.id=destino;}
    if(movidos.has(data.documentoAnualId))data.documentoAnualId=movidos.get(data.documentoAnualId);
    tx.set(colecao.doc(destino),data);if(destino!==doc.id)tx.delete(ref);return true;
   });if(alterou){if(destino!==doc.id)movidos.set(doc.id,destino);resultado.alterados++;}else resultado.ignorados++;}
   catch(e){resultado.ocorrencias.push((d.identificacao?.nome||d.peiFormulario?.identificacao?.nome||'Documento')+' ('+M.rotulo(d)+'): '+e.message);}
  }
 }
 return resultado;
}
window.VersoesAnuaisServico=Object.freeze({idAno,criar,excluir,definirBase2026,existenteBase2026});})();
