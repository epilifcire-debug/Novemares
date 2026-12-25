// Regras do combate, sem nada de tela. Cada ação devolve uma lista de eventos que a tela anima.
const TIPOS = { lamina:'Lâmina', impacto:'Impacto', agua:'Água', raio:'Raio', fogo:'Fogo', luz:'Luz', vento:'Vento', terra:'Terra', mordida:'Mordida' };

// Ninguém troca de classe: cada um sobe de grau na própria. O 3º grau abre em capítulos futuros.
const HEROIS = {
  murilo: { nome:'Murilo', graus:['Cavaleiro','Paladino','Herói da Luz'], vel:9,  hp:360, pm:30, atk:32, mag:16, def:.22, ataque:'lamina', skills:['muralha'],
            evo:{ hp:80, pm:16, atk:6, mag:6, skill:'golpesagrado' } },
  livia:  { nome:'Lívia', graus:['Aprendiz','Sacerdotisa da Água','Sábia da Água'], vel:11, hp:250, pm:54, atk:18, mag:33, def:.10, ataque:'agua', skills:['jato','aguavida','chama'],
            evo:{ hp:60, pm:20, mag:8, skill:'mareviva' } },
  ravi:   { nome:'Ravi', graus:['Duelista','Mestre das Armas','Andarilho do Vento'], vel:14, hp:280, pm:38, atk:31, mag:26, def:.12, ataque:'lamina', skills:['faisca','cortevento'],
            evo:{ hp:60, pm:14, atk:7, mag:6, skill:'laminatrovao' } },
};

// alvo: inimigo | inimigos | aliado | grupo;  esc: atributo usado; quebra: pontos tirados do escudo
const SKILLS = {
  atacar:    { nome:'Atacar', pm:0, alvo:'inimigo', esc:'atk', pot:1, quebra:1, desc:'Golpe comum' },
  jato:      { nome:"Jato d'água", tipo:'agua', pm:6, alvo:'inimigo', esc:'mag', pot:1.5, quebra:2, desc:'Água, quebra 2' },
  aguavida:  { nome:'Água da vida', tipo:'cura', pm:9, alvo:'grupo', esc:'mag', cura:3, desc:'Cura o grupo' },
  chama:     { nome:'Chama', tipo:'fogo', pm:7, alvo:'inimigo', esc:'mag', pot:1.5, quebra:2, desc:'Fogo, quebra 2' },
  faisca:    { nome:'Faísca', tipo:'raio', pm:6, alvo:'inimigo', esc:'mag', pot:1.6, quebra:2, desc:'Trovão, quebra 2' },
  cortevento:{ nome:'Corte de vento', tipo:'vento', pm:9, alvo:'inimigos', esc:'mag', pot:1.35, quebra:1, desc:'Vento em todos' },
  muralha:   { nome:'Muralha', pm:8, alvo:'grupo', muralha:true, desc:'Grupo sofre metade' },
  golpesagrado: { nome:'Golpe sagrado', tipo:'luz', pm:12, alvo:'inimigo', esc:'atk', pot:1.9, quebra:3, bencao:45, desc:'Luz, e cura o grupo' },
  mareviva:  { nome:'Maré viva', tipo:'agua', pm:15, alvo:'inimigos', esc:'mag', pot:1.6, quebra:2, bencao:50, desc:'Água em todos e cura' },
  laminatrovao: { nome:'Lâmina-trovão', tipo:'raio', pm:11, alvo:'inimigo', esc:'atk', pot:2, quebra:3, desc:'Trovão, quebra 3' },
  isaura:    { nome:'Raio em cadeia', tipo:'raio', pm:10, alvo:'inimigos', esc:'mag', pot:1.6, quebra:1, desc:'Raio em todos' },
  urbano:    { nome:'Fornalha', tipo:'fogo', pm:10, alvo:'inimigo', esc:'mag', pot:2.6, quebra:2, desc:'Fogo, quebra 2' },
  celeste:   { nome:'Sopro de volta', pm:12, alvo:'aliado', cura:0, reviver:.6, desc:'Levanta ou cura 60%' },
  baltazar:  { nome:'Martelo do juízo', tipo:'impacto', pm:12, alvo:'inimigo', esc:'atk', pot:1.7, quebra:3, desc:'Impacto, quebra 3' },
  pocao:     { nome:'Poção', pm:0, alvo:'aliado', reviver:.5, item:true, desc:'Cura ou levanta' },
  defender:  { nome:'Defender', pm:0, alvo:'si', desc:'Metade do dano' },
  coruja:    { nome:'Grande Coruja', tipo:'luz', pm:0, alvo:'inimigos', fixo:230, quebra:3, invocacao:true, desc:'Luz em todos e cura o grupo' },
};

