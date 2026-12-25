// Regras do combate, sem nada de tela. Cada ação devolve uma lista de eventos que a tela anima.
const TIPOS = { lamina:'Lâmina', impacto:'Impacto', agua:'Água', raio:'Raio', fogo:'Fogo', luz:'Luz', vento:'Vento', terra:'Terra', mordida:'Mordida' };

// Ninguém troca de classe: cada um sobe de grau na própria. O 3º grau abre em capítulos futuros.
// Atributos. Defesa segura golpe físico e Resistência segura magia: cada ponto corta 1% do dano, até 60%.
const ATR = { hp:'Vida', pm:'PM', atk:'Força', mag:'Magia', def:'Defesa', res:'Resistência', vel:'Velocidade', sor:'Sorte' };
const MAGICO = new Set(['agua','fogo','raio','vento','luz','terra']);
// faixa: de quanto a quanto cada atributo pode sair no sorteio do jogo novo. É aqui que se mexe se estiver alto ou baixo.
const HEROIS = {
  murilo: { nome:'Murilo', graus:['Cavaleiro','Paladino','Herói da Luz'], ataque:'lamina', skills:['muralha'], usa:{ arma:'espada', escudo:'escudo', armadura:'metal' },
            faixa:{ hp:[310,410], pm:[24,36], atk:[25,33], mag:[12,18], def:[13,19], res:[6,12], vel:[8,10], sor:[3,8] },
            evo:{ hp:80, pm:16, atk:6, mag:6, skill:'golpesagrado' }, tec:{ quebraguarda:2, laminaluz:3, pisao:5 } },
  livia:  { nome:'Lívia', graus:['Aprendiz','Sacerdotisa da Água','Sábia da Água'], ataque:'agua', skills:['jato','aguavida','chama'], usa:{ arma:'cetro', armadura:'tecido' },
            faixa:{ hp:[215,285], pm:[44,58], atk:[12,18], mag:[26,34], def:[5,10], res:[11,17], vel:[10,12], sor:[4,10] },
            evo:{ hp:60, pm:20, mag:8, skill:'mareviva', tec:'veu' }, tec:{ meditar:2, quebramare:3 } },
  ravi:   { nome:'Ravi', graus:['Duelista','Mestre das Armas','Andarilho do Vento'], ataque:'lamina', skills:['faisca','cortevento'], usa:{ arma:'duplas', armadura:'couro' },
            faixa:{ hp:[240,320], pm:[31,43], atk:[24,32], mag:[21,28], def:[7,13], res:[5,11], vel:[13,15], sor:[8,16] },
            evo:{ hp:60, pm:14, atk:7, mag:6, skill:'laminatrovao' }, tec:{ cortecruzado:2, ferroada:3, danca:5 } },
};
const sortear = (rnd = Math.random) => Object.fromEntries(Object.entries(HEROIS).map(([id, h]) => [id, Object.fromEntries(Object.entries(h.faixa).map(([k, [a, b]]) => [k, a + Math.floor(rnd() * (b - a + 1))]))]));

