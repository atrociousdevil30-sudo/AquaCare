// Service Worker for Offline Caching
const CACHE_NAME = 'aquaculture-v4';
const STATIC_ASSETS = [
    '/',
    '/index.html',
    '/chatbot.html',
    '/disease.html',
    '/feeding.html',
    '/water.html',
    '/dashboard.html',
    '/css/style.css',
    '/js/main.js',
    '/js/offline-data.js',
    '/manifest.json'
];

// Install - Cache static assets
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => {
                console.log('Caching static assets');
                return cache.addAll(STATIC_ASSETS);
            })
            .catch((err) => {
                console.error('Cache install failed:', err);
            })
    );
    self.skipWaiting();
});

// Activate - Clean up old caches
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter((name) => name !== CACHE_NAME)
                    .map((name) => caches.delete(name))
            );
        })
    );
    self.clients.claim();
});

// Fetch - Serve from cache or network
self.addEventListener('fetch', (event) => {
    // Skip non-GET requests
    if (event.request.method !== 'GET') return;

    // Handle API calls with offline fallback
    if (event.request.url.includes('/api/')) {
        event.respondWith(
            caches.match(event.request).then((cachedResponse) => {
                // Try network first
                return fetch(event.request)
                    .then((networkResponse) => {
                        // Cache successful responses
                        if (networkResponse.ok) {
                            const cacheCopy = networkResponse.clone();
                            caches.open(CACHE_NAME).then((cache) => {
                                cache.put(event.request, cacheCopy);
                            });
                        }
                        return networkResponse;
                    })
                    .catch(() => {
                        // Return cached response if available
                        if (cachedResponse) {
                            return cachedResponse;
                        }
                        // Return offline fallback
                        return new Response(
                            JSON.stringify({
                                error: 'offline',
                                offline: true,
                                message: 'Using offline mode - some features may be limited'
                            }),
                            {
                                headers: { 'Content-Type': 'application/json' }
                            }
                        );
                    });
            })
        );
        return;
    }

    // Cache strategy: Cache-first for static assets (offline-first)
    event.respondWith(
        caches.match(event.request).then((cachedResponse) => {
            if (cachedResponse) {
                // Return cached version immediately
                return cachedResponse;
            }
            
            // Not in cache, try network
            return fetch(event.request)
                .then((networkResponse) => {
                    // Cache successful responses
                    if (networkResponse.ok) {
                        const cacheCopy = networkResponse.clone();
                        caches.open(CACHE_NAME).then((cache) => {
                            cache.put(event.request, cacheCopy);
                        });
                    }
                    return networkResponse;
                })
                .catch(() => {
                    // Network failed and no cache - return offline page
                    return caches.match('/index.html');
                });
        })
    );
});

// Background sync for offline form submissions
self.addEventListener('sync', (event) => {
    if (event.tag === 'sync-forms') {
        event.waitUntil(syncOfflineForms());
    }
});

async function syncOfflineForms() {
    // This would sync any forms submitted while offline
    // Implementation depends on your storage strategy
    console.log('Syncing offline forms...');
}
