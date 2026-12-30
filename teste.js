const A=require('assert');global.ILHA=require('./site/ilha.js');const G=require('./site/engine.js');Object.assign(global,G);const M=require('./site/mapa.js');
let seed=1;const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
function luta(def,modo,sv){const b=G.novaBatalha(def,sv,rnd);let n=0;
 while(!G.fim(b)){A(++n<500);const a=G.proximo(b,[]);if(a.lado==='i')G.agirInimigo(b,a);else{
  const ini=G.vivos(b,'i').sort((x,y)=>x.hp-y.hp),hs=G.vivos(b,'h'),morto=b.u.find(x=>x.lado==='h'&&!x.hp);let sk='atacar',al=ini[0].id;
  if(modo==='bom'){const mal=hs.filter(h=>h.hp<h.max*.5),carga=ini.find(x=>x.carga);
   const use=(k,t)=>{if(a.skills.concat('pocao','coruja','defender').includes(k)&&G.pode(b,a,k)){sk=k;if(t)al=t;return true}};
   if(morto&&(use('celeste',morto.id)||use('pocao',morto.id)));else if(use('coruja'));
   else if(carga&&carga.escudo>3&&(use('muralha')||use('defender')));
   else if((mal.length>1||mal[0]&&mal[0].hp<mal[0].max*.4)&&use('aguavida'));else if(mal[0]&&mal[0].hp<mal[0].max*.3&&use('pocao',mal[0].id));
   else{const op=a.skills.filter(k=>G.SKILLS[k].pot&&G.pode(b,a,k)).map(k=>[k,ini.filter(x=>x.fraco.includes(G.SKILLS[k].tipo)).length]).sort((x,y)=>y[1]-x[1])[0];
    if(op&&op[1]&&!(ini.some(x=>x.fraco.includes(a.tipo))&&ini[0].max<400)){sk=op[0];al=ini.find(x=>x.fraco.includes(G.SKILLS[sk].tipo)).id}else if(a.pm<8&&ini[0].max>400)sk='defender'}}
  if(modo==='medio'){const pd=k=>(a.skills.includes(k)||k==='pocao'||k==='coruja'||k==='defender')&&G.pode(b,a,k),carga=ini.some(x=>x.carga),fraco=hs.filter(h=>h.hp<h.max*.45).sort((x,y)=>x.hp-y.hp)[0];
   const op=a.skills.filter(k=>G.SKILLS[k].pot&&G.pode(b,a,k));
   if(morto&&pd('pocao')){sk='pocao';al=morto.id}else if(pd('coruja'))sk='coruja';else if(carga&&rnd()<.7)sk=pd('muralha')?'muralha':'defender';else if(fraco&&pd('aguavida'))sk='aguavida';else if(fraco&&fraco.hp<fraco.max*.3&&pd('pocao')){sk='pocao';al=fraco.id}
   else if(op.length&&rnd()<.6)sk=op[Math.floor(rnd()*op.length)];else if(a.pm<8&&rnd()<.5)sk='defender'}
  G.agir(b,a,sk,al)}
  b.u.forEach(x=>{A(x.hp>=0&&x.hp<=x.max);A(!(x.pm<0))})}
 return {ok:G.fim(b)==='vitoria',n,b}}
// ---- capítulo inteiro nas 6 ordens de vilas, vida e PM continuando entre as lutas
const ordens=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]].map(o=>o.map(i=>Object.keys(M.VILAS)[i])),zona={caranguejo:3,javali:4,armadura:5};
const soma=i=>Object.entries(G.ITENS[i].b).reduce((s,[k,v])=>s+v*({hp:.12,pm:.4,vel:3,sor:.7}[k]||1),0);
const veste=sv=>{for(const h in G.HEROIS)for(const e of G.espacosDe(h)){const l=sv.bolsa.filter(i=>G.serve(h,e,i)&&(!G.donoDe(sv,i)||G.donoDe(sv,i)[0]===h&&G.donoDe(sv,i)[1]===e)).sort((a,b)=>soma(b)-soma(a));if(l[0])A(G.equipar(sv,h,e,l[0]))}
 const us=Object.values(sv.eq).flatMap(e=>Object.values(e));A(new Set(us).size===us.length&&us.every(i=>sv.bolsa.includes(i)),'item duplicado')};
