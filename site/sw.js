// Guarda o jogo inteiro para abrir sem internet. A versão muda junto com a do index.html (teste.js confere).
const V = '0.27.1', CACHE = 'sete-sinos-' + V;
const ARTE = ["anda.webp", "anda2.webp", "armadurarei.webp", "arqueiro.webp", "capa.webp", "caramujo.webp", "caranguejo.webp", "caranguejorei.webp", "corre.webp", "corre2.webp", "coruja.png", "dragao.webp", "esqueleto.webp", "floresta.webp", "gente.webp", "goblin.webp", "gruta.webp", "ilha-0.webp", "ilha-1.webp", "ilha-10.webp", "ilha-11.webp", "ilha-12.webp", "ilha-13.webp", "ilha-14.webp", "ilha-15.webp", "ilha-2.webp", "ilha-3.webp", "ilha-4.webp", "ilha-5.webp", "ilha-6.webp", "ilha-7.webp", "ilha-8.webp", "ilha-9.webp", "ilha-dados.png", "ilha-mini.webp", "javali.webp", "javalirei.webp", "lagarto.webp", "livia.webp", "livia2.webp", "logo.webp", "mordrake.webp", "murilo.webp", "murilo2.webp", "noite.webp", "placas.webp", "praia.webp", "r-livia-rosto.webp", "r-livia.webp", "r-murilo-rosto.webp", "r-murilo.webp", "r-ravi-rosto.webp", "r-ravi.webp", "ravi.webp", "ravi2.webp", "rostos.webp", "serra.webp", "sino.webp", "slime.webp", "tarde.webp"];
const FX = ["Cure1.efkefc.wasm", "Parts/Aura.png", "Parts/Aura_2.png", "Parts/ColorNoise.png", "Parts/Gradient_2.png", "Parts/Impact.efkmodel.wasm", "Parts/Noise2.png", "Parts/Noise3.png", "Parts/Noise4.png", "Parts/Null.png", "Parts/Particle1.png", "Parts/ParticleCore.png", "Parts/Ring.png", "Parts/Round.efkmodel.wasm", "Parts/ToonBase.efkmat.wasm", "Parts/ToonImpact.efkmat.wasm", "Parts/ToonWater.efkmat.wasm", "Parts/ToonWaterTube.efkmat.wasm", "Texture/Particle02.png", "Texture/star.png", "ToonHit.efkefc.wasm", "ToonWater.efkefc.wasm", "effekseer.js", "effekseer.wasm"];
const FIXOS = ['./', '404.html', 'manifest.webmanifest', 'icones/192.png', 'icones/512.png', 'fontes/barlow-500.woff2', 'fontes/barlow-600.woff2', 'fontes/barlow-700.woff2', 'fontes/cinzel-700.woff2', 'fontes/cinzel-900.woff2'];
const COM_V = ['engine.js', 'ilha.js', 'mapa.js', 'magias.js', 'efeitos.js', 'sons.js', ...ARTE.map(a => 'art/' + a), ...FX.map(a => 'fx/' + a)];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll([...FIXOS.map(u => new Request(u, { cache:'reload' })), ...COM_V.map(u => u + '?v=' + V)]))));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('sete-sinos-') && k !== CACHE).map(k => caches.delete(k)))).then(() => clients.claim())));
self.addEventListener('message', e => { if (e.data === 'troca') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url), raiz = new URL('./', self.location).href;
  if (e.request.method !== 'GET' || !u.href.startsWith(raiz) || u.pathname.endsWith('.mp4')) return; // a abertura vem sempre da internet
  const inicio = e.request.mode === 'navigate' && [raiz, raiz + 'index.html'].includes(u.origin + u.pathname);
  e.respondWith(caches.open(CACHE).then(async c => await c.match(inicio ? './' : e.request, { ignoreSearch:true })
    || fetch(e.request).catch(async x => { if (e.request.mode === 'navigate') return c.match('404.html'); throw x; })));
});
