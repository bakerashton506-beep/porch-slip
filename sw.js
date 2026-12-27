// Keeps the app opening on weak porch wifi, and catches screenshots shared from the phone.
const SHELL = 'porch-slip-1', INBOX = 'porch-slip-inbox';
self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(['./', './manifest.webmanifest', './icon-192.png'])));
  self.skipWaiting();
});
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k !== SHELL && k !== INBOX).map(k => caches.delete(k))))
    .then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (u.origin !== location.origin) return;
  if (e.request.method === 'POST' && u.pathname.endsWith('/share')) {
    e.respondWith((async () => {
      try {
        const files = (await e.request.formData()).getAll('shots').filter(f => f && f.size);
        await caches.delete(INBOX);
        const c = await caches.open(INBOX);
        for (let i = 0; i < files.length; i++)
          await c.put('./inbox-' + i, new Response(files[i], {headers: {'Content-Type': files[i].type || 'image/png'}}));
      } catch (err) {}
      return Response.redirect('./?shared=1', 303);
    })());
    return;
  }
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok && !u.search) { const copy = r.clone(); caches.open(SHELL).then(c => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request, {ignoreSearch: true}).then(r => r || caches.match('./'))));
});
