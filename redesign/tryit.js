/* Briefly try-it widget: one logic, three skins.
   Markup contract (all text lives in the HTML, so the page reads fine without JS):
   [data-tryit]                        root
     [data-client="id"]                client buttons (aria-pressed)
     [data-panel="id"]                 one alert + brief panel per client (hidden unless active)
     [data-q="id"]                     question buttons (aria-pressed)
     [data-a="id"]                     one answer per question (hidden unless active)
   Without JS every panel and answer is visible. With JS, the root gets .ti-on,
   the first client and no question are active, and answers type in. */
(function () {
  function init(root) {
    root.classList.add('ti-on');
    var clients = root.querySelectorAll('[data-client]');
    var panels = root.querySelectorAll('[data-panel]');
    var qs = root.querySelectorAll('[data-q]');
    var answers = root.querySelectorAll('[data-a]');
    var reduced = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    function pick(list, attr, id) {
      list.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute(attr) === id ? 'true' : 'false'); });
    }
    function show(list, attr, id) {
      list.forEach(function (p) { var on = p.getAttribute(attr) === id; p.hidden = !on; p.classList.toggle('ti-in', false); if (on) { void p.offsetWidth; p.classList.add('ti-in'); } });
    }
    function type(el) {
      var t = el.querySelector('[data-type]');
      if (!t || reduced) return;
      var full = t.getAttribute('data-full') || t.textContent;
      t.setAttribute('data-full', full);
      var i = 0; t.textContent = '';
      clearInterval(t._iv);
      t._iv = setInterval(function () { i += 3; t.textContent = full.slice(0, i); if (i >= full.length) { clearInterval(t._iv); el.classList.add('ti-done'); } }, 16);
      el.classList.remove('ti-done');
    }
    clients.forEach(function (b) { b.addEventListener('click', function () { var id = b.getAttribute('data-client'); pick(clients, 'data-client', id); show(panels, 'data-panel', id); }); });
    qs.forEach(function (b) { b.addEventListener('click', function () { var id = b.getAttribute('data-q'); pick(qs, 'data-q', id); show(answers, 'data-a', id); answers.forEach(function (a) { if (!a.hidden) type(a); }); }); });
    if (clients[0]) clients[0].click();
    answers.forEach(function (a) { a.hidden = true; });
  }
  /* Scroll motion: elements with [data-reveal] get .rv-in when they enter the view.
     [data-bar] elements get their --w set from data-bar (a percent) when revealed.
     [data-count] elements count up to their text value once. */
  function reveal() {
    var els = document.querySelectorAll('[data-reveal]');
    document.documentElement.classList.add('rv-on');
    function go(el) {
      el.classList.add('rv-in');
      el.querySelectorAll('[data-bar]').forEach(function (b) { b.style.setProperty('--w', b.getAttribute('data-bar') + '%'); });
      el.querySelectorAll('[data-count]').forEach(function (c) {
        if (c._done) return; c._done = true;
        var end = parseFloat(c.getAttribute('data-count')), pre = c.getAttribute('data-pre') || '', suf = c.getAttribute('data-suf') || '', dec = (c.getAttribute('data-count').split('.')[1] || '').length;
        if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) { c.textContent = pre + end.toFixed(dec) + suf; return; }
        var t0 = performance.now();
        (function step(t) { var k = Math.max(0, Math.min(1, (t - t0) / 900)); k = 1 - Math.pow(1 - k, 3); c.textContent = pre + (end * k).toFixed(dec) + suf; if (k < 1) requestAnimationFrame(step); })(t0);
      });
    }
    if (!('IntersectionObserver' in window)) { els.forEach(go); return; }
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { go(e.target); io.unobserve(e.target); } }); }, { threshold: 0.25 });
    els.forEach(function (el) { io.observe(el); });
    setTimeout(function () { els.forEach(function (el) { var r = el.getBoundingClientRect(); if (r.top < innerHeight && r.bottom > 0) go(el); }); }, 50);
  }
  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('[data-tryit]').forEach(init);
    reveal();
  });
})();