// ---------- equipamento. preco e loja: vila que vende; fim: só depois do dragão; sem loja: vem de chefe ou da rainha
const TIPO_ITEM = { espada:'Espada', escudo:'Escudo', cetro:'Cetro de duas mãos', duplas:'Espadas duplas', metal:'Armadura de metal', couro:'Armadura de couro', tecido:'Veste de tecido', brinco:'Brinco', pingente:'Pingente', anel:'Anel' };
const ITENS = {
  // iniciais: o básico do básico
  espada1:{ nome:'Espada Simples', tipo:'espada', b:{atk:2} }, escudo1:{ nome:'Escudo de Tábua', tipo:'escudo', b:{def:1} }, metal1:{ nome:'Cota Velha', tipo:'metal', b:{def:1} },
  cetro1:{ nome:'Cetro de Galho', tipo:'cetro', b:{mag:2} }, tecido1:{ nome:'Túnica Simples', tipo:'tecido', b:{res:1} }, duplas1:{ nome:'Lâminas Gastas', tipo:'duplas', b:{atk:2} }, couro1:{ nome:'Colete Gasto', tipo:'couro', b:{def:1} },
  // Pedralva
  espadaf:{ nome:'Espada de Ferro', tipo:'espada', b:{atk:5}, preco:60, loja:'pedralva' }, escudof:{ nome:'Escudo Reforçado', tipo:'escudo', b:{def:3}, preco:50, loja:'pedralva' }, metalf:{ nome:'Cota de Malha', tipo:'metal', b:{def:3,hp:10}, preco:60, loja:'pedralva' },
  cetrof:{ nome:'Cetro de Freixo', tipo:'cetro', b:{mag:5}, preco:60, loja:'pedralva' }, tecidof:{ nome:'Veste de Lã', tipo:'tecido', b:{def:1,res:3}, preco:50, loja:'pedralva' }, duplasf:{ nome:'Lâminas de Ferro', tipo:'duplas', b:{atk:5}, preco:60, loja:'pedralva' }, courof:{ nome:'Couro Batido', tipo:'couro', b:{def:3}, preco:50, loja:'pedralva' },
  anelcobre:{ nome:'Anel de Cobre', tipo:'anel', b:{def:3}, preco:70, loja:'pedralva' },
  escudo3:{ nome:'Escudo de Valdória', tipo:'escudo', b:{def:9,res:6,hp:40}, preco:400, loja:'pedralva', fim:1 }, metal3:{ nome:'Armadura de Pedralva', tipo:'metal', b:{def:9,res:5,hp:70}, preco:450, loja:'pedralva', fim:1 }, couro3:{ nome:'Couro de Dragão', tipo:'couro', b:{def:7,res:6,hp:50}, preco:420, loja:'pedralva', fim:1 }, tecido3:{ nome:'Manto da Maré', tipo:'tecido', b:{def:5,res:9,pm:12,hp:30}, preco:420, loja:'pedralva', fim:1 },
  // vilas
  cetro2:{ nome:'Cetro de Coral', tipo:'cetro', b:{mag:9,pm:6}, preco:160, loja:'concha' }, brinconcha:{ nome:'Brinco de Concha', tipo:'brinco', b:{mag:4}, preco:100, loja:'concha' }, brinperola:{ nome:'Brinco de Pérola', tipo:'brinco', b:{pm:12}, preco:90, loja:'concha' },
  duplas2:{ nome:'Lâminas Gêmeas', tipo:'duplas', b:{atk:8,sor:4}, preco:160, loja:'samambaia' }, pingpresa:{ nome:'Pingente de Presa', tipo:'pingente', b:{atk:4}, preco:110, loja:'samambaia' }, aneltrevo:{ nome:'Anel do Trevo', tipo:'anel', b:{sor:6}, preco:90, loja:'samambaia' },
  espada2:{ nome:'Espada de Aço', tipo:'espada', b:{atk:9}, preco:160, loja:'cascalho' }, escudo2:{ nome:'Escudo de Ferro', tipo:'escudo', b:{def:6,res:3}, preco:150, loja:'cascalho' }, anelpedra:{ nome:'Anel de Pedra', tipo:'anel', b:{def:2,res:3}, preco:90, loja:'cascalho' },
  // chefes e rainha
  pingreal:{ nome:'Pingente Real', tipo:'pingente', b:{hp:30,res:2} }, tecido2:{ nome:'Manto de Linho Azul', tipo:'tecido', b:{def:3,res:5,pm:6} }, anelvento:{ nome:'Anel do Vento', tipo:'anel', b:{vel:2} }, couro2:{ nome:'Gibão do Rei Javali', tipo:'couro', b:{def:4,res:3,hp:25} }, pingsino:{ nome:'Pingente da Sineira', tipo:'pingente', b:{hp:60} },
  metal2:{ nome:'Couraça de Placas', tipo:'metal', b:{def:6,res:2,hp:30} }, brinprata:{ nome:'Brinco de Prata', tipo:'brinco', b:{res:6} }, espada3:{ nome:'Lâmina do Sino', tipo:'espada', b:{atk:14,mag:6} }, cetro3:{ nome:'Cetro da Maré', tipo:'cetro', b:{mag:14,pm:14} }, duplas3:{ nome:'Lâminas do Vendaval', tipo:'duplas', b:{atk:12,mag:7,vel:1} },
};
const ESPACOS = { arma:'Arma', escudo:'Escudo', armadura:'Armadura', ac1:'Acessório 1', ac2:'Acessório 2' };
const EQ_INICIAL = { murilo:{ arma:'espada1', escudo:'escudo1', armadura:'metal1' }, livia:{ arma:'cetro1', armadura:'tecido1' }, ravi:{ arma:'duplas1', armadura:'couro1' } };
const espacosDe = h => Object.keys(ESPACOS).filter(e => e !== 'escudo' || HEROIS[h].usa.escudo);
const serve = (h, esp, item) => esp.startsWith('ac') ? ['brinco','pingente','anel'].includes(ITENS[item].tipo) : HEROIS[h].usa[esp] === ITENS[item].tipo;
const donoDe = (sv, item) => { for (const h in HEROIS) for (const e in ESPACOS) if (sv.eq[h]?.[e] === item) return [h, e]; return null; };
// Cada item é único. Se já estiver com alguém, os dois espaços trocam.
function equipar(sv, h, esp, item) {
  if (!sv.bolsa.includes(item) || !serve(h, esp, item)) return false;
  const dono = donoDe(sv, item), meu = sv.eq[h][esp];
  if (dono) { if (meu) sv.eq[dono[0]][dono[1]] = meu; else delete sv.eq[dono[0]][dono[1]]; }
  sv.eq[h][esp] = item;
  for (const x of Object.keys(HEROIS)) { const f = heroi(x, { ...sv, hp:{}, pm:{} }); if (sv.hp[x] > f.max) sv.hp[x] = f.max; if (sv.pm[x] > f.pmMax) sv.pm[x] = f.pmMax; }
  return true;
}
const receber = (sv, itens) => { const n = itens.filter(i => !sv.bolsa.includes(i)); sv.bolsa.push(...n); if (n.length) sv.novo = true; return n; };
// Item só cai de chefe; monstro comum dá moedas.
const premio = (sv, fixo) => fixo ? receber(sv, FIXAS[fixo].premio) : [];
const moedas = def => def.inimigos.reduce((s, i) => s + (INIMIGOS[i].ouro || 0), 0);
const ganharOuro = (sv, n) => { sv.ouro = Math.min(99999, sv.ouro + n); };
// Comprar, aprender e entregar conferem e mudam tudo na mesma chamada: repetir o toque devolve falso.
const aVenda = (sv, vila, joias) => Object.keys(ITENS).filter(i => (ITENS[i].loja === vila || i.endsWith('f')) && (!ITENS[i].fim || sv.feitos.dragao) && serve('murilo', 'ac1', i) === joias)
  .sort((a, b) => (ITENS[b].loja === vila) - (ITENS[a].loja === vila)); // a linha de ferro (...f) tem em todo ferreiro; a especialidade da vila vem primeiro
