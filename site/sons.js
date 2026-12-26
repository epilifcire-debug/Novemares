// Sons das magias feitos por conta, sem arquivo de áudio: explosão, trovão, rajada de vento, correnteza, sino de luz, rocha e cura. Devolve [esquerda, direita].
const SONS = (() => {
  const exp = Math.exp, sin = Math.sin, pi2 = Math.PI * 2;
  const acaso = n => () => { n = (n + 0x6D2B79F5) | 0; let t = Math.imul(n ^ n >>> 15, 1 | n); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 2147483648 - 1; }; // -1..1, sempre igual
  // filtro de dois polos: devolve [grave, banda, agudo]
  const filtro = sr => { let b = 0, g = 0; const s = [0, 0, 0]; return (x, f, q = .7) => { const w = 2 * sin(Math.PI * Math.min(f, sr / 6.5) / sr); g += w * b; const a = x - g - b / q; b += w * a; s[0] = g; s[1] = b / q; s[2] = a; return s; }; };
  const DUR = { fogo:1.9, raio:3, vento:1.8, agua:2.4, luz:2.8, terra:2.1, cura:2.2 };
  const lado = {
    // estalo seco, bola de fogo que abafa, grave que desce e brasas estalando
    fogo(sr, r, o) { const c = filtro(sr), rug = filtro(sr), est = filtro(sr); let br = 0; for (let i = 0; i < o.length; i++) { const t = i / sr, n = r();
      const corpo = Math.tanh(c(n, 160 + 4200 * exp(-t / .11) + 500 * exp(-t / .5))[0] * 5 * (1 - exp(-t / .004)) * exp(-t / .34));
      const sub = Math.tanh(2.2 * sin(pi2 * (38 * t + 9.5 * (1 - exp(-t / .12))))) * exp(-t / .38) * .55;
      if (r() > 1 - 90 / sr * 2 * exp(-t / .9)) br = 1; br *= .985;
      o[i] = n * exp(-t / .007) * .8 + corpo * .95 + sub + rug(n, 420, .9)[0] * 1.5 * exp(-t / .75) * (.7 + .3 * sin(31 * t + 2 * sin(9 * t))) * (1 - exp(-t / .1)) + est(n * br, 2600, 1.5)[1] * .8 * Math.min(1, t * 5) * exp(-t / .8); } },
    // rasgo elétrico em vários estalos e o ronco que rola e vai embora
    raio(sr, r, o) { const h = filtro(sr), g = filtro(sr), m = filtro(sr), E = [[0,1,.03],[.035,.8,.02],[.075,.95,.05],[.15,.6,.05],[.21,.75,.12]], R = [[.12,.9,.25],[.42,1,.3],[.85,.8,.35],[1.35,.55,.45],[1.9,.35,.45]]; let ma = 0; for (let i = 0; i < o.length; i++) { const t = i / sr, n = r(); let e = 0, u = 0;
      for (const [a, v, d] of E) if (t >= a) e += v * exp(-(t - a) / d); for (const [a, v, d] of R) if (t >= a) u += v * (1 - exp(-(t - a) / .03)) * exp(-(t - a) / d);
      ma = ma * .995 + n * .1; const s = h(n, 1500, .8);
      o[i] = Math.tanh((s[2] * .55 + s[1] * .9) * e * (.65 + .35 * sin(pi2 * 73 * t + 5 * sin(41 * t))) * 3.4) * 1.25 + Math.tanh(g(ma, 90 + 420 * exp(-t / .7), .9)[0] * 4 * u) * .62 + m(n, 260 + 700 * exp(-t / .35), .8)[1] * u * .8; } },
    // sopro que cresce, varre e passa, com um assobio por cima
    vento(sr, r, o) { const a = filtro(sr), b = filtro(sr), c = filtro(sr); for (let i = 0; i < o.length; i++) { const t = i / sr, n = r(), e = (1 - exp(-t / .07)) * (t < .5 ? 1 : exp(-(t - .5) / .38)), v = Math.min(1, t / .32) * exp(-Math.max(0, t - .32) / .55), w = 1 + .13 * sin(13 * t) + .07 * sin(29 * t + 1);
      o[i] = e * (a(n, (260 + 900 * v) * w, 1.6)[1] * 1.9 + b(n, (700 + 1900 * v) * w, 7)[1] * 2.1 * (.35 + .65 * v) + c(n, 3800, .8)[1] * .28 * v); } },
    // baque da onda, água correndo e borbulhas
    agua(sr, r, o) { const a = filtro(sr), b = filtro(sr), c = filtro(sr), B = []; let am = .5, alvo = .5; for (let i = 0; i < o.length; i++) { const t = i / sr, n = r(), e = (1 - exp(-t / .02)) * (t < 1.3 ? 1 : exp(-(t - 1.3) / .33));
      if (i % 900 === 0) alvo = .55 + r() * .4; am += (alvo - am) * .0012;
      if (r() > 1 - 95 / sr * 2 && t < 2) B.push([i, 380 + (r() + 1) * 620, .016 + (r() + 1) * .017, .12 + (r() + 1) * .11]);
      let g = 0; for (let k = B.length; k--;) { const [i0, f, d, v] = B[k], u = (i - i0) / sr; if (u > d * 5) { B.splice(k, 1); continue; } g += v * sin(pi2 * f * u * (1 + u * 9)) * exp(-u / d) * Math.min(1, u * 900); }
      const s = c(n, 480, .8);
      o[i] = e * (a(n, 900 + 700 * am, .8)[1] * (.35 + am) * .95 + s[0] * .75 * (1.2 - am) + b(n, 3600, .7)[1] * .3 * am + g * .9) + n * exp(-t / .09) * .3 + s[0] * exp(-t / .16) * 1.6; } },
    // sino: parciais desafinadas como as de bronze, com um coro claro abrindo por trás
    luz(sr, r, o) { const b = filtro(sr), P = [[.5,.5,2.2],[1,1,1.7],[1.19,.7,1.3],[1.5,.45,1.1],[2,.75,.9],[2.51,.35,.6],[2.99,.4,.45],[4.1,.3,.28],[5.4,.22,.16]], V = [523.25, 659.26, 783.99, 1046.5], x = r() * .7, f = P.map(() => r() * 3); for (let i = 0; i < o.length; i++) { const t = i / sr, n = r(); let s = 0, c = 0;
      P.forEach(([m, v, d], j) => { s += v * exp(-t / d) * sin(pi2 * 392 * m * t * (1 + x * .0008) + f[j] * .2) * (1 + .12 * sin(pi2 * (1.3 + j * .7) * t)); }); V.forEach((h, j) => { c += sin(pi2 * h * (1 + x * .003) * t + 2.2 * sin(pi2 * 5.2 * t + j) * .25 + f[j]); });
      o[i] = s * .3 * (1 - exp(-t / .0015)) + n * exp(-t / .006) * .4 + c * .09 * (1 - exp(-t / .18)) * exp(-t / 1.1) + b(n, 6500, 1.2)[1] * .12 * exp(-t / .5); } },
    // baque, estalos de pedra partindo e o entulho caindo
    terra(sr, r, o) { const a = filtro(sr), b = filtro(sr), c = filtro(sr), E = [[0,1.2],[.07,.8],[.13,.9],[.2,.7],[.31,.5]], Q = []; for (let i = 0; i < o.length; i++) { const t = i / sr, n = r(); let e = 0; for (const [q, v] of E) if (t >= q) e += v * exp(-(t - q) / .035);
      if (t > .25 && r() > 1 - 26 / sr * 2 * exp(-(t - .25) / .7)) Q.push([i, 150 + (r() + 1) * 260, .012 + (r() + 1) * .016, .25 + (r() + 1) * .25 * exp(-t)]);
      let p = 0; for (let k = Q.length; k--;) { const [i0, f, d, v] = Q[k], u = (i - i0) / sr; if (u > d * 5) { Q.splice(k, 1); continue; } p += v * (sin(pi2 * f * u) + sin(pi2 * f * 2.7 * u) * .5 + n * .5) * exp(-u / d); }
      o[i] = Math.tanh(2 * sin(pi2 * (34 * t + 6 * (1 - exp(-t / .1))))) * exp(-t / .35) * .6 + Math.tanh(b(n, 900, .9)[1] * 3.2 * e) * .85 + Math.tanh(a(n, 170 + 260 * exp(-t / .4), .9)[0] * 4 * exp(-t / .6) * (.6 + .4 * sin(47 * t + 3 * sin(17 * t)))) * .75 + p * .8 + c(n, 2400, .7)[1] * .16 * exp(-t / .5); } },
    // harpa subindo, com eco
    cura(sr, r, o) { const N = [523.25, 659.26, 783.99, 987.77, 1046.5, 1318.5, 1568, 2093], x = r() * .5, b = filtro(sr); for (let i = 0; i < o.length; i++) { const t = i / sr; let s = 0; N.forEach((h, j) => { for (const [d, v] of [[0, 1], [.21, .35], [.42, .15]]) { const u = t - j * .075 - d; if (u > 0 && u < 2) s += v * exp(-u / .5) * (sin(pi2 * h * u * (1 + x * .002)) + (u < .5 ? .35 * sin(pi2 * h * 2 * u) * exp(-u / .15) + .15 * sin(pi2 * h * 3.01 * u) * exp(-u / .06) : 0)) * Math.min(1, u * 500); } });
      o[i] = s * .2 + b(r(), 7000, 1.5)[1] * .1 * Math.min(1, t * 3) * exp(-t / .7); } },
  };
  return { nomes:Object.keys(DUR), gera(k, sr) {
    const S = [7, 91].map(n => { const o = new Float32Array(Math.round(DUR[k] * sr)); lado[k](sr, acaso(n + k.length * 13), o); return o; });
    const M = S[0].map((v, i) => (v + S[1][i]) / 2), L = S.map(s => s.map((v, i) => v * .55 + M[i] * .75)); // graves no meio, chiado aberto
    let p = 0; for (const s of L) for (const v of s) p = Math.max(p, Math.abs(v)); const f = Math.round(sr * .12);
    for (const s of L) for (let i = 0; i < s.length; i++) s[i] *= .95 / p * Math.min(1, (s.length - 1 - i) / f); return L; } };
})();
// em segundo plano: recebe [nome, taxa] e devolve [nome, esquerda, direita]
if (typeof importScripts === 'function') onmessage = e => { const L = SONS.gera(...e.data); postMessage([e.data[0], ...L], L.map(l => l.buffer)); };
if (typeof module !== 'undefined') module.exports = SONS;