const ficha=q=>Object.fromEntries(Object.entries(G.HEROIS).map(([h,d])=>[h,Object.fromEntries(Object.entries(d.faixa).map(([k,f])=>[k,f[q]]))]));
function capitulo(ordem,modo,{esq=2,st,equipa=true,compra=true}={}){const sv=M.novoJogo(rnd);if(st)sv.st=st;let perdas=0,itens=0;const lojas=v=>{if(compra)for(const j of[false,true])for(const i of G.aVenda(sv,v,j).sort((a,b)=>soma(b)-soma(a)))if((j||Object.keys(G.HEROIS).some(h=>G.espacosDe(h).some(e=>G.serve(h,e,i)&&soma(i)>soma(sv.eq[h][e]))))&&G.comprar(sv,i)){itens++;A(sv.ouro>=0&&!G.comprar(sv,i))}if(equipa)veste(sv)};const VC={caranguejo:'concha',javali:'samambaia',armadura:'cascalho'};const quer=['livia','murilo','ravi'];M.conversar('rainha',sv).fim();
 const vence=def=>{for(let t=0;t<40;t++){const r=luta(def,modo,sv);if(r.ok){G.guardar(r.b,sv);G.ganharXp(sv,G.xpDe(def,sv),G.vivosTodos(r.b).filter(h=>!h.hp).map(h=>h.id));G.premio(sv,Object.keys(G.FIXAS).find(k=>G.FIXAS[k]===def));G.ganharOuro(sv,G.moedas(def));if(equipa)veste(sv);return}perdas++;G.descansar(sv);if(t>25)return perdas+=99}};
 lojas('pedralva');for(const k of ordem){for(let i=0;i<esq;i++){const ok=z=>G.ZONAS[z].grupos.filter(q=>q.every(i=>G.perigo(i,sv).cor!=='vermelho')),L=ok(zona[k]),g=L.length?L:ok(2);vence({cena:G.ZONAS[zona[k]].cena,inimigos:g[Math.floor(rnd()*g.length)]})}lojas(VC[k]);G.descansar(sv);vence(G.FIXAS[k]);sv.feitos[k]=true;sv.evo[quer.shift()]=true;M.conversar(M.VILAS[k].anciao,sv).fim();const livreH=Object.keys(G.HEROIS).find(h=>!sv.ecos[h]);if(livreH)sv.ecos[livreH]=M.VILAS[k].eco;G.descansar(sv);lojas(VC[k])}
 const nv=Math.min(...Object.values(sv.nv)),r=luta(G.FIXAS.dragao,modo,sv),hs=G.vivosTodos(r.b);return{perdas,itens,nv,ok:r.ok,n:r.n,vida:hs.reduce((s,h)=>s+h.hp/h.max,0)/3}}
for(const o of ordens){let p=0,d=0,t=0,nv=0,it=0;for(let i=0;i<120;i++){const r=capitulo(o,'bom');p+=r.perdas;d+=r.ok;t+=r.n;nv+=r.nv;it+=r.itens}
 console.log(o.join(' > ').padEnd(34),'derrotas no caminho',(p/120).toFixed(2),'nível',(nv/120).toFixed(1),'dragão',(d/1.2).toFixed(0)+'%','turnos',(t/120).toFixed(0),'compras',(it/120).toFixed(1));A(it/120>=2&&it/120<=9,'preço fora do lugar');A(p/120<1,'caminho difícil demais');A(d/120>=.7,'dragão difícil demais')}