// Memórias de quem já tocou os sinos.
const ECOS = {
  isaura:   { nome:'Isaura',   origem:'Sineira que tocava no meio da tempestade', bonus:{vel:2}, texto:'Velocidade +2' },
  urbano:   { nome:'Urbano',   origem:'Ferreiro que fundiu os sete sinos', bonus:{atk:6,mag:6}, texto:'Ataque e magia +6' },
  celeste:  { nome:'Celeste',  origem:'Curandeira que chamava os feridos pelo som', bonus:{hp:70}, texto:'Vida +70' },
  baltazar: { nome:'Baltazar', origem:'Capitão que segurou o portão sozinho', bonus:{def:.1}, texto:'Defesa +10%' },
};

const INIMIGOS = {
  slime:       { nome:'Slime', vel:7, hp:120, atk:20, def:.05, escudo:2, fraco:['fogo','raio'], xp:8 },
  goblin:      { nome:'Goblin', vel:12, hp:150, atk:23, def:.05, escudo:2, fraco:['lamina','fogo'], xp:10 },
  lagarto:     { nome:'Lagarto do Brejo', vel:13, hp:190, atk:28, def:.08, escudo:3, fraco:['vento','agua'], xp:14 },
  javali:      { nome:'Javali do Mato', vel:10, hp:220, atk:31, def:.1, escudo:3, fraco:['fogo','lamina'], xp:16 },
  caramujo:    { nome:'Caramujo', vel:6, hp:210, atk:28, def:.25, escudo:3, fraco:['fogo','raio'], xp:15 },
  caranguejo:  { nome:'Caranguejo da Areia', vel:8, hp:230, atk:32, def:.18, escudo:3, fraco:['raio','impacto'], xp:17 },
  esqueleto:   { nome:'Cavaleiro Esqueleto', vel:10, hp:250, atk:34, def:.14, escudo:4, fraco:['agua','luz','impacto'], xp:20 },
  arqueiro:    { nome:'Arqueiro Esqueleto', vel:12, hp:200, atk:33, def:.05, escudo:3, fraco:['luz','vento'], xp:19 },
  javalirei:   { nome:'Rei Javali', vel:12, hp:760, atk:44, def:.12, escudo:5, fraco:['fogo','lamina'], xp:60 },
  caranguejorei:{ nome:'Couraça-mãe', vel:10, hp:820, atk:46, def:.2, escudo:5, fraco:['raio','impacto'], xp:60 },
  armadurarei: { nome:'Capitão Oco', vel:13, hp:780, atk:46, def:.14, escudo:5, fraco:['agua','luz'], xp:60 },
  dragao:      { nome:'Dragão do Campanário', vel:13, hp:3600, atk:58, def:.12, escudo:8, fraco:['agua','luz','vento'], chefe:true, xp:200 },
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
  caranguejo: { cena:'praia', inimigos:['caranguejorei'] }, javali: { cena:'floresta', inimigos:['javalirei'] },
  armadura: { cena:'serra', inimigos:['armadurarei'] }, dragao: { cena:'gruta', inimigos:['dragao'] },
};
const TREINO = { cena:'noite', inimigos:['mordrake'] };