function comprar(sv, item) {
  const i = ITENS[item]; if (!i?.preco || sv.bolsa.includes(item) || sv.ouro < i.preco || i.fim && !sv.feitos.dragao) return false;
  sv.ouro -= i.preco; sv.bolsa.push(item); return true;
}
// ---------- instrutor de magia
const CURSOS = {
  bencao:{ h:'murilo', min:2, preco:90 }, clarao:{ h:'murilo', min:4, preco:180 }, chuva:{ h:'livia', min:2, preco:90 }, prece:{ h:'livia', min:4, preco:220 }, trovoada:{ h:'ravi', min:2, preco:90 }, vendaval:{ h:'ravi', min:4, preco:220 },
};
function aprender(sv, sk) {
  const c = CURSOS[sk]; if (!c || sv.magias[c.h].includes(sk) || sv.nv[c.h] < c.min || sv.ouro < c.preco) return false;
  sv.ouro -= c.preco; sv.magias[c.h].push(sk); return true;
}
// ---------- missões do bar: aceitas ficam em sv.missoes[id] = quantos já caíram. Até 3 por vez.
const MISSOES = {
  slime:{ vila:'pedralva', alvo:'slime', n:4, ouro:50, texto:'Gosma nos canteiros da praça' }, goblin:{ vila:'pedralva', alvo:'goblin', n:3, ouro:60, texto:'Ladrões de galinha no campo' }, lagarto:{ vila:'pedralva', alvo:'lagarto', n:3, ouro:70, texto:'Lagartos assustam os viajantes' },
  caranguejo:{ vila:'concha', alvo:'caranguejo', n:3, ouro:90, texto:'Pinças rasgando as redes' }, caramujo:{ vila:'concha', alvo:'caramujo', n:3, ouro:80, texto:'Caramujos furando os barcos' },
  javali:{ vila:'samambaia', alvo:'javali', n:3, ouro:90, texto:'Javalis reviram as hortas' }, bando:{ vila:'samambaia', alvo:'goblin', n:4, ouro:80, texto:'Um bando de goblins na trilha' },
  esqueleto:{ vila:'cascalho', alvo:'esqueleto', n:3, ouro:160, texto:'Ossos que andam nas ruínas' }, arqueiro:{ vila:'cascalho', alvo:'arqueiro', n:3, ouro:160, texto:'Flechas vindas do nada na serra' },
};
const aceitar = (sv, id) => MISSOES[id] && !(id in sv.missoes) && Object.keys(sv.missoes).length < 3 ? (sv.missoes[id] = 0, true) : false;
// Conta os monstros vencidos e devolve só as missões que andaram.
function contarMissoes(sv, inimigos) {
  return Object.keys(sv.missoes).filter(id => {
    const m = MISSOES[id], k = inimigos.filter(i => i === m.alvo).length, antes = sv.missoes[id];
    sv.missoes[id] = Math.min(m.n, antes + k); return sv.missoes[id] > antes;
  });
}
function entregar(sv, id) {
  const m = MISSOES[id]; if (!m || !(sv.missoes[id] >= m.n)) return false;
  delete sv.missoes[id]; ganharOuro(sv, m.ouro); return ganharXp(sv, m.ouro / 2);
}

