/* 长征路线滚动条
 * 用红二十五军长征路线（何家冲 → 陕北）替换默认滚动条：
 *   - 轨道为一条蜿蜒山路（SVG path），小红旗随滚动进度上行
 *   - 轨道可点击，跳到对应位置
 *   - 滚到底部浮出「薪火相传，接力有你」
 * 降级策略（保留原生滚动条、不插入轨道）：
 *   - 系统开启"减少动态效果"偏好
 *   - 触屏设备
 *   - 视口 ≤ 900px（移动端收窄会遮挡内容）
 */
(function () {
  'use strict';

  var reduce  = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var isTouch = ('ontouchstart' in window) || navigator.maxTouchPoints > 0;
  var narrow  = window.matchMedia('(max-width: 900px)').matches;
  if (reduce || isTouch || narrow) return;

  document.documentElement.classList.add('journey-on');

  var rail = document.createElement('div');
  rail.className = 'journey-rail';
  rail.setAttribute('aria-hidden', 'true');
  rail.innerHTML =
    '<svg class="journey-path" viewBox="0 0 24 100" preserveAspectRatio="none" aria-hidden="true">' +
      '<path d="M12 99.5 C5.2 91 18.8 84 12 76 C5.2 68 18.8 61 12 53 ' +
               'C5.2 45 18.8 38 12 30 C6 22 18 15 12 6.5" ' +
              'fill="none" stroke="rgba(200,16,46,.22)" stroke-width="1.5" stroke-linecap="round"/>' +
    '</svg>' +
    '<div class="journey-flag">' +
      '<svg viewBox="0 0 16 16" aria-hidden="true">' +
        '<path d="M3.4 1.2 V14.8" stroke="#C8102E" stroke-width="1.7" stroke-linecap="round"/>' +
        '<path d="M4.1 2.2 H12.4 L10 5.2 L12.4 8.2 H4.1 Z" fill="#C8102E"/>' +
      '</svg>' +
    '</div>' +
    '<div class="journey-tip">薪火相传，接力有你</div>';
  document.body.appendChild(rail);

  var flag = rail.querySelector('.journey-flag');
  var tipTimer = null;

  function update() {
    var doc = document.documentElement;
    var max = doc.scrollHeight - doc.clientHeight;
    var y = window.pageYOffset || doc.scrollTop || 0;
    var p = max > 0 ? Math.min(1, Math.max(0, y / max)) : 0;

    flag.style.top = (100 - p * 100) + '%';

    if (p > 0.985) {
      if (!rail.classList.contains('at-end')) {
        rail.classList.add('at-end');
        clearTimeout(tipTimer);
        tipTimer = setTimeout(function () { rail.classList.remove('at-end'); }, 2800);
      }
    } else if (rail.classList.contains('at-end')) {
      rail.classList.remove('at-end');
      clearTimeout(tipTimer);
    }
  }

  var raf = null;
  window.addEventListener('scroll', function () {
    if (raf) return;
    raf = requestAnimationFrame(function () { raf = null; update(); });
  }, { passive: true });
  window.addEventListener('resize', update, { passive: true });

  /* 点击轨道跳到对应位置 */
  rail.addEventListener('click', function (e) {
    var rect = rail.getBoundingClientRect();
    var p = 1 - (e.clientY - rect.top) / rect.height;
    p = Math.min(1, Math.max(0, p));
    var doc = document.documentElement;
    window.scrollTo({ top: p * (doc.scrollHeight - doc.clientHeight), behavior: 'smooth' });
  });

  update();
})();