for(const[nome,o]of[['jogador comum, comprando',{esq:4}],['jogador comum, sem comprar',{esq:4,compra:false}],['jogador comum, sem comprar nem equipar',{esq:4,compra:false,equipa:false}]]){let d=0,p=0,v=0;for(let i=0;i<150;i++){const r=capitulo(ordens[i%6],'medio',o);d+=r.ok;p+=r.perdas;v+=r.nv}console.log(nome.padEnd(40),'derrotas no caminho',(p/150).toFixed(2),'nível',(v/150).toFixed(1),'dragão',(d/1.5).toFixed(0)+'%')}
{let d=0;for(let i=0;i<120;i++)d+=capitulo(ordens[0],'sotapa').ok;console.log('só atacando, dragão',(d/1.2).toFixed(0)+'%');A(d/120<=.35,'dragão fácil demais')}
for(const[nome,o,min]of[['ficha mínima',{st:ficha(0)},.5],['ficha máxima',{st:ficha(1)},.7],['mínima, sem trocar item',{st:ficha(0),equipa:false},0],['sorteada, sem trocar item',{equipa:false},0],['sorteada, sem comprar',{compra:false},.5]]){let d=0,p=0,t=0,v=0;for(let i=0;i<120;i++){const r=capitulo(ordens[i%6],'bom',o);d+=r.ok;p+=r.perdas;t+=r.n;v+=r.vida}
 console.log(nome.padEnd(28),'derrotas no caminho',(p/120).toFixed(2),'dragão',(d/1.2).toFixed(0)+'%','turnos',(t/120).toFixed(0),'vida no fim',(v/1.2).toFixed(0)+'%');A(d/120>=min,nome)}
// ---- níveis: cores, bônus e força
{const g=n=>({nv:{murilo:n,livia:n,ravi:n}}),c=(i,n)=>G.perigo(i,g(n));A.deepEqual([3,4,6,7,8,10,11].map(n=>c('esqueleto',n).cor),['vermelho','amarelo','amarelo','branco','branco','branco','verde']);
 A(Math.abs(c('esqueleto',3).xp-1.5)<1e-9&&Math.abs(c('esqueleto',2).xp-1.6)<1e-9&&Math.abs(c('esqueleto',4).xp-1.2)<1e-9&&c('esqueleto',11).xp===.5&&c('esqueleto',50).xp===.2);A(G.perigo('dragao',g(1)).cor==='branco');
 for(const n of[2,3,4,5,6,8,11]){let v=[0,0];['medio','bom'].forEach((m,q)=>{for(let i=0;i<200;i++){const sv={...M.novoJogo(rnd),...g(n)};sv.evo=n>3?{murilo:1,livia:1,ravi:1}:{};sv.bolsa.push('espadaf','cetrof','duplasf','metalf');G.equipar(sv,'murilo','arma','espadaf');G.equipar(sv,'livia','arma','cetrof');G.equipar(sv,'ravi','arma','duplasf');v[q]+=luta({inimigos:['esqueleto','arqueiro']},m,sv).ok/2}});console.log('2 esqueletos, grupo nível',n,c('esqueleto',n).cor,'vence: comum',v[0].toFixed(0)+'%','bom',v[1].toFixed(0)+'%');if(n===3)A(v[0]<50&&v[1]>=50,'vermelho fora do lugar');if(n===8)A(v[0]>=90,'branco difícil demais')}}
// ---- mapa: do início dá para chegar perto de todos, usando a mesma colisão do jogo
{const s=M.novoJogo();A(M.livre(s.x,s.y),'início preso');const vis=new Set(),q=[[s.x,s.y]];vis.add(s.x+','+s.y);while(q.length){const[x,y]=q.pop();for(const[a,b]of[[4,0],[-4,0],[0,4],[0,-4]]){const k=(x+a)+','+(y+b);if(!vis.has(k)&&M.livre(x+a,y+b)){vis.add(k);q.push([x+a,y+b])}}}
 const P=[...vis].map(k=>k.split(',').map(Number));for(const g of M.GENTES)A(P.some(([x,y])=>Math.hypot(x-g.x,y-g.y)<24),'sem acesso a '+g.id);for(const m of M.MONSTROS)A(P.some(([x,y])=>Math.hypot(x-m.x,y-m.y)<18),'sem acesso a '+m.id);
 for(const c of M.CASAS){A(M.livre(c.x,c.y)&&vis.size&&P.some(([x,y])=>Math.hypot(x-c.x,y-c.y)<4),'porta '+c.id)}
 for(const g of[...M.GENTES,...M.CASAS])A(P.some(([x,y])=>M.perto({x,y})?.id===g.id),'nunca é o escolhido: '+g.id);
 for(const z of[2,3,4,5])A(P.some(([x,y])=>M.celula(x,y)===z),'zona '+z+' inalcançável');console.log('mapa ok,',vis.size,'pontos')}
