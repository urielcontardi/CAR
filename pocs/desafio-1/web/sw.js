// Service Worker — MIR-Concilia (Offline-First PWA, Desafio 1 InovaCAR)
const CACHE_NAME = "mir-concilia-v4";
const ASSETS = ["./", "./index.html", "./casos_reais.json", "./amostra_real_bandeirantes_pr.geojson", "./amostra_real_bandeirantes_pr.car"];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS)));
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(self.clients.claim());
});

self.addEventListener("fetch", (event) => {
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request).catch(() => caches.match("./index.html")))
  );
});
