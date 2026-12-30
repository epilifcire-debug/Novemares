// Regras do mapa e da história, sem nada de tela. Posições em pixels do mapa.
const VILAS = {
  caranguejo: { vila:'Vila Concha', onde:'na praia, a sudeste', anciao:'anc2', eco:'isaura' },
  javali:     { vila:'Vila Samambaia', onde:'na floresta, a oeste', anciao:'anc3', eco:'urbano' },
  armadura:   { vila:'Vila Cascalho', onde:'no pé da serra, a nordeste', anciao:'anc4', eco:'baltazar' },
};
const tresDe = v => Object.fromEntries(Object.keys(HEROIS).map(h => [h, v]));
const novoJogo = rnd => ({ v:2, comecou:false, x:480, y:590, st:sortear(rnd), nv:tresDe(1), xp:tresDe(0), eq:JSON.parse(JSON.stringify(EQ_INICIAL)), bolsa:Object.values(EQ_INICIAL).flatMap(e => Object.values(e)), novo:false, ouro:0, magias:Object.fromEntries(Object.keys(HEROIS).map(h => [h, []])), missoes:{}, pousada:'pedralva', evo:{}, marcas:0, achados:[], ecos:{}, feitos:{}, falou:{}, hp:{}, pm:{}, pocao:3, fim:false });

