/* Ważka — service worker: aplikacja działa offline.
   Strategia: nawigacje network-first (świeże wydania), reszta cache-first.
   Żądań do api.github.com (sync Gist) w ogóle nie przechwytujemy. */
const CACHE = "wazka-v1";
const ASSETS = [
  "./",
  "./index.html",
  "./site.webmanifest",
  "./icon-192.png",
  "./icon-512.png",
  "./icon-512-maskable.png",
  "./apple-touch-icon.png",
  "./favicon-32.png"
];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if(req.method !== "GET") return;
  const url = new URL(req.url);

  /* API GitHuba zawsze prosto do sieci */
  if(url.hostname === "api.github.com") return;

  /* nawigacja: network-first z timeoutem, offline/wolna sieć → index z cache.
     Do cache trafiają tylko zdrowe odpowiedzi — 404 Pages albo odpowiedź
     z redirectem zatrułyby fallback offline. */
  if(req.mode === "navigate"){
    e.respondWith((async () => {
      try{
        const res = await Promise.race([
          fetch(req),
          new Promise((_, rej) => setTimeout(() => rej(new Error("timeout")), 3500))
        ]);
        if(res.ok && !res.redirected){
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put("./index.html", copy));
        }
        return res;
      }catch(err){
        const hit = await caches.match("./index.html");
        if(hit) return hit;
        throw err;
      }
    })());
    return;
  }

  /* czcionki Google: cache-first (po pierwszym użyciu działają offline) */
  if(url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com"){
    e.respondWith(
      caches.match(req).then(hit => hit || fetch(req).then(res => {
        if(res.ok || res.type === "opaque"){
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put(req, copy));
        }
        return res;
      }))
    );
    return;
  }

  /* własne zasoby: cache-first */
  if(url.origin === location.origin){
    e.respondWith(
      caches.match(req).then(hit => hit || fetch(req).then(res => {
        if(res.ok){
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put(req, copy));
        }
        return res;
      }))
    );
  }
});
