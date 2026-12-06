/* Integração com o serviço existente. Não guarda tokens, texto ou credenciais. */
(()=>{'use strict';
// Modelo explícito presente no catálogo oficial do Puter; sem troca automática de provedor.
const MODELO='gpt-4.1-mini';
const erro=(code,message)=>Object.assign(new Error(message),{code});
function disponivel(){return typeof window.puter?.ai?.chat==='function';}
function precisaConectar(){try{return typeof window.puter?.auth?.isSignedIn==='function'&&window.puter.auth.isSignedIn()===false;}catch{return true;}}
function classificar(e){const partes=[],vistos=new Set();function ler(v,n=0){if(n>3||v==null||vistos.has(v))return;if(typeof v==='string'){partes.push(v.toLowerCase());return;}if(typeof v!=='object')return;vistos.add(v);for(const k of ['code','type','message','msg'])if(typeof v[k]==='string')partes.push(v[k].toLowerCase());for(const k of ['status','statusCode'])if(Number(v[k]))partes.push('http:'+Number(v[k]));for(const k of ['error','cause','response','data'])ler(v[k],n+1);}ler(e);const value=partes.join(' '),code=String(e?.code||'').toLowerCase(),status=[402,429,401,403].find(n=>partes.includes('http:'+n))||0;
 if(code==='cancelado')return 'cancelado';
 if(/popup.*(block|clos|cancel)|auth.*cancel|auth_window_closed|auth_refused|consent.*(denied|cancel)|user.*(cancel|denied)/.test(value))return 'acesso-cancelado';
 if(status===402||/insufficient|allowance|quota|credits|credit_balance|billing|payment/.test(value))return 'limite-uso';
 if(status===429||/rate.?limit|too.?many/.test(value))return 'muitas-solicitacoes';
 if(status===401||/unauthori|auth.?required|not.?signed|invalid.?token|token.*expir|login.?required|auth.?failed/.test(value))return 'autenticacao';
 if(status===403||/permission|forbidden|verification.?required/.test(value))return 'acesso-negado';
 if(/model_not_found|invalid_model|unsupported.*model|model.*unavailable|model.*not.*found/.test(value))return 'modelo-indisponivel';
 if(code==='timeout'||/timed?.?out|timeout/.test(value))return 'tempo-esgotado';
 if(/failed to fetch|network|load failed|fetch failed|connection|offline/.test(value))return 'conexao';
 if(code==='indisponivel')return 'indisponivel';
 if(code==='resposta-vazia')return 'resposta-vazia';
 if(code==='resposta-recusada')return 'resposta-recusada';
 return 'servico';
}
function mensagem(e){const tipo=classificar(e),textos={autenticacao:'A sessão do serviço de IA precisa ser conectada ou renovada. Clique em Conectar IA e depois solicite a sugestão novamente.', 'acesso-cancelado':'O acesso à IA foi cancelado ou a janela de conexão foi bloqueada. Clique em Conectar IA e permita a janela de acesso.', 'limite-uso':'O serviço de IA informou limite de uso ou saldo insuficiente. Confira a disponibilidade na sua conta do Puter.', 'muitas-solicitacoes':'O serviço de IA recebeu muitas solicitações. Aguarde um pouco antes de tentar novamente.', 'acesso-negado':'O serviço de IA não autorizou a solicitação. Confira o acesso e eventuais verificações da conta do Puter.', 'tempo-esgotado':'O serviço de IA demorou para responder. Tente novamente em instantes.','modelo-indisponivel':'O serviço Puter não disponibilizou o modelo configurado para esta conta. Confira o acesso à IA na conta Puter.',conexao:'Não foi possível conectar ao serviço de IA. Confira a conexão e tente novamente.',indisponivel:'O serviço de IA não carregou nesta página. Atualize a página e confira a conexão.', 'resposta-vazia':'O serviço de IA respondeu sem uma sugestão de texto. Tente novamente.', 'resposta-recusada':'O serviço de IA não apresentou uma redação para esta solicitação.',servico:'O serviço de IA não conseguiu concluir a solicitação. Tente novamente em instantes.'};return (textos[tipo]||'A revisão foi cancelada.')+' Seu texto foi mantido.';}
async function conectar(){if(typeof window.puter?.auth?.signIn!=='function')throw erro('indisponivel','A conexão do serviço de IA não está disponível.');const result=await window.puter.auth.signIn({request_auth:true});if(result?.success===false||precisaConectar())throw erro('auth_required','A conexão com a IA não foi concluída.');}
async function chat(mensagens,{timeout=45000}={}){if(!disponivel())throw erro('indisponivel','Serviço de IA indisponível.');if(precisaConectar())throw erro('auth_required','Conecte o serviço de IA.');let timer;try{const r=await Promise.race([window.puter.ai.chat(mensagens,{model:MODELO}),new Promise((_,reject)=>{timer=setTimeout(()=>reject(erro('timeout','Tempo de resposta da IA esgotado.')),timeout);})]);if(r?.success===false||r?.error)throw r;if(r?.choices?.[0]?.message?.refusal||r?.message?.refusal)throw erro('resposta-recusada','A solicitação não gerou texto.');return r;}finally{clearTimeout(timer);}}
window.IAConexao=Object.freeze({disponivel,precisaConectar,conectar,chat,classificar,mensagem});})();
