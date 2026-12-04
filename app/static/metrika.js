/* Yandex Metrica for the public site (landing and free tools). Not loaded in the cabinet.
   Set ID to the counter number from metrika.yandex.ru; while it is 0 nothing is loaded.
   Goals to create in Metrica (type "JavaScript event", identifier as below):
     whatsapp, telegram, signup_form   — clicks on the contact links
     probnik_finish, probnik_share     — test finished, result card shared
     trainer_finish, zadacha_answer    — trainer session finished, task of the day answered */
(function () {
  var ID = 0;
  window.musGoal = function (name) {
    if (ID && typeof window.ym === 'function') window.ym(ID, 'reachGoal', name);
  };
  if (!ID) return;
  (function (m, e, t, r, i, k, a) {
    m[i] = m[i] || function () { (m[i].a = m[i].a || []).push(arguments); };
    m[i].l = 1 * new Date();
    k = e.createElement(t); a = e.getElementsByTagName(t)[0];
    k.async = 1; k.src = r; a.parentNode.insertBefore(k, a);
  })(window, document, 'script', 'https://mc.yandex.ru/metrika/tag.js', 'ym');
  window.ym(ID, 'init', { clickmap: true, trackLinks: true, accurateTrackBounce: true, webvisor: false });
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    var href = a.href || '';
    if (/\/\/wa\.me\//.test(href)) window.musGoal('whatsapp');
    else if (/\/\/t\.me\//.test(href)) window.musGoal('telegram');
    else if (/forms\.gle|docs\.google\.com\/forms/.test(href)) window.musGoal('signup_form');
  }, true);
})();