// alvo: inimigo | inimigos | aliado | grupo;  esc: atributo usado; quebra: pontos tirados do escudo
const SKILLS = {
  atacar:    { nome:'Atacar', pm:0, alvo:'inimigo', esc:'atk', pot:1, quebra:1, desc:'Golpe comum' },
  jato:      { nome:"Jato d'água", tipo:'agua', pm:6, alvo:'inimigo', esc:'mag', pot:1.5, quebra:2, desc:'Água, quebra 2' },
  aguavida:  { nome:'Água da vida', tipo:'cura', pm:9, alvo:'grupo', esc:'mag', cura:3, desc:'Cura o grupo' },
  chama:     { nome:'Chama', tipo:'fogo', pm:7, alvo:'inimigo', esc:'mag', pot:1.5, quebra:2, desc:'Fogo, quebra 2' },
  faisca:    { nome:'Faísca', tipo:'raio', pm:6, alvo:'inimigo', esc:'mag', pot:1.6, quebra:2, desc:'Trovão, quebra 2' },
  cortevento:{ nome:'Corte de vento', tipo:'vento', pm:9, alvo:'inimigos', esc:'mag', pot:1.35, quebra:1, desc:'Vento em todos' },
  muralha:   { nome:'Muralha', tec:1, pm:8, alvo:'grupo', muralha:true, desc:'Grupo sofre metade' },
  golpesagrado: { nome:'Golpe sagrado', tec:1, tipo:'luz', pm:12, alvo:'inimigo', esc:'atk', pot:1.9, quebra:3, bencao:45, desc:'Luz, e cura o grupo' },
  mareviva:  { nome:'Maré viva', tipo:'agua', pm:15, alvo:'inimigos', esc:'mag', pot:1.6, quebra:2, bencao:50, desc:'Água em todos e cura' },
  laminatrovao: { nome:'Lâmina-trovão', tec:1, tipo:'raio', pm:11, alvo:'inimigo', esc:'atk', pot:2, quebra:3, desc:'Trovão, quebra 3' },
  // magias do instrutor
  bencao:    { nome:'Bênção', tipo:'cura', pm:10, alvo:'grupo', esc:'mag', cura:4, desc:'Cura o grupo' },
  clarao:    { nome:'Clarão', tipo:'luz', pm:12, alvo:'inimigos', esc:'mag', pot:2.2, quebra:1, desc:'Luz em todos' },
  chuva:     { nome:'Chuva gelada', tipo:'agua', pm:10, alvo:'inimigos', esc:'mag', pot:1.25, quebra:1, desc:'Água em todos' },
  prece:     { nome:'Prece das marés', tipo:'cura', pm:18, alvo:'grupo', esc:'mag', cura:5, desc:'Cura muito o grupo' },
  trovoada:  { nome:'Trovoada', tipo:'raio', pm:11, alvo:'inimigos', esc:'mag', pot:1.3, quebra:1, desc:'Trovão em todos' },
  vendaval:  { nome:'Vendaval', tipo:'vento', pm:15, alvo:'inimigos', esc:'mag', pot:1.8, quebra:2, desc:'Vento forte em todos' },
  // técnicas: vêm com o nível ou com o grau da classe
  quebraguarda:{ nome:'Quebra-guarda', tec:1, tipo:'impacto', pm:7, alvo:'inimigo', esc:'atk', pot:1.1, quebra:3, desc:'Impacto, quebra 3' },
  laminaluz: { nome:'Lâmina de luz', tec:1, tipo:'luz', pm:8, alvo:'inimigo', esc:'atk', pot:1.5, quebra:2, desc:'Luz, quebra 2' },
  pisao:     { nome:'Pisão de aço', tec:1, tipo:'terra', pm:11, alvo:'inimigos', esc:'atk', pot:1.2, quebra:1, desc:'Terra em todos' },
  meditar:   { nome:'Meditação', tec:1, pm:0, alvo:'si', medita:24, desc:'Recupera 24 de PM' },
  quebramare:{ nome:'Quebra-maré', tec:1, tipo:'agua', pm:9, alvo:'inimigo', esc:'mag', pot:1.1, quebra:4, desc:'Água, quebra 4' },
  veu:       { nome:"Véu d'água", tec:1, pm:10, alvo:'grupo', muralha:true, desc:'Grupo sofre metade' },
  cortecruzado:{ nome:'Corte cruzado', tec:1, tipo:'lamina', pm:6, alvo:'inimigo', esc:'atk', pot:.75, golpes:2, quebra:1, desc:'Dois cortes seguidos' },
  ferroada:  { nome:'Ferroada', tec:1, tipo:'raio', pm:8, alvo:'inimigo', esc:'atk', pot:1.6, quebra:2, desc:'Trovão, quebra 2' },
  danca:     { nome:'Dança das lâminas', tec:1, tipo:'lamina', pm:12, alvo:'inimigos', esc:'atk', pot:1.2, quebra:1, desc:'Lâmina em todos' },
  isaura:    { nome:'Raio em cadeia', tipo:'raio', pm:10, alvo:'inimigos', esc:'mag', pot:1.6, quebra:1, desc:'Raio em todos' },
  urbano:    { nome:'Fornalha', tipo:'fogo', pm:10, alvo:'inimigo', esc:'mag', pot:2.6, quebra:2, desc:'Fogo, quebra 2' },
  celeste:   { nome:'Sopro de volta', pm:12, alvo:'aliado', cura:0, reviver:.6, desc:'Levanta ou cura 60%' },
  baltazar:  { nome:'Martelo do juízo', tec:1, tipo:'impacto', pm:12, alvo:'inimigo', esc:'atk', pot:1.7, quebra:3, desc:'Impacto, quebra 3' },
  pocao:     { nome:'Poção', pm:0, alvo:'aliado', reviver:.5, item:true, desc:'Cura ou levanta' },
  defender:  { nome:'Defender', pm:0, alvo:'si', desc:'Metade do dano' },
  coruja:    { nome:'Grande Coruja', tipo:'luz', pm:0, alvo:'inimigos', fixo:230, quebra:3, invocacao:true, desc:'Luz em todos e cura o grupo' },
};