// ---- salvo: estraga campos e confere que nada quebra; todos têm fala em todos os momentos
// moradores passeando: ficam em chão firme, perto de casa, fora das portas, sem se atravessar; andam mesmo; e quem empurra passa
{const G0=M.GENTES,longe={x:0,y:0},foi={};for(let i=0;i<20*600;i++)for(const g of G0){const a=[g.x,g.y];M.vagar(g,.05,longe,rnd);foi[g.id]=(foi[g.id]||0)+Math.hypot(g.x-a[0],g.y-a[1]);A(M.chao(g.x,g.y),g.id+' saiu do chão');A(Math.hypot(g.x-g.cx,g.y-g.cy)<=41,g.id+' foi longe');if(g.anda)A(!G0.some(o=>o!==g&&Math.abs(o.x-g.x)<11&&Math.abs(o.y-g.y)<8),g.id+' atravessou alguém')}
 for(const g of G0){A(g.h>=10,'sem trajeto '+g.id);A(Math.hypot(g.cx-ILHA.pessoas[g.id][0]*16,g.cy-ILHA.pessoas[g.id][1]*16)<=24,'mudou de lugar '+g.id);Object.assign(g,{t:0,x:g.cx,y:g.cy,espera:0,vai:1});const P=[];let q=0;for(let i=0;i<6000;i++){M.vagar(g,.02,longe);if(g.t===0)q++;else if(q){P.push(q*.02);q=0}}A(P.length>3&&P.slice(1).every(s=>Math.abs(s-5)<.2),'pausa '+g.id+' '+P)}
 for(const g of G0)A(foi[g.id]>1200,g.id+' quase não andou: '+Math.round(foi[g.id]));for(const c of M.CASAS)A(M.livre(c.x,c.y),'morador na porta '+c.id);
 const g=G0.find(g=>g.id==='moca');g.t=0;g.x=g.cx;g.y=g.cy;let d=[1,-1].find(d=>[-14,0,14,20].every(k=>M.chao(g.x+k*d,g.y)));A(d,'sem espaço para o teste de empurrar');const p={x:g.x-14*d,y:g.y};let i=0;for(;i<200&&(p.x-g.x)*d<12;i++){M.vagar(g,.016,p,rnd);M.andar(p,1.3*d,0)}A(i>20&&i<120,'empurrar: '+i);A(g.lado===(d>0?3:1)||g.lado===(d>0?1:3),'não olhou');
 for(const g of G0)Object.assign(g,{x:g.cx,y:g.cy,cede:false,empurra:0,t:0})}
{for(const ruim of[null,5,{},{v:2,x:1,y:1,nivel:'x',ecos:{murilo:'celeste'},achados:'a',hp:{livia:-5}},{v:2,evo:{ravi:1},achados:['celeste','celeste'],ecos:{murilo:'celeste',livia:'celeste'}}]){const s=M.lerSalvo(ruim);A(M.livre(s.x,s.y));G.novaBatalha(G.FIXAS.javali,s,rnd)}
 const s=M.novoJogo();const fala=()=>{for(const p in M.PESSOAS)A(M.conversar(p,s).falas.every(f=>f[1]),p);A(M.objetivo(s))};fala();M.conversar('rainha',s).fim();fala();for(const k in G.FIXAS){s.feitos[k]=true;fala()}
 const c=M.lerSalvo(JSON.parse(JSON.stringify(s)));A(c.feitos.dragao&&c.ecos.murilo==='celeste')}
