// Service Worker — MIR-Concilia (Offline-First PWA, Desafio 1 InovaCAR)
const CACHE_NAME = "mir-concilia-v2";
const ASSETS = ["./", "./index.html", "./casos_reais.json"];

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