// Memórias de quem já tocou os sinos.
const ECOS = {
  isaura:   { nome:'Isaura',   origem:'Sineira que tocava no meio da tempestade', bonus:{vel:2}, texto:'Velocidade +2' },
  urbano:   { nome:'Urbano',   origem:'Ferreiro que fundiu os sete sinos', bonus:{atk:6,mag:6}, texto:'Ataque e magia +6' },
  celeste:  { nome:'Celeste',  origem:'Curandeira que chamava os feridos pelo som', bonus:{hp:70}, texto:'Vida +70' },
  baltazar: { nome:'Baltazar', origem:'Capitão que segurou o portão sozinho', bonus:{def:8,res:4}, texto:'Defesa +8, Resist. +4' },
};

const INIMIGOS = {
  slime:       { nome:'Slime', nv:1, vel:7, hp:120, atk:20, def:.05, escudo:2, fraco:['fogo','raio'], xp:12, ouro:8 },
  goblin:      { nome:'Goblin', nv:2, vel:12, hp:150, atk:23, def:.05, escudo:2, fraco:['lamina','fogo'], xp:15, ouro:12 },
  lagarto:     { nome:'Lagarto do Brejo', nv:3, vel:13, hp:190, atk:28, def:.08, escudo:3, fraco:['vento','agua'], xp:21, ouro:14 },
  javali:      { nome:'Javali do Mato', nv:5, vel:10, hp:230, atk:33, def:.1, escudo:3, fraco:['fogo','lamina'], xp:30, ouro:20 },
  caramujo:    { nome:'Caramujo', nv:4, vel:6, hp:210, atk:28, def:.25, escudo:3, fraco:['fogo','raio'], xp:24, ouro:16 },
  caranguejo:  { nome:'Caranguejo da Areia', nv:4, vel:8, hp:230, atk:32, def:.18, escudo:3, fraco:['raio','impacto'], xp:26, ouro:18 },
  esqueleto:   { nome:'Cavaleiro Esqueleto', nv:8, vel:10, hp:560, atk:70, def:.14, escudo:4, fraco:['agua','luz','impacto'], xp:52, ouro:34 },
  arqueiro:    { nome:'Arqueiro Esqueleto', nv:8, vel:12, hp:450, atk:67, def:.05, escudo:3, fraco:['luz','vento'], xp:50, ouro:32 },
  javalirei:   { nome:'Rei Javali', vel:12, hp:900, atk:50, def:.12, escudo:5, fraco:['fogo','lamina'], xp:60, ouro:120 },
  caranguejorei:{ nome:'Couraça-mãe', vel:10, hp:960, atk:52, def:.2, escudo:5, fraco:['raio','impacto'], xp:60, ouro:120 },
  armadurarei: { nome:'Capitão Oco', vel:13, hp:940, atk:53, def:.14, escudo:5, fraco:['agua','luz'], xp:60, ouro:120 },
  dragao:      { nome:'Dragão do Campanário', vel:13, hp:4950, atk:58, def:.12, escudo:8, fraco:['agua','luz','vento'], chefe:true, xp:200, ouro:400 },
  mordrake: { nome:'Mordrake', vel:12, hp:2400, atk:60, def:.14, escudo:8, fraco:['luz','raio','agua','vento'], golpes:[
    ['Lâmina de bronze','lamina'], ['Punho de ferro','impacto'], ['Labareda','fogo',1], ['Presas da sombra','mordida'],
    ['Enchente','agua',1], ['Vendaval','vento',1], ['Terra partida','terra',1], ['Trovão','raio',1]] },
};
// [nome, tipo, acerta todos?]
const GOLPES_INI = {
  slime:      [['Pulo pegajoso','impacto'], ['Cuspe','agua']],
  goblin:     [['Porretada','impacto'], ['Mordida','mordida'], ['Punhado de terra','terra']],
  lagarto:    [['Mordida','mordida'], ['Garra','lamina'], ['Rabada','impacto']],
  javali:     [['Chifrada','impacto'], ['Mordida','mordida'], ['Pisão','terra',1]],
  caramujo:   [['Cascada','impacto'], ['Rastro de gosma','agua',1]],
  caranguejo: [['Pinça','lamina'], ['Pancada','impacto'], ['Onda de areia','agua',1]],
  esqueleto:  [['Espadada','lamina'], ['Escudada','impacto'], ['Giro de ossos','vento',1]],
  arqueiro:   [['Flechada','flecha'], ['Flecha de fogo','fogo'], ['Chuva de flechas','flecha',1]],
  javalirei:  [['Investida','impacto'], ['Presas','mordida'], ['Pisão','terra',1]],
  caranguejorei:[['Pinça','lamina'], ['Pancada','impacto'], ['Onda de areia','agua',1]],
  armadurarei:[['Estocada','lamina'], ['Chama fria','fogo'], ['Lança giratória','vento',1]],
};
// O que aparece ao andar, por zona do mapa. Zona 1 (estrada e vilas) não tem encontro.
const ZONAS = {
  2: { cena:'tarde',    chance:.035, grupos:[['slime'], ['slime','slime'], ['goblin'], ['slime','goblin'], ['lagarto']] },
  3: { cena:'praia',    chance:.05,  grupos:[['caranguejo'], ['caramujo'], ['caranguejo','caramujo'], ['slime','slime']] },
  4: { cena:'floresta', chance:.05,  grupos:[['javali'], ['goblin','goblin'], ['javali','goblin'], ['lagarto','lagarto']] },
  5: { cena:'serra',    chance:.05,  grupos:[['esqueleto'], ['arqueiro'], ['esqueleto','arqueiro'], ['lagarto','lagarto']] },
};
const FIXAS = {
  caranguejo: { cena:'praia', inimigos:['caranguejorei'], premio:['tecido2','anelvento'] }, javali: { cena:'floresta', inimigos:['javalirei'], premio:['couro2','pingsino'] },
  armadura: { cena:'serra', inimigos:['armadurarei'], premio:['metal2','brinprata'] }, dragao: { cena:'gruta', inimigos:['dragao'], premio:['espada3','cetro3','duplas3'] },
};
const TREINO = { cena:'noite', inimigos:['mordrake'] };
// Grupo fixo do treino, separado da história: meio da faixa, nível 7 e itens do 2º grau.
const GRUPO_TREINO = { nv:{ murilo:7, livia:7, ravi:7 }, evo:{ murilo:1, livia:1, ravi:1 }, ecos:{ murilo:'baltazar', livia:'isaura', ravi:'urbano' },
  eq:{ murilo:{ arma:'espada2', escudo:'escudo2', armadura:'metal2' }, livia:{ arma:'cetro2', armadura:'tecido2' }, ravi:{ arma:'duplas2', armadura:'couro2' } } };