for(const i in G.INIMIGOS)A(G.INIMIGOS[i].golpes||G.INIMIGOS[i].chefe||G.GOLPES_INI[i]?.length,'sem golpes: '+i);
{const usados=new Set(Object.values(G.ZONAS).flatMap(z=>z.grupos.flat()).concat(Object.values(G.FIXAS).flatMap(f=>f.inimigos),G.TREINO.inimigos));for(const i in G.INIMIGOS)A(usados.has(i),'nunca aparece: '+i)}
// ---- salvo da v0.11, só com nível do grupo: mantém nível e chefes, ganha ficha e itens, e ler de novo não muda nada
{const v={v:2,x:480,y:590,nivel:4,xp:20,evo:{murilo:true},achados:['celeste'],ecos:{murilo:'celeste'},feitos:{javali:true},falou:{rainha:true}},a=M.lerSalvo(v),b=M.lerSalvo(JSON.parse(JSON.stringify(a)));
 A.deepEqual(a,b);A(a.comecou&&a.nv.ravi===4&&a.xp.livia===20&&a.bolsa.includes('couro2')&&a.bolsa.includes('pingreal')&&a.eq.murilo.arma==='espada1'&&a.ecos.murilo==='celeste');
 const c=M.lerSalvo({...a,bolsa:['espada1','xx','constructor',7],eq:{murilo:{arma:'cetro1',ac1:'pingreal',ac2:'pingreal'},ravi:{ac1:'pingreal',escudo:'escudo1'}}});A(c.eq.murilo.arma==='espada1'&&c.eq.murilo.ac1==='pingreal'&&!c.eq.murilo.ac2&&!c.eq.ravi.ac1&&!c.eq.ravi.escudo);
 A(G.equipar(a,'murilo','ac1','pingreal'));A(G.equipar(a,'ravi','ac2','pingreal')&&!a.eq.murilo.ac1);A(!G.equipar(a,'livia','arma','espada1')&&!G.equipar(a,'murilo','arma','espada3'));
 for(let i=0;i<300;i++){const s=G.sortear(rnd);for(const h in s)for(const k in G.ATR){const[p,q]=G.HEROIS[h].faixa[k];A(s[h][k]>=p&&s[h][k]<=q)}}
 const e=M.novoJogo(rnd),g=G.ganharXp(e,60,['ravi']);A(g[0].subiu===1&&e.nv.ravi===1&&e.xp.ravi===30);const tr=G.novaBatalha(G.TREINO,G.GRUPO_TREINO,rnd);A(tr.u.every(x=>x.lado==='i'||Object.values(x.v).every(Number.isFinite)))}
console.log('ok');
// ---- lojas, magia, missões e salvo antigo
{const s=M.novoJogo(rnd);A(!G.comprar(s,'espadaf')&&!G.comprar(s,'espada3'));s.ouro=300;A(G.comprar(s,'espadaf')&&s.ouro===240&&!G.comprar(s,'espadaf')&&!G.comprar(s,'metal3'));
 A(!G.aprender(s,'bencao')&&!G.heroi('murilo',s).skills.includes('quebraguarda'));A.deepEqual(G.ganharXp(JSON.parse(JSON.stringify(s)),60)[0].novas,['quebraguarda']);s.nv.murilo=2;A(G.aprender(s,'bencao')&&!G.aprender(s,'bencao')&&['bencao','quebraguarda'].every(k=>G.heroi('murilo',s).skills.includes(k))&&s.ouro===150);
 for(const h in G.HEROIS)A(Object.keys(G.HEROIS[h].tec).every(k=>G.SKILLS[k].tec));for(const k in G.CURSOS)A(!G.SKILLS[k].tec);for(const n of[1,9]){const u=G.heroi('livia',{...s,nv:{livia:n},evo:{livia:1}}).skills;A(new Set(u).size===u.length)}
 A(G.aceitar(s,'slime')&&!G.aceitar(s,'slime')&&G.aceitar(s,'goblin')&&G.aceitar(s,'bando')&&!G.aceitar(s,'javali')&&!G.entregar(s,'slime'));
 A.deepEqual(G.contarMissoes(s,['goblin','goblin']),['goblin','bando']);for(let i=0;i<3;i++)G.contarMissoes(s,['slime','slime']);A(s.missoes.slime===4&&G.entregar(s,'slime')&&s.ouro===200&&!G.entregar(s,'slime'));
 const a=M.lerSalvo(JSON.parse(JSON.stringify(s)));A.deepEqual(a.missoes,s.missoes);A.deepEqual(a.magias,s.magias);A(a.ouro===200);
 const v=M.lerSalvo({v:2,falou:{rainha:true},feitos:{javali:true},missoes:{xx:1,slime:99},magias:{murilo:['chuva','clarao','pisao']},pousada:'toString'});A(v.ouro===220&&v.missoes.slime===4&&!v.missoes.xx&&v.magias.murilo.join()==='clarao'&&v.pousada==='pedralva');A(M.lerSalvo({...v,ouro:0}).ouro===0);
 for(const c of M.CASAS)if(c.casa==='ferreiro'||c.casa==='joias')A(G.aVenda(s,c.vila,c.casa==='joias').length,'loja vazia '+c.id);for(const c of M.CASAS)if(c.casa==='bar')A(Object.values(G.MISSOES).some(m=>m.vila===c.vila))}
