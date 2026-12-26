// Guarda o jogo inteiro para abrir sem internet. A versão muda junto com a do index.html (teste.js confere).
const V = '0.20.0', CACHE = 'sete-sinos-' + V;
const ARTE = ["anda.png", "anda2.png", "armadurarei.png", "arqueiro.png", "caramujo.png", "caranguejo.png", "caranguejorei.png", "corre.png", "corre2.png", "coruja.png", "dragao.png", "esqueleto.png", "floresta.png", "gente.png", "goblin.png", "gruta.png", "ilha-dados.png", "ilha.png", "javali.png", "javalirei.png", "lagarto.png", "livia.png", "livia2.png", "mordrake.png", "murilo.png", "murilo2.png", "noite.png", "placas.png", "praia.png", "r-livia-rosto.webp", "r-livia.webp", "r-murilo-rosto.webp", "r-murilo.webp", "r-ravi-rosto.webp", "r-ravi.webp", "ravi.png", "ravi2.png", "serra.png", "slime.png", "tarde.png"];
const FIXOS = ['./', '404.html', 'manifest.webmanifest', 'icones/192.png', 'icones/512.png'];
const COM_V = ['engine.js', 'ilha.js', 'mapa.js', 'magias.js', 'sons.js', ...ARTE.map(a => 'art/' + a)];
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
