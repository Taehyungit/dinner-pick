// 네트워크 우선 → 실패하면 캐시 (배포 후 바로 최신 버전이 보이고, 오프라인에서도 열려요)
const CACHE = 'dinner-pick-v30';
const SHELL = ['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png', './icons/icon-96.png', './icons/yummi-float.webp', './icons/yummi-clearD.webp', './icons/yummi-hotD.webp', './icons/yummi-rainD.webp', './icons/yummi-windD.webp', './icons/yummi-starN.webp', './icons/yummi-rainN.webp', './icons/yummi-snowN.webp', './icons/yummi-fogN.webp', './icons/face-joy.webp', './icons/face-ponder.webp', './icons/face-drool.webp', './icons/face-wow.webp', './icons/face-sulk.webp', './icons/face-nope.webp', './icons/face-wink.webp', './icons/face-full.webp', './icons/face-joy-up.webp', './icons/face-ponder-up.webp', './icons/face-drool-up.webp', './icons/face-wow-up.webp', './icons/face-sulk-up.webp', './icons/face-nope-up.webp', './icons/face-wink-up.webp', './icons/face-full-up.webp'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== CACHE).map(x => caches.delete(x)))).then(() => clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return; // 날씨 API·폰트는 건드리지 않아요
  // 오류 응답은 저장하지 않아요. /?room=… 같은 링크도 첫 화면 한 벌로만 저장해요
  const nav = e.request.mode === 'navigate', hit = () => caches.match(e.request, { ignoreSearch: true });
  const net = fetch(e.request).then(r => { if (r.status === 200) { const c = r.clone(); caches.open(CACHE).then(x => x.put(nav ? u.origin + u.pathname : e.request, c)); } return r; });
  // 신호가 약해 3.5초 넘게 답이 없으면 저장해 둔 화면부터 열어요
  e.respondWith(nav ? Promise.race([net, new Promise(r => setTimeout(r, 3500)).then(hit).then(r => r || net)]).catch(hit) : net.catch(hit));
});