const celula = (x, y) => { const i = Math.floor(x / 8), j = Math.floor(y / 8); return i < 0 || j < 0 || i >= ILHA.w || j >= ILHA.h ? 0 : +ILHA.grade[j * ILHA.w + i]; };
const pontos = o => Object.entries(o).map(([id, [x, z]]) => ({ id, x:x * 16, y:z * 16 }));
const GENTES = pontos(ILHA.pessoas), MONSTROS = pontos(ILHA.monstros);
// O corpo é uma caixa nos pés: 10 de largura, 6 de altura.
const chao = (x, y) => [[-5,-5],[5,-5],[-5,1],[5,1]].every(([a, b]) => celula(x + a, y + b));
const quem = (x, y, eu) => GENTES.find(p => p !== eu && !p.cede && Math.abs(p.x - x) < 11 && Math.abs(p.y - y) < 8);
const livre = (x, y) => chao(x, y) && !quem(x, y);
// Casas com serviço: centro e tamanho iguais aos de art/ilha.py. A porta desce até caber o corpo, para dar para sair dela.
const CIDADES = { pedralva:'Pedralva', concha:'Vila Concha', samambaia:'Vila Samambaia', cascalho:'Vila Cascalho' };
const SERVICOS = { pousada:{ nome:'Pousada', entrar:'Entrar na pousada', placas:[0] }, ferreiro:{ nome:'Ferreiro', entrar:'Entrar no ferreiro', placas:[2,1] }, joias:{ nome:'Joalheria', entrar:'Ver acessórios', placas:[3] }, bar:{ nome:'Bar', entrar:'Entrar no bar', placas:[4] }, magia:{ nome:'Instrutor de magia', entrar:'Aprender magia', placas:[5] } };
const CASAS = [
  ['pedralva','pousada',36.6,43,1.1], ['pedralva','ferreiro',37.6,35.2,1], ['pedralva','joias',22.6,36,1], ['pedralva','bar',29.6,45,1.15], ['pedralva','magia',23,42.6,1.05],
  ['concha','pousada',52,45.2,1], ['concha','ferreiro',59.5,44.6,1], ['concha','joias',59.6,51,1], ['concha','bar',53.4,51,1.05],
  ['samambaia','pousada',9.2,24.5,1], ['samambaia','ferreiro',16.6,24,1], ['samambaia','joias',17.6,30.6,.95], ['samambaia','bar',9.4,30.4,1.05],
  ['cascalho','pousada',56,23,1], ['cascalho','ferreiro',48,27.3,1], ['cascalho','joias',55.6,28.2,1.05], ['cascalho','bar',50.8,31.4,1],
].map(([vila, casa, x, z, s]) => { const c = { id:'casa-' + vila + '-' + casa, vila, casa, s, x:Math.round((x - .55 * s) * 16), y:Math.round((z + 1.3 * s + .5) * 16), px:Math.round(x * 16), py:Math.round(z * 16 + 3) }; while (!livre(c.x, c.y)) c.y++; return c; });
const portaDe = vila => CASAS.find(c => c.vila === vila && c.casa === 'pousada');
// Anda e desliza na parede. Devolve se saiu do lugar.
function andar(p, dx, dy) {
  const x = p.x, y = p.y;
  // quem já está encostado sai; quem empurra um morador por um instante passa por ele, para ninguém ficar preso
  const pode = (a, b) => { if (!chao(a, b)) return false; const g = !quem(p.x, p.y) && quem(a, b); if (!g) return true; g.empurra = (g.empurra || 0) + Math.abs(dx) + Math.abs(dy); if (g.empurra > 30) g.cede = true; return false; };
  if (dx && pode(p.x + dx, p.y)) p.x += dx;
  if (dy && pode(p.x, p.y + dy)) p.y += dy;
  return p.x !== x || p.y !== y;
}
// Moradores vão e voltam num trajeto curto e reto, sempre o mesmo, com 5 s de pausa no meio. Param para olhar quem chega.
// O trajeto fica em chão firme, longe de porta e do trajeto dos outros; o meio é o lugar da pessoa, ou bem perto dele.
const PAUSA = 5, porta = (x, y) => Math.min(...CASAS.map(c => Math.hypot(c.x - x, c.y - y)));
for (const [n, g] of GENTES.entries()) {
  let m = { h:0, nota:-1, dx:1, dy:0, x:g.x, y:g.y };
  const outros = GENTES.filter(o => o !== g).flatMap(o => o.h ? [-1,-.75,-.5,-.25,0,.25,.5,.75,1].map(k => [o.cx + o.dx * o.h * k, o.cy + o.dy * o.h * k]) : [[o.x, o.y]]);
  const bom = (x, y) => chao(x, y) && porta(x, y) >= 18 && !outros.some(([a, b]) => Math.abs(a - x) < 14 && Math.abs(b - y) < 11);
  for (const [dx, dy] of [[1,0],[0,1]]) for (let s = -24; s <= 24; s += 4) {
    const x = g.x + dx * s, y = g.y + dy * s, max = g.id === 'menino' ? 40 : 28; let h = 0;
    if (!bom(x, y)) continue;
    while (h < max && bom(x + dx * (h + 2), y + dy * (h + 2)) && bom(x - dx * (h + 2), y - dy * (h + 2))) h += 2;
    const nota = h - Math.abs(s) * .5; if (h >= 10 && nota > m.nota) m = { h, nota, dx, dy, x, y };
  }
  Object.assign(g, { x:m.x, y:m.y, cx:m.x, cy:m.y, h:m.h, dx:m.dx, dy:m.dy, t:0, vai:1, lado:0, passo:0, anda:false, espera:n * 1.7 % PAUSA });
}
function vagar(g, dt, p) {
  const d = p ? Math.hypot(p.x - g.x, p.y - g.y) : 999, vira = (x, y) => { g.lado = Math.abs(x) > Math.abs(y) ? (x > 0 ? 1 : 3) : (y > 0 ? 0 : 2); };
  g.anda = false;
  if (d > 40) { g.cede = false; g.empurra = 0; }
  if (d < 36) { vira(p.x - g.x, p.y - g.y); g.espera = Math.max(g.espera, .6); return; }
  if ((g.espera -= dt) > 0 || !g.h) return;
  const v = (g.id === 'menino' ? 40 : g.id === 'rainha' ? 20 : 26) * dt, antes = g.t;
  g.t += g.vai * v;
  if (antes * g.t < 0) { g.t = 0; g.espera = PAUSA; g.lado = 0; } else vira(g.dx * g.vai, g.dy * g.vai);
  if (Math.abs(g.t) >= g.h) { g.t = g.h * g.vai; g.vai = -g.vai; }
  g.x = g.cx + g.dx * g.t; g.y = g.cy + g.dy * g.t; g.passo += v; g.anda = !(g.espera > 0);
}
const perto = (p, r = 34) => [...GENTES, ...CASAS].map(g => ({ ...g, d:Math.hypot(g.x - p.x, g.y - p.y) })).filter(g => g.d < r).sort((a, b) => a.d - b.d)[0];
const tocado = (p, sv) => MONSTROS.find(m => !sv.feitos[m.id] && Math.hypot(m.x - p.x, m.y - p.y) < 29);
const faltam = sv => Object.keys(VILAS).filter(k => !sv.feitos[k]);

