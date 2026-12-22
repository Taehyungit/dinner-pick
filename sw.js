// 네트워크 우선 → 실패하면 캐시 (배포 후 바로 최신 버전이 보이고, 오프라인에서도 열려요)
const CACHE = 'dinner-pick-v26';
const SHELL = ['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png', './icons/yummi.png', './icons/yummi-float.png', './icons/yummi-clearD.png', './icons/yummi-hotD.png', './icons/yummi-rainD.png', './icons/yummi-windD.png', './icons/yummi-starN.png', './icons/yummi-rainN.png', './icons/yummi-snowN.png', './icons/yummi-fogN.png', './icons/face-joy.png', './icons/face-ponder.png', './icons/face-drool.png', './icons/face-wow.png', './icons/face-sulk.png', './icons/face-nope.png', './icons/face-wink.png', './icons/face-full.png', './icons/face-joy-up.png', './icons/face-ponder-up.png', './icons/face-drool-up.png', './icons/face-wow-up.png', './icons/face-sulk-up.png', './icons/face-nope-up.png', './icons/face-wink-up.png', './icons/face-full-up.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== CACHE).map(x => caches.delete(x)))).then(() => clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return; // 날씨 API·폰트는 건드리지 않아요
  // 오류 응답은 저장하지 않아요. 오프라인에서 /?room=… 같은 링크는 저장해 둔 첫 화면으로 열어요
  e.respondWith(fetch(e.request).then(r => { if (r.status === 200) { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: e.request.mode === 'navigate' })));
});
