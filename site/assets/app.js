// Easy to Learn: menu, chapter filters, solution toggles, TOC highlight. No trackers.
(function () {
  var d = document, root = d.documentElement;
  var burger = d.querySelector('.burger');
  if (burger) burger.addEventListener('click', function () {
    var open = d.body.classList.toggle('nav-open');
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    var t = burger.querySelector('.burger-t'); if (t) t.textContent = open ? 'Закрыть' : 'Меню';
  });
  d.querySelectorAll('.nav a').forEach(function (a) {
    a.addEventListener('click', function () { d.body.classList.remove('nav-open'); });
  });

  // show / hide all solutions of one problems block: the bar sits under a "Задачи" heading and acts on the
  // siblings up to the next h2 (TG 8923)
  d.querySelectorAll('[data-all]').forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.dataset.all === 'open';
      for (var el = b.closest('.sol-tools').nextElementSibling; el && el.tagName !== 'H2'; el = el.nextElementSibling) {
        el.querySelectorAll('details.sol, details.hint').forEach(function (x) {
          if (open && x.classList.contains('hint')) return;
          x.open = open;
        });
      }
    });
  });

  // a link to a solution anchor opens it
  function openTarget() {
    if (!location.hash) return;
    var el = d.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!el) return;
    var p = el.closest('details');
    while (p) { p.open = true; p = p.parentElement && p.parentElement.closest('details'); }
  }
  window.addEventListener('hashchange', openTarget);
  openTarget();

  // TOC highlight
  var links = d.querySelectorAll('.toc-in a[href^="#"]');
  if (links.length && 'IntersectionObserver' in window) {
    var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) {
          links.forEach(function (a) { a.classList.remove('cur'); });
          var a = map[e.target.id]; if (a) a.classList.add('cur');
        }
      });
    }, {rootMargin: '-80px 0px -70% 0px'});
    Object.keys(map).forEach(function (id) { var el = d.getElementById(id); if (el) io.observe(el); });
  }
})();