// ---- encontros: quanto se anda, em média, entre uma luta e outra (folga de 220 px + sorteio a cada 16 px)
for(const z of[2,3,4,5]){const c=G.ZONAS[z].chance;let t=0;for(let i=0;i<4000;i++){let d=220;while(rnd()>=c)d+=16;t+=d}const q=t/4000/16;console.log('zona',z,'chance',(c*100)+'% por passo, luta a cada',q.toFixed(0),'passos');A(q>25&&q<60,'encontros demais ou de menos');A(!G.ZONAS[z].grupos.flat().some(i=>/rei$|dragao|mordrake/.test(i)),'chefe não pode ser sorteado')}
// app instalável: mesma versão em tudo, e o modo sem internet guarda todas as artes
{ const fs = require('fs'), v = 'site/', html = fs.readFileSync(v + 'index.html', 'utf8'), sw = fs.readFileSync(v + 'sw.js', 'utf8'), assert = require('assert');
  const V = /VERSAO='v([\d.]+)'/.exec(html)[1];
  assert.deepStrictEqual([...new Set([...html.matchAll(/\?v=([\d.]+)/g)].map(m => m[1]))], [V], 'versões diferentes no index');
  assert.strictEqual(/const V = '([\d.]+)'/.exec(sw)[1], V, 'sw.js com outra versão');
  assert.deepStrictEqual(JSON.parse(/const ARTE = (\[.*?\]);/.exec(sw)[1]), fs.readdirSync(v + 'art').sort(), 'sw.js com lista de artes antiga');
  assert.deepStrictEqual(JSON.parse(/const FX = (\[.*?\]);/.exec(sw)[1]), fs.readdirSync(v + 'fx', { recursive:true }).filter(f => fs.statSync(v + 'fx/' + f).isFile() && !f.startsWith('LICENCA')).map(f => f.replaceAll('\\', '/')).sort(), 'sw.js com lista de efeitos antiga');
  JSON.parse(fs.readFileSync(v + 'manifest.webmanifest')).icons.forEach(i => assert(fs.existsSync(v + i.src)));
  console.log('app ok', V); }
// magias.js e sons.js: sem erro de escrita, cada som inteiro, audível e sem estourar
{new(require('vm').Script)(require('fs').readFileSync('site/magias.js','utf8'));const S=require('./site/sons.js');for(const k of S.nomes)for(const s of S.gera(k,22050)){let p=0,e=0;for(const v of s){A(Number.isFinite(v),'som '+k);p=Math.max(p,Math.abs(v));e+=v*v}A(p>.5&&p<=.96&&Math.sqrt(e/s.length)>.05&&Math.abs(s.at(-1))<.01,'som '+k+' '+p)}}
A.equal(require('fs').readFileSync('404.html','utf8'),require('fs').readFileSync('site/404.html','utf8'),'404 da raiz diferente da do site');
