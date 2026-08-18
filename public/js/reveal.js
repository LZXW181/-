(function () {
  'use strict';

  // Ensure JS mode is on (also handled inline in <head> to avoid flash).
  var root = document.documentElement;
  root.classList.remove('no-js');
  root.classList.add('js');

  var els = Array.prototype.slice.call(document.querySelectorAll('[data-reveal]'));

  // Apply per-element stagger delay (used by both fade-in and number pop).
  els.forEach(function (el) {
    var d = parseFloat(el.getAttribute('data-reveal-delay')) || 0;
    el.style.transitionDelay = d + 's';
    var num = el.querySelector('.num');
    if (num) { num.style.animationDelay = d + 's'; }
  });

  // Header feedback on BOTH scroll directions:
  //  - scroll down  -> add .scrolled (compact bar + red shadow)
  //  - scroll up    -> remove .scrolled (restore full height)
  //  - at very top  -> remove .scrolled
  function bindHeader() {
    var header = document.querySelector('.site-header');
    if (!header) { return; }
    var lastY = window.scrollY || 0;
    var ticking = false;
    function update() {
      var y = window.scrollY || 0;
      if (y <= 8) {
        header.classList.remove('scrolled');
      } else if (y > lastY) {
        header.classList.add('scrolled');
      } else if (y < lastY) {
        header.classList.remove('scrolled');
      }
      lastY = y;
      ticking = false;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  // Fallback: no IntersectionObserver support -> just show everything.
  if (!('IntersectionObserver' in window)) {
    els.forEach(function (el) { el.classList.add('is-visible'); });
    bindHeader();
    return;
  }

  // Bidirectional reveal: animate IN on enter, animate OUT on leave.
  // Elements are visible only while in the viewport, so the entrance
  // animation replays whether you scroll down OR up -> symmetric motion.
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) {
        e.target.classList.add('is-visible');
      } else {
        e.target.classList.remove('is-visible');
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });

  els.forEach(function (el) { io.observe(el); });
  bindHeader();
})();