const xpPara = n => 30 + 25 * n;
// Ficha de um herói a partir do que está salvo; vida e PM nunca passam do máximo.
function heroi(id, sv) {
  const h = HEROIS[id], eco = ECOS[sv.ecos?.[id]], b = eco ? eco.bonus : {}, g = sv.evo?.[id] ? h.evo : {}, k = 1 + .07 * ((sv.nivel || 1) - 1);
  const max = Math.round((h.hp + (g.hp||0)) * k) + (b.hp||0), pmMax = h.pm + (g.pm||0) + 2 * ((sv.nivel || 1) - 1);
  return { id, lado:'h', nome:h.nome, arte:id + (sv.evo?.[id] ? '2' : ''), tipo:h.ataque, vel:h.vel + (b.vel||0), max, pmMax,
    atk:Math.round((h.atk + (g.atk||0)) * k) + (b.atk||0), mag:Math.round((h.mag + (g.mag||0)) * k) + (b.mag||0), def:h.def + (b.def||0),
    skills:[...h.skills, ...(eco ? [sv.ecos[id]] : []), ...(g.skill ? [g.skill] : [])],
    hp:Math.min(max, sv.hp?.[id] ?? max), pm:Math.min(pmMax, sv.pm?.[id] ?? pmMax) };
}
function ganharXp(sv, n) { let subiu = 0; sv.xp += n; while (sv.xp >= xpPara(sv.nivel)) { sv.xp -= xpPara(sv.nivel); sv.nivel++; subiu++; } if (subiu) { sv.hp = {}; sv.pm = {}; } return subiu; }
const descansar = sv => { sv.hp = {}; sv.pm = {}; sv.pocao = 3; };

function novaBatalha(def, sv = {}, rnd = Math.random) {
  const u = Object.keys(HEROIS).map(id => heroi(id, sv)), conta = {};
  def.inimigos.forEach((id, n) => {
    const d = INIMIGOS[id], rep = def.inimigos.filter(x => x === id).length > 1;
    conta[id] = (conta[id] || 0) + 1;
    u.push({ ...d, id:id+n, arte:d.arte || id, lado:'i', nome:d.nome + (rep ? ' ' + 'AB'[conta[id]-1] : ''), max:d.hp, escudoMax:d.escudo, visto:[], passo:0 });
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
  let d = base * (.93 + b.rnd() * .14) * (1 - al.def) * (fraco ? 1.5 : 1) * (al.quebrado ? 1.6 : 1);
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
  ev.push({ k:'dano', de:de.id, id:al.id, d, tipo, fraco, quebrou, morreu:al.hp <= 0, hp:al.hp });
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
    if (a.carga) { ato('Sopro de Cinza', 'inimigos', 'fogo', true); hs.forEach(h => ferir(b, a, h, 225, 'fogo', 0, ev)); a.carga = false; a.passo = 0; }
    else if (a.passo === 3) { a.carga = true; ato('O peito está em brasa', 'si'); ev.push({ k:'carga', id:a.id }); }
    else if (a.passo === 1) { ato('Rajada de asas', 'inimigos', 'impacto'); hs.forEach(h => ferir(b, a, h, 72, 'impacto', 0, ev)); a.passo++; }
    else { const [n, t] = a.passo ? ['Mordida', 'mordida'] : ['Garra', 'lamina']; ato(n, 'inimigo', t); ferir(b, a, um(), 112, t, 0, ev); a.passo++; }
  } else {
    const l = GOLPES_INI[a.arte], [nome, tipo, todos] = l[Math.floor(b.rnd() * l.length)];
    ato(nome, todos ? 'inimigos' : 'inimigo', tipo);
    if (todos) hs.forEach(h => ferir(b, a, h, a.atk, tipo, 0, ev)); else ferir(b, a, um(), a.atk * 1.6, tipo, 0, ev);
  }
  a.t += 100 / a.vel;
  return ev;
}
if (typeof module !== 'undefined') module.exports = { GOLPES_INI, TIPOS, HEROIS, SKILLS, ECOS, INIMIGOS, ZONAS, FIXAS, TREINO, heroi, ganharXp, descansar, guardar, fugir, novaBatalha, vivos, acha, fila, fim, proximo, agir, agirInimigo, pode };