function objetivo(sv) {
  if (!sv.falou.rainha) return 'Fale com a rainha Aurélia, na frente do castelo.';
  const f = faltam(sv);
  if (f.length) return 'Ajude ' + (f.length > 1 ? 'as vilas: ' : 'a ') + f.map(k => VILAS[k].vila + ' (' + VILAS[k].onde + ')').join('; ') + '.';
  if (!sv.feitos.dragao) return 'Entre na gruta do dragão, na serra, ao lado da Vila Cascalho.';
  return 'O sino de Pedralva voltou a tocar. Passeie à vontade.';
}

const PESSOAS = {
  rainha:  { nome:'Rainha Aurélia', i:0 }, guarda1: { nome:'Guarda do castelo', i:1 }, moca: { nome:'Marta', i:2 }, menino: { nome:'Joca', i:3 }, estal1: { nome:'Estalajadeiro Tomé', i:4, cama:1 },
  anc2: { nome:'Anciã Iolanda', i:5 }, pesc: { nome:'Pescador Zeca', i:6 }, estal2: { nome:'Estalajadeira Rosa', i:7, cama:1 },
  anc3: { nome:'Ancião Anselmo', i:8 }, lenh: { nome:'Lenhador Bento', i:9 }, estal3: { nome:'Estalajadeira Dora', i:10, cama:1 },
  anc4: { nome:'Ancião Firmino', i:11 }, mineiro: { nome:'Mineiro Caio', i:12 }, estal4: { nome:'Estalajadeira Inês', i:13, cama:1 },
  guardagruta: { nome:'Sentinela da gruta', i:14 },
};
// Conversa com alguém: linhas de fala e o que muda no jogo ao terminar.
function conversar(id, sv) {
  const l = (...t) => t.map(x => Array.isArray(x) ? x : [id, x]), v = Object.entries(VILAS).find(([, d]) => d.anciao === id);
  if (PESSOAS[id].cama) return { falas:l('Quarto limpo e sopa quente, por conta da casa. Entrem.'), casa:'casa-' + { estal1:'pedralva', estal2:'concha', estal3:'samambaia', estal4:'cascalho' }[id] + '-pousada' };
  if (v) {
    const [k, d] = v, pedido = {
      caranguejo:['A Couraça-mãe tomou a ponta da praia, no fim da estrada. Ninguém mais lança rede.', 'A casca dela aguenta espada, mas não aguenta trovão.'],
      javali:['O Rei Javali se instalou na clareira, ao norte da vila. As crianças não saem de casa.', 'Bicho de pelo grosso teme fogo e corte bem dado.'],
      armadura:['Nas ruínas, a leste, uma armadura vazia anda dando ordens a ninguém.', 'O que move aquilo é uma chama fria. Água apaga.'],
    }[k];
    if (!sv.feitos[k]) return { falas:l(...pedido) };
    if (!sv.achados.includes(d.eco)) return { falas:l('Vocês conseguiram! A vila inteira ouviu daqui.', 'Neste sino mora o eco de ' + ECOS[d.eco].nome + '. ' + ECOS[d.eco].origem + '. Leve com você.'), fim:() => { sv.achados.push(d.eco); return 'Eco de ' + ECOS[d.eco].nome + ' recebido'; } };
    return { falas:l('Os ecos falam mais alto quando alguém os leva junto. Escolha quem carrega cada um em "Grupo".') };
  }
  if (id === 'rainha') {
    if (!sv.falou.rainha) return { falas:l('Murilo, graças aos céus. O sino de Pedralva se calou esta madrugada, e a Cinza já aparece no mar.', ['murilo','Eu jurei proteger aquele campanário, majestade. Me diga para onde ir.'], 'Um dragão levou o sino para a gruta da serra. A sentinela só abre a passagem para quem provar valor nas três vilas da ilha.', ['ravi','Três vilas, três problemas. Parece até férias.'], ['livia','Eu cuido das feridas de vocês. Só não corram na minha frente.'], 'Levem o eco de Celeste, a curandeira. Ela levanta quem cair. Este pingente é da família, e aqui vão cem moedas: o ferreiro da praça tem coisa melhor que essa espada velha.'),
      fim:() => { sv.falou.rainha = true; sv.achados.push('celeste'); sv.ecos.murilo = 'celeste'; receber(sv, ['pingreal']); ganharOuro(sv, 100); return 'Eco, Pingente Real e 100 moedas'; } };
    if (sv.feitos.dragao) return { falas:l('Ouçam! Pedralva canta de novo. Descansem hoje: ainda faltam seis sinos.') };
    return { falas:l(faltam(sv).length ? 'Siga pelas estradas: nelas os monstros não atacam. Cada vila tem uma cama esperando por vocês.' : 'As três vilas falam de vocês. Agora, a gruta. Voltem inteiros.') };
  }
  return { falas:l(...{
    guarda1:['O castelo está de portas abertas, mas o perigo está lá fora.', 'Fora da estrada, ande com cuidado.'],
    moca:['Quando o sino tocava, o pão crescia mais bonito. Deve ser coisa da minha cabeça.'],
    menino:['Quando eu crescer vou ser paladino! Precisa de uma marca do sino, sabia? Os monstros grandes guardam as marcas.'],
    pesc:['O mar ficou cinzento lá longe. Eu não gosto de mar cinzento.'],
    lenh:['Ravi, é você? Corta vento com essa espada e ainda não corta lenha para mim!'],
    mineiro:['Achei um brasão raspado perto da gruta. Coisa fina, do castelo. Estranho, né?'],
    guardagruta:faltam(sv).length ? ['Ninguém entra sem ter ajudado as três vilas. Faltam: ' + faltam(sv).map(k => VILAS[k].vila).join(', ') + '.'] : sv.feitos.dragao ? ['Nunca vi a gruta tão quieta. Obrigado.'] : ['As três vilas mandaram notícia. A passagem é de vocês. Se o peito do bicho ficar em brasa, se protejam!'],
  }[id]) };
}
const DEPOIS_DO_DRAGAO = [
  ['murilo','Acabou. O sino está inteiro!'], ['ravi','Olhem a corrente. Isso foi forjado. O dragão não roubou nada, alguém prendeu o sino nele.'],
  ['mordrake','Um a menos não me faz falta, cavaleiro. Ainda restam seis.'], ['livia','Quem é você?'],
  ['mordrake','Eu sou o silêncio depois da última badalada. Aproveitem o som enquanto ele dura.'], ['murilo','Mordrake... Esse brasão é do castelo de Valdória.'],
];
// Aceita qualquer salvo e corrige campo a campo, sem apagar o progresso.
function lerSalvo(d) {
  const s = novoJogo(); if (!d || typeof d !== 'object' || d.v !== 2) return s;
  const n = (v, a, b, p) => Number.isFinite(+v) ? Math.min(b, Math.max(a, +v)) : p;
  // nível e XP eram do grupo inteiro até a v0.11: valem para os três
  for (const h in HEROIS) {
    s.nv[h] = Math.floor(n(d.nv?.[h] ?? d.nivel, 1, 50, 1)); s.xp[h] = Math.floor(n(typeof d.xp === 'object' ? d.xp?.[h] : d.xp, 0, xpPara(s.nv[h]) - 1, 0));
    for (const k in ATR) { const [a, b] = HEROIS[h].faixa[k]; if (d.st?.[h]?.[k] != null) s.st[h][k] = Math.round(n(d.st[h][k], a, b, s.st[h][k])); }
  }
  s.comecou = !!(d.comecou || d.falou?.rainha); s.novo = !!d.novo; s.marcas = Math.floor(n(d.marcas, 0, 3, 0)); s.pocao = Math.floor(n(d.pocao, 0, 3, 3)); s.fim = !!d.fim;
  for (const h in HEROIS) { if (d.evo?.[h]) s.evo[h] = true; if (d.hp?.[h] != null) s.hp[h] = n(d.hp[h], 1, 9999, 1); if (d.pm?.[h] != null) s.pm[h] = n(d.pm[h], 0, 999, 0); }
  for (const k in FIXAS) if (d.feitos?.[k]) s.feitos[k] = true;
  if (d.falou?.rainha) s.falou.rainha = true;
  // a bolsa manda: só fica equipado o que está nela, no espaço certo e uma vez
  if (Array.isArray(d.bolsa)) s.bolsa = [...new Set([...s.bolsa, ...d.bolsa.filter(i => typeof i === 'string' && Object.hasOwn(ITENS, i))])];
  if (s.falou.rainha) receber(s, ['pingreal']);
  for (const k in s.feitos) receber(s, FIXAS[k].premio);
  // salvo de antes das lojas: recebe as moedas do que já fez
  s.ouro = Math.floor(n(d.ouro ?? (s.falou.rainha ? 100 : 0) + Object.keys(s.feitos).reduce((t, k) => t + moedas(FIXAS[k]), 0), 0, 99999, 0));
  for (const h in HEROIS) if (Array.isArray(d.magias?.[h])) s.magias[h] = [...new Set(d.magias[h])].filter(k => Object.hasOwn(CURSOS, k) && CURSOS[k].h === h);
  if (d.missoes && typeof d.missoes === 'object') for (const k in MISSOES) if (Number.isFinite(d.missoes[k]) && Object.keys(s.missoes).length < 3) s.missoes[k] = Math.floor(n(d.missoes[k], 0, MISSOES[k].n, 0));
  if (Object.hasOwn(CIDADES, d.pousada)) s.pousada = d.pousada;
  const emUso = new Set(); if (d.eq && typeof d.eq === 'object') for (const h in HEROIS) for (const e of espacosDe(h)) { const i = d.eq[h]?.[e]; if (s.bolsa.includes(i) && !emUso.has(i) && serve(h, e, i)) { s.eq[h][e] = i; emUso.add(i); } }
  if (Array.isArray(d.achados)) s.achados = [...new Set(d.achados)].filter(e => ECOS[e]);
  const usados = new Set(); for (const h in HEROIS) { const e = d.ecos?.[h]; if (s.achados.includes(e) && !usados.has(e)) { s.ecos[h] = e; usados.add(e); } }
  if (Number.isFinite(d.x) && Number.isFinite(d.y) && chao(d.x, d.y)) { s.x = d.x; s.y = d.y; }
  return s;
}
if (typeof module !== 'undefined') module.exports = { CIDADES, SERVICOS, CASAS, portaDe, VILAS, PESSOAS, GENTES, MONSTROS, novoJogo, celula, chao, livre, andar, vagar, perto, tocado, faltam, objetivo, conversar, lerSalvo };
