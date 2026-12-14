'use strict';
const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),http=require('node:http');
const root=path.resolve(__dirname,'..'),out='/workspace/entregas/questionario-familia-v3';
function mock(){
 const token='A'.repeat(43),store={},reads=[];window.__familia={store,reads,deny:false};
 store['convitesFamilia/'+token]={professorUid:'professor-ficticio',alunoId:'estudante-ficticio',apelido:'Estudante (exemplo)',periodo:'Ano letivo (exemplo)',versao:3,ativa:true,expiraEm:{toDate:()=>new Date(Date.now()+86400000)}};
 function ref(p){return {path:p,collection:k=>({doc:id=>ref(p+'/'+k+'/'+id)}),async get(){reads.push(p);if(__familia.readDeny&&p.startsWith('rascunhosFamilia/'))throw Error('Leitura indisponível');return {exists:!!store[p],data:()=>store[p]};}};}
 const db={collection:k=>({doc:id=>ref(k+'/'+id)}),async runTransaction(fn){const ops=[];const tx={get:r=>r.get(),set:(r,d)=>ops.push([r.path,d]),delete:r=>ops.push([r.path,null])};await fn(tx);if(__familia.deny)throw Error('Conexão indisponível');ops.forEach(([p,d])=>{if(d===null)delete store[p];else store[p]=d;});if(__familia.ackLost)throw Error('Confirmação perdida');},batch(){const ops=[];return {set:(r,d)=>ops.push([r.path,d]),delete:r=>ops.push([r.path,null]),async commit(){if(__familia.deny)throw Error('Conexão indisponível');ops.forEach(([p,d])=>{if(d===null)delete store[p];else store[p]=d;});}};}};
 window.firebase={apps:[],initializeApp:()=>({}),firestore:()=>db};firebase.firestore.FieldValue={serverTimestamp:()=>({segundos:1})};
}
(async()=>{let server,browser;try{
 fs.mkdirSync(out,{recursive:true});
 server=http.createServer((req,res)=>{const f=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);if(!f.startsWith(root+'/')||!fs.existsSync(f)){res.writeHead(404);return res.end();}res.setHeader('Content-Type',f.endsWith('.js')?'application/javascript':f.endsWith('.css')?'text/css':'text/html');res.end(fs.readFileSync(f));});await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
 browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox']});const context=await browser.newContext({viewport:{width:900,height:900}});await context.addInitScript(mock);
 await context.route('**/*',r=>{const url=r.request().url();if(!url.startsWith(origin+'/'))return r.abort();if(/firebase-.*-compat\.js/.test(url))return r.fulfill({contentType:'application/javascript',body:''});return r.continue();});
 const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('dialog',d=>d.accept());
 await page.goto(origin+'/questionario-familia.html#token='+'A'.repeat(43));await page.getByRole('heading',{name:'Olá, família!'}).waitFor();
 const manifest=[];async function capture(){const name=String(manifest.length+1).padStart(2,'0')+'.png';await page.screenshot({path:path.join(out,name),fullPage:true});await page.emulateMedia({media:'screen'});const height=await page.evaluate(()=>Math.max(innerHeight,document.documentElement.scrollHeight));await page.pdf({path:path.join(out,name.replace('.png','.pdf')),width:'900px',height:height+'px',printBackground:true,margin:{top:0,bottom:0,left:0,right:0}});manifest.push({file:name,title:await page.locator('h1,h2').textContent()});}
 await capture();await page.getByLabel('Seu nome',{exact:true}).fill('Responsável (exemplo)');await page.getByLabel('Vínculo com o estudante',{exact:false}).fill('Mãe, pai ou responsável');await page.getByRole('checkbox').check();await page.getByRole('button',{name:'Começar',exact:true}).click();
 let count=0;const seen=[];
 while(await page.getByRole('button',{name:'Continuar',exact:true}).count()){
  assert.ok(await page.locator('fieldset').count()<=5);assert.equal((await page.locator('#familiaConteudo').textContent()).includes('Precisar de acessibilidade'),false);await capture();
  for(const f of await page.locator('fieldset').all()){const id=await f.getAttribute('data-item');seen.push(id);assert.deepEqual(await f.locator('input[type=radio]').evaluateAll(es=>es.map(e=>e.value)),['sim','nao','parcial','nao_sabe']);await f.locator('input[value=sim]').check();await f.locator('input[value=nao]').check();assert.equal(await f.locator('input[value=sim]').isChecked(),false);await f.locator('input[value=nao_sabe]').check();assert.equal(await f.locator('input[value=nao_sabe]').isChecked(),true);await f.locator('input[value=parcial]').check();}
  if(count===0){await page.locator('fieldset').first().getByRole('button',{name:'Limpar resposta'}).click();assert.equal(await page.locator('fieldset').first().locator('input:checked').count(),0);await page.locator('fieldset').first().locator('input[value=sim]').check();await page.locator('fieldset').first().locator('summary').click();await page.locator('#nota-oralidade_0').fill('Observação fictícia para teste.');}
  await page.getByRole('button',{name:'Continuar',exact:true}).click();if(++count>40)throw Error('Navegação sem fim');
 }
 assert.equal(seen.length,122);assert.equal(new Set(seen).size,122);
 // PDF de revisão em branco: recolhe todas as respostas na tela final para refletir o modelo sem preenchimento.
 await page.evaluate(()=>document.querySelectorAll('details').forEach(e=>e.open=false));await capture();fs.writeFileSync(path.join(out,'telas.json'),JSON.stringify(manifest,null,2));
 await page.evaluate(()=>__familia.deny=true);await page.getByRole('button',{name:'Enviar respostas',exact:true}).click();await page.waitForFunction(()=>document.querySelector('#familiaStatus').textContent.includes('Não foi possível confirmar'));
 assert.equal(await page.evaluate(()=>Object.keys(__familia.store).filter(k=>k.startsWith('respostasFamiliaCompletas/')).length),0);
 await page.evaluate(()=>__familia.deny=false);await page.getByRole('button',{name:'Enviar respostas',exact:true}).click();await page.getByRole('heading',{name:'Respostas enviadas!',exact:true}).waitFor();
 const store=await page.evaluate(()=>__familia.store),base='respostasFamiliaCompletas/'+'A'.repeat(43);assert.equal(store[base].versao,3);assert.equal(Object.keys(store).filter(k=>k.startsWith(base+'/areas/')).length,9);assert.equal(store[base+'/areas/oralidade'].observacoesPerguntas.oralidade_0,'Observação fictícia para teste.');
 const mobile=await context.newPage();await mobile.setViewportSize({width:390,height:844});await mobile.goto(origin+'/questionario-familia.html#token='+'A'.repeat(43));await mobile.getByRole('heading',{name:'Olá, família!'}).waitFor();assert.equal(await mobile.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);await mobile.screenshot({path:path.join(out,'celular-introducao.png'),fullPage:true});
 assert.deepEqual(errors,[]);console.log('Navegador: 122 itens, troca e limpeza de seleção, observação, envio com recuperação de falha e celular aprovados; '+manifest.length+' telas capturadas.');
 }finally{await browser?.close();await new Promise(r=>server?server.close(r):r());}})().catch(e=>{console.error(e);process.exitCode=1;});