const xpPara = n => 30 + 25 * n;
const tecnicasDe = (id, nivel) => Object.keys(HEROIS[id].tec).filter(k => HEROIS[id].tec[k] <= nivel);
// Ficha de um herói a partir do que está salvo. Conta: (sorteado + grau) x nível, mais eco e equipamento. Vida e PM nunca passam do máximo.
function heroi(id, sv) {
  const h = HEROIS[id], n = (sv.nv?.[id] || 1) - 1, g = sv.evo?.[id] ? h.evo : {}, eco = ECOS[sv.ecos?.[id]], v = {};
  for (const k in ATR) {
    const base = (sv.st?.[id]?.[k] ?? Math.round((h.faixa[k][0] + h.faixa[k][1]) / 2)) + (g[k] || 0);
    v[k] = k === 'hp' || k === 'atk' || k === 'mag' ? Math.round(base * (1 + .07 * n)) : base + Math.floor({ pm:2, vel:.25 }[k] * n || (k === 'vel' ? 0 : .5 * n));
    v[k] += eco?.bonus[k] || 0;
    for (const e in sv.eq?.[id] || {}) v[k] += ITENS[sv.eq[id][e]]?.b[k] || 0;
  }
  return { id, lado:'h', nome:h.nome, arte:id + (sv.evo?.[id] ? '2' : ''), tipo:h.ataque, vel:v.vel, max:v.hp, pmMax:v.pm, atk:v.atk, mag:v.mag, def:v.def, res:v.res, sor:v.sor, v,
    skills:[...h.skills, ...(eco ? [sv.ecos[id]] : []), ...(g.skill ? [g.skill] : []), ...(g.tec ? [g.tec] : []), ...tecnicasDe(id, n + 1), ...(sv.magias?.[id] || [])],
    hp:Math.min(v.hp, sv.hp?.[id] ?? v.hp), pm:Math.min(v.pm, sv.pm?.[id] ?? v.pm) };
}
// XP por herói; quem terminou caído leva metade. Quem sobe enche a vida e o PM.
function ganharXp(sv, n, caidos = []) {
  return Object.keys(HEROIS).map(id => {
    const xp = caidos.includes(id) ? Math.ceil(n / 2) : n, de = sv.nv[id], antes = heroi(id, sv).v; sv.xp[id] += xp;
    while (sv.xp[id] >= xpPara(sv.nv[id]) && sv.nv[id] < 50) { sv.xp[id] -= xpPara(sv.nv[id]); sv.nv[id]++; }
    const subiu = sv.nv[id] - de, depois = heroi(id, sv).v; if (subiu) { delete sv.hp[id]; delete sv.pm[id]; }
    return { id, xp, subiu, novas:tecnicasDe(id, sv.nv[id]).filter(k => HEROIS[id].tec[k] > de), ganhos:Object.keys(ATR).filter(k => depois[k] > antes[k]).map(k => [k, depois[k] - antes[k]]) };
  });
}
const descansar = sv => { sv.hp = {}; sv.pm = {}; sv.pocao = 3; };

