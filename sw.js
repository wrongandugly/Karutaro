/* AGAINDEX · service worker mínimo e honesto.
   Regra da casa: página nova nunca fica presa em cache velho.
   HTML é sempre rede primeiro; o cache só entra quando a rede falha
   (offline), pra casa abrir mesmo sem internet. */
'use strict';

var VERSAO = 'againdex-v6-2026-12-16-salas-icones-v3';
var ESSENCIAL = [
  'casa/',
  'casa/instalar/',
  'casa/contador/',
  'casa/timer/',
  'casa/cards/',
  'casa/weatherfit.html',
  'casa/en/',
  'casa/ja/',
  'casa/en/contador/',
  'casa/ja/contador/',
  'casa/en/timer/',
  'casa/ja/timer/',
  'casa/ja/pet/',
  'casa/en/pet/',
  'diretorio/en/michi-no-eki.html',
  'diretorio/ja/michi-no-eki.html',
  'diretorio/en/banhos.html',
  'diretorio/ja/banhos.html',
  'manifest.webmanifest',
  'pwa/casa-pt.webmanifest',
  'pwa/casa-en.webmanifest',
  'pwa/casa-ja.webmanifest',
  'pwa/weatherfit-pt.webmanifest',
  'pwa/weatherfit-en.webmanifest',
  'pwa/weatherfit-ja.webmanifest',
  'pwa/cards-pt.webmanifest',
  'pwa/cards-en.webmanifest',
  'pwa/cards-ja.webmanifest',
  'pwa/contador-pt.webmanifest',
  'pwa/contador-en.webmanifest',
  'pwa/contador-ja.webmanifest',
  'pwa/timer-pt.webmanifest',
  'pwa/timer-en.webmanifest',
  'pwa/timer-ja.webmanifest',
  'icons/icon-192.png',
  'icons/icon-512.png',
  'icons/icon-maskable-512.png',
  'icons/apple-touch-icon.png'
];

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(VERSAO).then(function (c) {
      /* um item que falhar não derruba a instalação inteira */
      return Promise.all(ESSENCIAL.map(function (u) {
        return c.add(u).catch(function () { return null; });
      }));
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (nomes) {
      return Promise.all(nomes.map(function (n) {
        return n === VERSAO ? null : caches.delete(n);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return; /* dado ao vivo nunca é cacheado */

  var ehPagina = req.mode === 'navigate' ||
    (req.headers.get('accept') || '').indexOf('text/html') !== -1;

  if (ehPagina) {
    /* rede primeiro: a versão nova sempre ganha; cache é só o plano B offline */
    e.respondWith(
      fetch(req, { cache: 'no-cache' }).then(function (resp) {
        if (resp && resp.ok) {
          var copia = resp.clone();
          caches.open(VERSAO).then(function (c) { c.put(req, copia); });
        }
        return resp;
      }).catch(function () {
        return caches.match(req, { ignoreSearch: true }).then(function (hit) {
          return hit || caches.match('casa/');
        });
      })
    );
    return;
  }

  /* imagens e arquivos: cache primeiro, rede atualiza por trás */
  e.respondWith(
    caches.match(req).then(function (hit) {
      var rede = fetch(req).then(function (resp) {
        if (resp && resp.ok) {
          var copia = resp.clone();
          caches.open(VERSAO).then(function (c) { c.put(req, copia); });
        }
        return resp;
      }).catch(function () { return hit; });
      return hit || rede;
    })
  );
});
