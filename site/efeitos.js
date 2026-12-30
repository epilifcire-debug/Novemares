// Magias fortes no Effekseer (MIT). Desenha num canvas WebGL escondido, por cima de uma copia da cena, e devolve o resultado ao jogo.
// A copia e necessaria: em canvas transparente a luz somada deixa um quadro preto em volta do efeito.
// Sem WebGL, sem os arquivos ou com o celular engasgando, tem() responde false e o jogo usa a magia de magias.js.
const EFEITO = (() => {
  const W = 320, H = 240, K = 16, INCL = 20 * Math.PI / 180, D = 60; // K = pixels do jogo por metro do efeito
  const FX = { agua:['ToonWater', .8, 1.9, 1.5], cura:['Cure1', 1.6, 1.4, 1], quebra:['ToonHit', 1.1, .7, 1] }; // arquivo, tamanho, segundos, velocidade
  const ef = {}; let cv, gl, ctx, fundo, ligado = false, porque = 'carregando', lentos = 0, resta = 0, n = 0, soma = 0, ult = 0;
  const script = u => new Promise((ok, no) => { const s = document.createElement('script'); s.src = u; s.onload = ok; s.onerror = () => no(Error(u)); document.head.append(s); });
  function criaFundo(g) {
    const pr = g.createProgram();
    for (const [t, f] of [[g.VERTEX_SHADER, 'attribute vec2 p;varying vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0,1);}'], [g.FRAGMENT_SHADER, 'precision mediump float;varying vec2 u;uniform sampler2D t;void main(){gl_FragColor=texture2D(t,u);}']]) { const s = g.createShader(t); g.shaderSource(s, f); g.compileShader(s); g.attachShader(pr, s); }
    g.linkProgram(pr); const b = g.createBuffer(), t = g.createTexture(), p = g.getAttribLocation(pr, 'p');
    g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.bindTexture(g.TEXTURE_2D, t);
    for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.NEAREST], [g.TEXTURE_MAG_FILTER, g.NEAREST], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v);
    return cena => { g.disable(g.BLEND); g.disable(g.DEPTH_TEST); g.disable(g.CULL_FACE); g.useProgram(pr); g.bindBuffer(g.ARRAY_BUFFER, b); g.enableVertexAttribArray(p); g.vertexAttribPointer(p, 2, g.FLOAT, false, 0, 0);
      g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, t); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, cena); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false); g.drawArrays(g.TRIANGLES, 0, 3); g.enable(g.DEPTH_TEST); };
  }
  async function abre(v) {
    const q = '?v=' + v; cv = document.createElement('canvas'); cv.width = W * 3; cv.height = H * 3;
    gl = cv.getContext('webgl', { alpha:false, antialias:false }); if (!gl) { porque = 'sem WebGL'; return; }
    cv.addEventListener('webglcontextlost', () => { ligado = false; porque = 'WebGL caiu'; resta = 0; });
    await script('fx/effekseer.js' + q);
    await new Promise((ok, no) => effekseer.initRuntime('fx/effekseer.wasm' + q, ok, () => no(Error('effekseer.wasm'))));
    fundo = criaFundo(gl); ctx = effekseer.createContext(); ctx.init(gl, { instanceMaxCount:2000, squareMaxCount:4000 });
    ctx.setProjectionOrthographic(W / K, H / K, .1, 200); ctx.setCameraLookAt(0, Math.sin(INCL) * D, Math.cos(INCL) * D, 0, 0, 0, 0, 1, 0);
    // os binarios terminam em .wasm porque ha hospedagem que recusa .efkefc, .efkmat e .efkmodel
    const nome = p => (/\.efk\w+$/.test(p) ? p + '.wasm' : p) + q;
    await Promise.all(Object.entries(FX).map(([k, [f]]) => new Promise((ok, no) => { ef[k] = ctx.loadEffect(`fx/${f}.efkefc.wasm${q}`, 1, ok, (m, u) => no(Error(u)), nome); })));
    const aq = document.createElement('canvas'); aq.width = W; aq.height = H;
    for (const k in FX) { ctx.play(ef[k], 0, 0, 0); for (let i = 0; i < 24; i++) ctx.update(1); fundo(aq); ctx.draw(); ctx.stopAll(); } // aquece: a primeira magia nao engasga
    ligado = true; porque = 'ligado';
  }
  return {
    get estado() { return porque; },
    minimo:18, // quadros por segundo; o teste sem placa de video poe 0
    abre, tem:k => ligado && k in FX,
    // x, y = pe do alvo em pixels do jogo; e = tamanho
    toca(k, x, y, e = 1) { if (!ligado) return; const [, s, d, v] = FX[k], h = ctx.play(ef[k], (x - W / 2) / K, (H / 2 - y) / K / Math.cos(INCL), 0); h?.setScale(s * e, s * e, s * e); h?.setSpeed(v); if (resta <= 0) n = soma = ult = 0; resta = Math.max(resta, d); },
    para() { ctx?.stopAll(); resta = 0; },
    quadro(cx, dt) {
      if (!ligado || resta <= 0) return; resta -= dt; const ja = performance.now(), d = ja - ult; ult = ja; if (d < 250) { n++; soma += d; } // pausa longa e troca de aba, nao lentidao
      ctx.update(dt * 60); gl.viewport(0, 0, cv.width, cv.height); gl.clear(gl.DEPTH_BUFFER_BIT); fundo(cx.canvas); ctx.draw();
      cx.save(); cx.setTransform(1, 0, 0, 1, 0, 0); cx.globalAlpha = 1; cx.drawImage(cv, 0, 0); cx.restore();
      if (resta <= 0) { ctx.stopAll(); const q = n / soma * 1000; porque = `ligado, ${Math.round(q)} quadros/s`; lentos = n > 8 && q < this.minimo ? lentos + 1 : 0; if (lentos > 2) { ligado = false; porque = `desligado por lentidao, ${Math.round(q)} quadros/s`; } } // tres seguidas: magia por codigo ate fechar o jogo
    } };
})();
