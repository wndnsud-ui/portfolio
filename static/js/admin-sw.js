// 관리자 앱(PWA) 서비스 워커.
// 관리자 화면은 로그인·작성 중인 글이 있어 캐시하지 않는다. 항상 서버에서 받고,
// 인터넷이 끊겼을 때만 미리 넣어 둔 안내 화면을 보여 준다.
const CACHE = 'hy-admin-v1';
const OFFLINE_URL = '/admin/offline';

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.add(new Request(OFFLINE_URL, { cache: 'reload' }))));
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener('fetch', (event) => {
  if (event.request.mode !== 'navigate') return; // 페이지 이동만 다룬다. 저장·업로드 요청은 그대로 통과.
  event.respondWith(
    fetch(event.request).catch(() => caches.match(OFFLINE_URL)),
  );
});
