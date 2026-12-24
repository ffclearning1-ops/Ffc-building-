// FFC Building : fonctionnement hors connexion
const CACHE = 'ffc-building-v10';
const FILES = [
  './', 'index.html', 'manifest.webmanifest',
  'firebase-config.js', 'vendor/jspdf.umd.min.js', 'vendor/jspdf.plugin.autotable.min.js',
  'vendor/firebase-app-compat.js', 'vendor/firebase-auth-compat.js', 'vendor/firebase-firestore-compat.js',
  'fonts/sg-400.woff2', 'fonts/sg-500.woff2', 'fonts/sg-700.woff2', 'fonts/sg-800.woff2',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-512.png', 'icons/apple-touch-icon.png', 'icons/favicon.svg'
];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (r.mode === 'navigate' || new URL(r.url).pathname.endsWith('/firebase-config.js')) {
    // la page : version en ligne si possible, sinon celle gardée sur le téléphone
    const key = r.mode === 'navigate' ? 'index.html' : 'firebase-config.js';
    e.respondWith(fetch(r).then(res => { const c = res.clone(); caches.open(CACHE).then(k => k.put(key, c)); return res; })
      .catch(() => caches.match(key)));
    return;
  }
  e.respondWith(caches.match(r, {ignoreSearch: true}).then(hit => hit || fetch(r).then(res => {
    if (res.ok) { const c = res.clone(); caches.open(CACHE).then(k => k.put(r, c)); }
    return res;
  })));
});