// Nível recomendado do monstro contra a média do grupo. Chefe ainda não tem nível: fica branco e sem ajuste.
const nivelGrupo = sv => { const n = Object.values(sv.nv || {}); return n.length ? Math.round(n.reduce((a, b) => a + b, 0) / n.length) : 1; };
// d = níveis que o monstro tem a mais. forca multiplica vida e ataque; xp multiplica a experiência.
function perigo(id, sv) {
  const nv = INIMIGOS[id].nv, d = nv ? nv - nivelGrupo(sv) : 0;
  if (d >= 5) return { nv, d, cor:'vermelho', forca:1 + .25 * d, xp:1 + .1 * d };
  if (d >= 2) return { nv, d, cor:'amarelo', forca:1 + .1 * d, xp:1 + .05 * d };
  if (d <= -3) return { nv, d, cor:'verde', forca:1, xp:Math.max(.2, .5 + .1 * (d + 3)) };
  return { nv, d, cor:'branco', forca:1, xp:1 };
}
const xpDe = (def, sv) => def.inimigos.reduce((s, i) => s + Math.max(1, Math.round(INIMIGOS[i].xp * perigo(i, sv).xp)), 0);
function novaBatalha(def, sv = {}, rnd = Math.random) {
  const u = Object.keys(HEROIS).map(id => heroi(id, sv)), conta = {};
  def.inimigos.forEach((id, n) => {
    const d = INIMIGOS[id], rep = def.inimigos.filter(x => x === id).length > 1;
    conta[id] = (conta[id] || 0) + 1;
    const p = perigo(id, sv), hp = Math.round(d.hp * p.forca);
    u.push({ ...d, hp, atk:Math.round(d.atk * p.forca), cor:p.cor, id:id+n, arte:d.arte || id, lado:'i', nome:d.nome + (rep ? ' ' + 'AB'[conta[id]-1] : ''), max:hp, escudoMax:d.escudo, visto:[], passo:0 });
  });
  u.forEach(x => x.t = 100 / x.vel * (.7 + rnd() * .3));
  return { u, rnd, invoca:20, pocao:sv.pocao ?? 3 };
}
// Leva o que sobrou da luta de volta para o salvo. Quem caiu volta com 1 de vida.
function guardar(b, sv) { sv.hp = {}; sv.pm = {}; vivosTodos(b).forEach(h => { sv.hp[h.id] = Math.max(1, h.hp); sv.pm[h.id] = h.pm; }); sv.pocao = b.pocao; }
const vivosTodos = b => b.u.filter(x => x.lado === 'h');
function fugir(b, a) { if (b.rnd() < .75) return true; a.t += 100 / a.vel; return false; }
const vivos = (b, lado) => b.u.filter(x => x.lado === lado && x.hp > 0);
const acha = (b, id) => b.u.find(x => x.id === id);

function fila(b, n = 7) {
  const s = b.u.filter(x => x.hp > 0).map(x => ({ id:x.id, t:x.t, p:100 / x.vel })), r = [];
  while (r.length < n && s.length) { s.sort((a, c) => a.t - c.t); r.push(s[0].id); s[0].t += s[0].p; }
  return r;
}
function fim(b) { return !vivos(b, 'i').length ? 'vitoria' : !vivos(b, 'h').length ? 'derrota' : null; }

// Leva o tempo até a próxima vez de alguém. Inimigo quebrado perde a vez e refaz o escudo.
function proximo(b, ev) {
  for (;;) {
    const a = b.u.filter(x => x.hp > 0).sort((p, q) => p.t - q.t)[0], dt = a.t;
    b.u.forEach(x => x.t -= dt);
    if (a.lado === 'h') { a.guarda = false; if (a.muro) { a.muro = false; b.muralha = false; } }
    if (!a.quebrado) return a;
    a.quebrado = false; a.escudo = a.escudoMax; a.t = 100 / a.vel; ev.push({ k:'recupera', id:a.id });
  }
}

function ferir(b, de, al, base, tipo, quebra, ev) {
  const fraco = al.lado === 'i' && al.fraco.includes(tipo);
  let d = base * (.93 + b.rnd() * .14) * (1 - (al.lado === 'h' ? Math.min(60, MAGICO.has(tipo) ? al.res : al.def) / 100 : al.def)) * (fraco ? 1.5 : 1) * (al.quebrado ? 1.6 : 1);
  const critico = de.lado === 'h' && b.rnd() < de.sor / 100; if (critico) d *= 1.5;
  if (al.guarda) d *= .5;
  if (al.lado === 'h' && b.muralha) d *= .5;
  d = Math.max(1, Math.round(d)); al.hp = Math.max(0, al.hp - d);
  let quebrou = false;
  if (al.lado === 'i') {
    if (tipo && !al.visto.includes(tipo)) al.visto.push(tipo);
    if (fraco && !al.quebrado && al.hp > 0) {
      al.escudo = Math.max(0, al.escudo - quebra);
      if (!al.escudo) { quebrou = al.quebrado = true; al.carga = false; al.passo = 0; al.t += 100 / al.vel; }
    }
  } 
  b.invoca = Math.min(100, b.invoca + (de.lado === 'h' ? (quebrou ? 18 : fraco ? 6 : 3) : 4));
  if (al.hp <= 0 && al.muro) { al.muro = false; b.muralha = false; }
  ev.push({ k:'dano', de:de.id, id:al.id, d, tipo, fraco, critico, quebrou, morreu:al.hp <= 0, hp:al.hp });
  return quebrou;
}
function curar(al, n, ev) { const era = al.hp; al.hp = Math.min(al.max, al.hp + Math.round(n)); ev.push({ k:'cura', id:al.id, d:al.hp - era, reviveu:!era }); }

