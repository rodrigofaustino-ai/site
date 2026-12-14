/* Anos documentais são metadados, independentes da série escolar e da data de emissão. */
(()=>{'use strict';const clone=d=>JSON.parse(JSON.stringify(d)),ano=n=>Number.isInteger(Number(n))&&Number(n)>=1900&&Number(n)<=2200?Number(n):null;
function limparAssinaturas(value,path=''){if(!value||typeof value!=='object')return value;for(const k of Object.keys(value)){const p=path+'.'+k;if(k==='assinaturasImagens'||k==='imagens'&&/assinatura/i.test(path)){value[k]={};continue;}if(/assinatura/i.test(p)&&['assinatura','imagem','assinaturaImagem'].includes(k)){value[k]=null;continue;}if(/assinaturas/i.test(path)&&['data','dataAssinatura'].includes(k)){value[k]='';continue;}limparAssinaturas(value[k],p);}return value;}
function copiar(d){const c=limparAssinaturas(clone(d));for(const k of ['id','createdAt','updatedAt','anoDocumento','familiaDocumento','origemDocumento','documentoAnualId','anoBase2026'])delete c[k];return c;}
const familia=d=>d.familiaDocumento||d.id;
function agrupar(list){const groups=new Map();for(const d of list){const key=d.alunoId?'aluno:'+d.alunoId:'familia:'+familia(d);const old=groups.get(key);if(!old||(ano(d.anoDocumento)||0)>(ano(old.anoDocumento)||0))groups.set(key,d);}return [...groups.values()];}
function rotulo(d){return ano(d.anoDocumento)?String(d.anoDocumento):'Ano não informado';}
window.VersoesAnuaisModelo=Object.freeze({clone,ano,copiar,familia,agrupar,rotulo});})();
