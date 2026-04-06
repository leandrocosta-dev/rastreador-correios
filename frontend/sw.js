const CACHE_NAME = 'rastreador-v1';
const ASSETS_TO_CACHE = [
    './',
    './index.html',
    './styles.css',
    './app.js',
    './manifest.json'
];

// Instalar e cachear assets
self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => {
            return cache.addAll(ASSETS_TO_CACHE).catch(err => {
                console.log('Alguns assets não puderam ser cacheados:', err);
            });
        })
    );
    self.skipWaiting();
});

// Ativar e limpar caches antigos
self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => {
                    if (cacheName !== CACHE_NAME) {
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
    self.clients.claim();
});

// Estratégia: Network first, com fallback para cache
self.addEventListener('fetch', event => {
    // Para requisições HTML, CSS, JS - usar cache como fallback
    if (event.request.url.includes('/api/')) {
        // Para requisições de API - tentar rede primeiro
        event.respondWith(
            fetch(event.request)
                .then(response => {
                    return response;
                })
                .catch(() => {
                    return caches.match(event.request);
                })
        );
    } else {
        // Para assets estáticos - usar cache primeiro
        event.respondWith(
            caches.match(event.request).then(response => {
                return response || fetch(event.request);
            })
        );
    }
});

// Receber mensagens de push notifications
self.addEventListener('push', event => {
    if (!event.data) return;

    const data = event.data.json();
    const options = {
        body: data.body || 'Nova atualização',
        icon: '📦',
        badge: '📦',
        tag: 'rastreador-notification',
        requireInteraction: true
    };

    event.waitUntil(
        self.registration.showNotification(data.title || 'Rastreador', options)
    );
});

// Manipular clique em notificação
self.addEventListener('notificationclick', event => {
    event.notification.close();

    event.waitUntil(
        clients.matchAll({ type: 'window', includeUncontrolled: true }).then(clientList => {
            // Procurar por janela já aberta
            for (let client of clientList) {
                if (client.url === '/' && 'focus' in client) {
                    return client.focus();
                }
            }
            // Abrir nova janela se não existir
            if (clients.openWindow) {
                return clients.openWindow('/');
            }
        })
    );
});
