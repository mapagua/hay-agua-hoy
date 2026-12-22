// Guarda una copia de la página para poder abrirla sin cobertura.
// Siempre se intenta primero la versión de internet; la copia solo se usa si no hay conexión o tarda demasiado.
// No toca nada de fuera de esta página: los avisos de vecinos van directos a su servidor y nunca se guardan aquí.
const COPIA = "hay-agua-hoy-1";
const ARCHIVOS = ["./", "manifest.webmanifest", "icono.svg", "icono-192.png", "datos/calendario.json", "datos/localidades.json", "datos/costa.json", "datos/isla.json"];
const ESPERA_MS = 6000;

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(COPIA).then((c) => c.addAll(ARCHIVOS)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== COPIA).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

async function responder(e) {
  const copia = await caches.open(COPIA);
  const clave = e.request.mode === "navigate" ? "./" : e.request;
  const red = fetch(e.request).then((r) => {
    if (r.ok && !r.redirected) { const c = r.clone(); e.waitUntil(copia.put(clave, c).catch(() => {})); }
    return r;
  });
  const guardada = await copia.match(clave, { ignoreSearch: true });
  if (!guardada) return red;
  // La copia va marcada para que la página pueda avisar de que no es la versión de ahora mismo.
  const cabeceras = new Headers(guardada.headers);
  cabeceras.set("X-Copia", "1");
  const vieja = () => new Response(guardada.body, { status: 200, headers: cabeceras });
  const tarde = new Promise((ok) => setTimeout(() => ok(null), ESPERA_MS));
  return (await Promise.race([red.then((r) => (r.ok ? r : null), () => null), tarde])) || vieja();
}
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== self.location.origin) return;
  if (e.request.mode === "navigate" && u.pathname !== new URL("./", self.location).pathname) return;
  e.respondWith(responder(e));
});
