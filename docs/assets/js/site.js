/* Ferienwohnung Bollenhutzauber – Seitenverhalten ohne Fremdbibliotheken.
   Alles läuft über Ereignis-Delegation am Dokument, damit es auch nach einem
   Sprachwechsel in der eingebetteten Vorschau weiter funktioniert. */
(function () {
  'use strict';
  var doc = document;
  var inFrame = false;
  try { inFrame = window.self !== window.top; } catch (e) { inFrame = true; }

  function rtl() { return doc.documentElement.dir === 'rtl'; }
  function closest(el, sel) { return el && el.closest ? el.closest(sel) : null; }

  /* ---------- Bildansicht ---------- */
  var shots = [], current = 0;
  function lb() { return doc.getElementById('lb'); }
  function show(i) {
    var d = lb();
    if (!d || !shots.length) return;
    current = (i + shots.length) % shots.length;
    var s = shots[current], small = s.querySelector('img');
    var big = d.querySelector('img');
    big.src = s.getAttribute('data-full');
    big.alt = small ? small.alt : '';
    d.querySelector('.lb-count').textContent = (current + 1) + ' / ' + shots.length;
  }
  function openLb(shot) {
    var d = lb();
    if (!d) return;
    shots = Array.prototype.slice.call(doc.querySelectorAll('.shot'));
    show(shots.indexOf(shot));
    if (d.showModal) { if (!d.open) d.showModal(); } else { d.setAttribute('open', ''); }
  }
  function closeLb() {
    var d = lb();
    if (!d) return;
    if (d.close && d.open) d.close(); else d.removeAttribute('open');
  }

  /* ---------- Sprachwechsel in der eingebetteten Vorschau ---------- */
  function softNav(url) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error('load');
      return r.text().then(function (html) {
        var d = new DOMParser().parseFromString(html, 'text/html');
        var have = {};
        doc.head.querySelectorAll('link[rel="stylesheet"]').forEach(function (l) { l.href = l.href; have[l.href] = l; });
        var base = doc.querySelector('base');
        if (!base) { base = doc.createElement('base'); doc.head.insertBefore(base, doc.head.firstChild); }
        base.href = r.url;
        var want = {};
        d.head.querySelectorAll('link[rel="stylesheet"]').forEach(function (l) {
          var abs = new URL(l.getAttribute('href'), r.url).href;
          want[abs] = true;
          if (!have[abs]) { var n = doc.createElement('link'); n.rel = 'stylesheet'; n.href = abs; doc.head.appendChild(n); }
        });
        Object.keys(have).forEach(function (h) { if (!want[h]) have[h].remove(); });
        doc.documentElement.lang = d.documentElement.lang || 'de';
        doc.documentElement.dir = d.documentElement.dir || 'ltr';
        doc.title = d.title;
        doc.body.className = d.body.className;
        doc.body.innerHTML = d.body.innerHTML;
        window.scrollTo(0, 0);
        watchCta();
      });
    });
  }

  /* ---------- Klicks ---------- */
  doc.addEventListener('click', function (e) {
    var t = e.target, body = doc.body, el;

    if ((el = closest(t, '.burger'))) {
      var open = body.classList.toggle('nav-open');
      el.setAttribute('aria-expanded', String(open));
      return;
    }
    var lang = doc.querySelector('.lang');
    if (lang && lang.open && !lang.contains(t)) lang.open = false;

    if ((el = closest(t, '.car-btn'))) {
      var car = closest(el, '.room').querySelector('.car');
      var dir = Number(el.getAttribute('data-dir')) * (rtl() ? -1 : 1);
      car.scrollBy({ left: dir * car.clientWidth * 0.8, behavior: 'smooth' });
      return;
    }
    if ((el = closest(t, '.shot'))) { openLb(el); return; }
    if ((el = closest(t, '[data-lb]'))) {
      var v = el.getAttribute('data-lb');
      if (v === 'close') closeLb(); else show(current + Number(v) * (rtl() ? -1 : 1));
      return;
    }
    if (t === lb()) { closeLb(); return; }

    var a = closest(t, 'a[href]');
    if (!a) return;
    var href = a.getAttribute('href');
    if (href.charAt(0) === '#') {
      if (href.length < 2) return;
      var target = doc.getElementById(href.slice(1));
      if (target) {
        e.preventDefault();
        body.classList.remove('nav-open');
        var b = doc.querySelector('.burger');
        if (b) b.setAttribute('aria-expanded', 'false');
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        if (!inFrame && window.history && history.replaceState) history.replaceState(null, '', href);
      }
      return;
    }
    if (inFrame) {
      var u;
      try { u = new URL(a.href); } catch (err) { return; }
      if (u.origin === location.origin && /\.html$/.test(u.pathname)) {
        e.preventDefault();
        softNav(u.href).catch(function () { location.href = u.href; });
      }
    }
  });

  /* ---------- Tastatur ---------- */
  doc.addEventListener('keydown', function (e) {
    var d = lb();
    if (d && d.open) {
      if (e.key === 'ArrowRight') show(current + (rtl() ? -1 : 1));
      else if (e.key === 'ArrowLeft') show(current - (rtl() ? -1 : 1));
      return;
    }
    if (e.key === 'Escape') {
      var lang = doc.querySelector('.lang');
      if (lang && lang.open) lang.open = false;
      doc.body.classList.remove('nav-open');
      return;
    }
    var car = closest(e.target, '.car');
    if (car && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {
      e.preventDefault();
      car.scrollBy({ left: (e.key === 'ArrowRight' ? 1 : -1) * car.clientWidth * 0.8, behavior: 'smooth' });
    }
  });

  /* ---------- Anfrage ---------- */
  doc.addEventListener('submit', function (e) {
    var f = e.target;
    if (f.id !== 'anfrage-form') return;
    e.preventDefault();
    var ds = f.dataset;
    var val = function (id) { var x = f.querySelector('#' + id); return x ? String(x.value).trim() : ''; };
    var a = val('f-anreise'), b = val('f-abreise'), name = val('f-name');
    var err = f.querySelector('.form-err'), ok = f.querySelector('.form-ok');
    var problem = '';
    if (!a || !b) problem = ds.errDates;
    else if (b <= a) problem = ds.errOrder;
    else if (!name) problem = ds.errName;
    if (problem) { err.textContent = problem; err.hidden = false; ok.hidden = true; return; }
    err.hidden = true;

    var day = function (s) { var p = s.split('-'); return p[2] + '.' + p[1] + '.' + p[0]; };
    var lines = [ds.msg, '',
      ds.lArrival + ': ' + day(a),
      ds.lDeparture + ': ' + day(b),
      ds.lAdults + ': ' + val('f-erwachsene'),
      ds.lChildren + ': ' + val('f-kinder'),
      ds.lName + ': ' + name];
    var extra = val('f-nachricht');
    if (extra) lines.push('', extra);
    var text = lines.join('\n');

    var via = e.submitter && e.submitter.getAttribute('data-via');
    var url = (via === 'mail' && ds.mail)
      ? 'mailto:' + ds.mail + '?subject=' + encodeURIComponent(ds.subject) + '&body=' + encodeURIComponent(text)
      : 'https://wa.me/' + (ds.wa || '') + '?text=' + encodeURIComponent(text);

    var link = ok.querySelector('a');
    link.href = url;
    link.target = '_blank';
    ok.hidden = false;
    try { link.click(); } catch (err2) { /* der sichtbare Link bleibt als Ausweg */ }
  });

  /* ---------- Fester Anfrage-Knopf (Handy) ---------- */
  var io;
  function watchCta() {
    if (!('IntersectionObserver' in window)) return;
    if (io) io.disconnect();
    var hero = doc.querySelector('.hero'), form = doc.getElementById('anfrage'), foot = doc.querySelector('.foot');
    if (!hero || !form) return;
    var seen = {};
    io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { seen[en.target.className || en.target.id] = en.isIntersecting; });
      var hide = Object.keys(seen).some(function (k) { return seen[k]; });
      doc.body.classList.toggle('cta-on', !hide);
    });
    io.observe(hero); io.observe(form); if (foot) io.observe(foot);
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', watchCta); else watchCta();
})();
