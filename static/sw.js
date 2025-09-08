// Service Worker para Aetheria PWA
const CACHE_NAME = 'aetheria-v1';
const urlsToCache = [
  '/',
  '/static/css/main.css',
  '/static/css/boat_game.css',
  '/static/css/balloon_game.css',
  '/static/js/main.js',
  '/static/js/boat_game.js',
  '/static/js/balloon_game.js'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => {
        if (response) {
          return response;
        }
        return fetch(event.request);
      })
  );
});
