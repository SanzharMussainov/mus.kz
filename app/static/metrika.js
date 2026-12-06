/* First-party visit counter for the public site (landing and free tools). Not loaded in the cabinet.
   Sends a small anonymous beacon to the cabinet (POST /hit): page path, referrer site, goal name.
   No cookies, no third-party services; the cabinet keeps no IP or browser string.
   Goals: whatsapp, telegram, signup_form   — clicks on the contact links
          probnik_finish, probnik_share     — test finished, result card shared
          trainer_finish, zadacha_answer    — trainer session finished, task of the day answered
   Results: cabinet → Статистика сайта (/admin/stats). */
(function () {
  var ENDPOINT = 'https://mus-kz.onrender.com/hit';
  var loc = window.location;
  var local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(loc.hostname);
  var dnt = navigator.doNotTrack === '1' || navigator.doNotTrack === 'yes' || window.doNotTrack === '1';
  // Local builds and tests are not counted unless the address has ?track=1.
  var enabled = !dnt && (!local || /[?&]track=1(&|$)/.test(loc.search));
  // For local testing only: window.MUS_HIT_URL points the beacons at a local cabinet.
  var url = (local && window.MUS_HIT_URL) || ENDPOINT;

  function send(data) {
    if (!enabled) return;
    var body = JSON.stringify(data);
    // A string body goes as text/plain: a simple cross-origin request without a preflight.
    try { if (navigator.sendBeacon && navigator.sendBeacon(url, body)) return; } catch (e) {}
    try { fetch(url, { method: 'POST', body: body, keepalive: true, mode: 'no-cors', credentials: 'omit' }); } catch (e) {}
  }

  function referrerOrigin() {
    // Only the site the visitor came from, never the full address (it can hold search queries).
    try { return document.referrer ? new URL(document.referrer).origin : ''; } catch (e) { return ''; }
  }

  window.musGoal = function (name) {
    send({ k: 'goal', p: loc.pathname, g: String(name) });
  };
  send({ k: 'view', p: loc.pathname, r: referrerOrigin() });

  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    var href = a.href || '';
    if (/\/\/wa\.me\//.test(href)) window.musGoal('whatsapp');
    else if (/\/\/t\.me\//.test(href)) window.musGoal('telegram');
    else if (/forms\.gle|docs\.google\.com\/forms/.test(href)) window.musGoal('signup_form');
  }, true);
})();
