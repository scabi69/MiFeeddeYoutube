// Service worker de Novedades de YouTube.
// Su trabajo principal es que el navegador considere la página una
// aplicación instalable. De paso, guarda una copia de la página para
// poder abrirla sin conexión, pero siempre intenta primero la red:
// las novedades mandan sobre la copia.
const CACHE = "novedades-youtube-v1";

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(["./", "manifest.webmanifest",
                             "icon-192.png", "icon-512.png"]))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((claves) => Promise.all(
        claves.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  // Solo lo propio: miniaturas y reproductor de YouTube van directos.
  if (e.request.method !== "GET" || url.origin !== self.location.origin)
    return;
  e.respondWith(
    fetch(e.request)
      .then((respuesta) => {
        if (respuesta.ok) {
          const copia = respuesta.clone();
          caches.open(CACHE).then((c) => c.put(e.request, copia));
        }
        return respuesta;
      })
      .catch(() => caches.match(e.request, { ignoreSearch: true })
        .then((guardada) => guardada || caches.match("./")))
  );
});