function pode(b, a, sk) {
  const s = SKILLS[sk];
  return a.pm >= s.pm && !(sk === 'pocao' && !b.pocao) && !(sk === 'coruja' && b.invoca < 100);
}
function agir(b, a, sk, alvoId) {
  const s = SKILLS[sk], ev = [{ k:'acao', id:a.id, sk, nome:s.nome, alvo:s.alvo, tipo:s.tipo || a.tipo }];
  if (!pode(b, a, sk)) throw Error('ação indisponível: ' + sk);
  a.pm -= s.pm; let extra = false;
  if (sk === 'defender') { a.guarda = true; a.pm = Math.min(a.pmMax, a.pm + 8); ev.push({ k:'guarda', id:a.id }); }
  else if (s.medita) { a.pm = Math.min(a.pmMax, a.pm + s.medita); ev.push({ k:'guarda', id:a.id }); }
  else if (s.muralha) { b.muralha = a.muro = true; ev.push({ k:'guarda', id:a.id, grupo:true }); }
  else if (s.reviver) { if (s.item) b.pocao--; const al = acha(b, alvoId); if (!al.hp) al.t = 100 / al.vel; curar(al, al.max * s.reviver, ev); }
  else if (s.cura) vivos(b, 'h').forEach(x => curar(x, a[s.esc] * s.cura, ev));
  else {
    if (s.invocacao) { b.invoca = 0; ev.push({ k:'coruja' }); }
    const alvos = s.alvo === 'inimigos' ? vivos(b, 'i') : [acha(b, alvoId)];
    for (let g = 0; g < (s.golpes || 1); g++) for (const al of alvos) if (al.hp > 0)
      extra = ferir(b, a, al, s.fixo || a[s.esc] * 1.55 * s.pot, s.tipo || a.tipo, s.quebra, ev) || extra;
    if (s.bencao) vivos(b, 'h').forEach(x => curar(x, s.bencao, ev));
    if (s.invocacao) { b.invoca = 0; vivos(b, 'h').forEach(x => curar(x, 90, ev)); }
  }
  if (extra && !fim(b)) { a.t = 0; ev.push({ k:'extra', id:a.id }); a.guarda = false; } else a.t += 100 / a.vel;
  return ev;
}
function agirInimigo(b, a) {
  const hs = vivos(b, 'h'), um = () => hs[Math.floor(b.rnd() * hs.length)], ev = [];
  const ato = (nome, alvo, tipo, sopro) => ev.push({ k:'acao', id:a.id, nome, alvo, tipo, sopro });
  if (a.golpes) {
    const [nome, tipo, todos] = a.golpes[a.passo++ % a.golpes.length];
    ato(nome, todos ? 'inimigos' : 'inimigo', tipo);
    if (todos) hs.forEach(h => ferir(b, a, h, a.atk, tipo, 0, ev)); else ferir(b, a, um(), a.atk * 1.7, tipo, 0, ev);
  } else if (a.chefe) {
    if (a.carga) { ato('Sopro de Cinza', 'inimigos', 'fogo', true); hs.forEach(h => ferir(b, a, h, 390, 'fogo', 0, ev)); a.carga = false; a.passo = 0; }
    else if (a.passo === 3) { a.carga = true; ato('O peito está em brasa', 'si'); ev.push({ k:'carga', id:a.id }); }
    else if (a.passo === 1) { ato('Rajada de asas', 'inimigos', 'impacto'); hs.forEach(h => ferir(b, a, h, 140, 'impacto', 0, ev)); a.passo++; }
    else { const [n, t] = a.passo ? ['Mordida', 'mordida'] : ['Garra', 'lamina']; ato(n, 'inimigo', t); ferir(b, a, um(), 215, t, 0, ev); a.passo++; }
  } else {
    const l = GOLPES_INI[a.arte], [nome, tipo, todos] = l[Math.floor(b.rnd() * l.length)];
    ato(nome, todos ? 'inimigos' : 'inimigo', tipo);
    if (todos) hs.forEach(h => ferir(b, a, h, a.atk, tipo, 0, ev)); else ferir(b, a, um(), a.atk * 1.6, tipo, 0, ev);
  }
  a.t += 100 / a.vel;
  return ev;
}
if (typeof module !== 'undefined') module.exports = { ATR, ITENS, TIPO_ITEM, ESPACOS, EQ_INICIAL, GRUPO_TREINO, espacosDe, serve, donoDe, equipar, receber, premio, moedas, ganharOuro, aVenda, comprar, CURSOS, aprender, MISSOES, aceitar, contarMissoes, entregar, tecnicasDe, nivelGrupo, perigo, xpDe, sortear, xpPara, GOLPES_INI, TIPOS, SKILLS, ECOS, INIMIGOS, ZONAS, FIXAS, TREINO, HEROIS, heroi, vivosTodos, ganharXp, descansar, guardar, fugir, novaBatalha, vivos, acha, fila, fim, proximo, agir, agirInimigo, pode };
