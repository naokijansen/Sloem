const CACHE_NAME = 'sloem-v2';
const APP_SHELL = [
  './',
  './index.html',
  './src/app.jsx',
  './src/daily-poem.jsx',
  './src/data.jsx',
  './src/ios-frame.jsx',
  './src/onboarding.jsx',
  './src/screens.jsx',
  './src/tabbar.jsx',
  './src/theme.jsx',
  './src/tweaks-panel.jsx',
  './manifest.webmanifest',
  './assets/icon.png'
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(APP_SHELL)));
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(key => key !== CACHE_NAME).map(key => caches.delete(key))))
  );
});

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  event.respondWith(
    caches.match(event.request).then(cached => cached || fetch(event.request).then(response => {
      const copy = response.clone();
      caches.open(CACHE_NAME).then(cache => cache.put(event.request, copy));
      return response;
    }))
  );
});
