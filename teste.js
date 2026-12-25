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
  G.agir(b,a,sk,al)}
  b.u.forEach(x=>{A(x.hp>=0&&x.hp<=x.max);A(!(x.pm<0))})}
 return {ok:G.fim(b)==='vitoria',n,b}}
// ---- capítulo inteiro nas 6 ordens de vilas, vida e PM continuando entre as lutas
const ordens=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]].map(o=>o.map(i=>Object.keys(M.VILAS)[i])),zona={caranguejo:3,javali:4,armadura:5};
function capitulo(ordem,modo,esq=2){const sv=M.novoJogo();let perdas=0;const quer=['livia','murilo','ravi'];M.conversar('rainha',sv).fim();
 const vence=def=>{for(let t=0;t<40;t++){const r=luta(def,modo,sv);if(r.ok){G.guardar(r.b,sv);G.ganharXp(sv,def.inimigos.reduce((s,i)=>s+G.INIMIGOS[i].xp,0));return}perdas++;G.descansar(sv);if(t>25)return perdas+=99}};
 for(const k of ordem){for(let i=0;i<esq;i++){const g=G.ZONAS[zona[k]].grupos;vence({inimigos:g[Math.floor(rnd()*g.length)]})}G.descansar(sv);vence(G.FIXAS[k]);sv.feitos[k]=true;sv.evo[quer.shift()]=true;M.conversar(M.VILAS[k].anciao,sv).fim();const livreH=Object.keys(G.HEROIS).find(h=>!sv.ecos[h]);if(livreH)sv.ecos[livreH]=M.VILAS[k].eco;G.descansar(sv)}
 const nv=sv.nivel,r=luta(G.FIXAS.dragao,modo,sv);return{perdas,nv,ok:r.ok,n:r.n}}
for(const o of ordens){let p=0,d=0,t=0,nv=0;for(let i=0;i<120;i++){const r=capitulo(o,'bom');p+=r.perdas;d+=r.ok;t+=r.n;nv+=r.nv}
 console.log(o.join(' > ').padEnd(34),'derrotas no caminho',(p/120).toFixed(2),'nível',(nv/120).toFixed(1),'dragão',(d/1.2).toFixed(0)+'%','turnos',(t/120).toFixed(0));A(p/120<1,'caminho difícil demais');A(d/120>=.7,'dragão difícil demais')}
{let d=0;for(let i=0;i<120;i++)d+=capitulo(ordens[0],'sotapa').ok;console.log('só atacando, dragão',(d/1.2).toFixed(0)+'%');A(d/120<=.35,'dragão fácil demais')}
// ---- mapa: do início dá para chegar perto de todos, usando a mesma colisão do jogo
{const s=M.novoJogo();A(M.livre(s.x,s.y),'início preso');const vis=new Set(),q=[[s.x,s.y]];vis.add(s.x+','+s.y);while(q.length){const[x,y]=q.pop();for(const[a,b]of[[4,0],[-4,0],[0,4],[0,-4]]){const k=(x+a)+','+(y+b);if(!vis.has(k)&&M.livre(x+a,y+b)){vis.add(k);q.push([x+a,y+b])}}}
 const P=[...vis].map(k=>k.split(',').map(Number));for(const g of M.GENTES)A(P.some(([x,y])=>Math.hypot(x-g.x,y-g.y)<24),'sem acesso a '+g.id);for(const m of M.MONSTROS)A(P.some(([x,y])=>Math.hypot(x-m.x,y-m.y)<18),'sem acesso a '+m.id);
 for(const z of[2,3,4,5])A(P.some(([x,y])=>M.celula(x,y)===z),'zona '+z+' inalcançável');console.log('mapa ok,',vis.size,'pontos')}
// ---- salvo: estraga campos e confere que nada quebra; todos têm fala em todos os momentos
{for(const ruim of[null,5,{},{v:2,x:1,y:1,nivel:'x',ecos:{murilo:'celeste'},achados:'a',hp:{livia:-5}},{v:2,evo:{ravi:1},achados:['celeste','celeste'],ecos:{murilo:'celeste',livia:'celeste'}}]){const s=M.lerSalvo(ruim);A(M.livre(s.x,s.y));G.novaBatalha(G.FIXAS.javali,s,rnd)}
 const s=M.novoJogo();const fala=()=>{for(const p in M.PESSOAS)A(M.conversar(p,s).falas.every(f=>f[1]),p);A(M.objetivo(s))};fala();M.conversar('rainha',s).fim();fala();for(const k in G.FIXAS){s.feitos[k]=true;fala()}
 const c=M.lerSalvo(JSON.parse(JSON.stringify(s)));A(c.feitos.dragao&&c.ecos.murilo==='celeste')}
for(const i in G.INIMIGOS)A(G.INIMIGOS[i].golpes||G.INIMIGOS[i].chefe||G.GOLPES_INI[i]?.length,'sem golpes: '+i);
{const usados=new Set(Object.values(G.ZONAS).flatMap(z=>z.grupos.flat()).concat(Object.values(G.FIXAS).flatMap(f=>f.inimigos),G.TREINO.inimigos));for(const i in G.INIMIGOS)A(usados.has(i),'nunca aparece: '+i)}
console.log('ok');
// ---- encontros: quanto se anda, em média, entre uma luta e outra (folga de 220 px + sorteio a cada 16 px)
for(const z of[2,3,4,5]){const c=G.ZONAS[z].chance;let t=0;for(let i=0;i<4000;i++){let d=220;while(rnd()>=c)d+=16;t+=d}const q=t/4000/16;console.log('zona',z,'chance',(c*100)+'% por passo, luta a cada',q.toFixed(0),'passos');A(q>25&&q<60,'encontros demais ou de menos');A(!G.ZONAS[z].grupos.flat().some(i=>/rei$|dragao|mordrake/.test(i)),'chefe não pode ser sorteado')}
