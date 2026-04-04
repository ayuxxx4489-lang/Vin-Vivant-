// ========================================
// Vin Vivant — Script
// ========================================

(function () {
  'use strict';

  // ナビゲーション: スクロール時のスタイル変更
  const nav = document.getElementById('nav');

  function updateNav() {
    if (window.scrollY > 60) {
      nav.classList.add('scrolled');
    } else {
      nav.classList.remove('scrolled');
    }
  }

  window.addEventListener('scroll', updateNav, { passive: true });
  updateNav();

  // モバイルメニュー
  const navToggle = document.getElementById('navToggle');
  const navLinks = document.getElementById('navLinks');

  navToggle.addEventListener('click', function () {
    navLinks.classList.toggle('active');
  });

  // メニューリンクをクリックしたら閉じる
  navLinks.querySelectorAll('a').forEach(function (link) {
    link.addEventListener('click', function () {
      navLinks.classList.remove('active');
    });
  });

  // スクロールアニメーション (Intersection Observer)
  var revealTargets = document.querySelectorAll(
    '.section-label, .section-title, .section-intro, ' +
    '.about-image, .about-text, ' +
    '.card, ' +
    '.winebar-text, .winebar-visual, ' +
    '.activity-item, ' +
    '.sns-card'
  );

  revealTargets.forEach(function (el) {
    el.classList.add('reveal');
  });

  var observer = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.15, rootMargin: '0px 0px -40px 0px' }
  );

  revealTargets.forEach(function (el) {
    observer.observe(el);
  });

  // スムーススクロール（Safari対応）
  document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
    anchor.addEventListener('click', function (e) {
      var targetId = this.getAttribute('href');
      if (targetId === '#') return;

      var target = document.querySelector(targetId);
      if (target) {
        e.preventDefault();
        var offsetTop = target.getBoundingClientRect().top + window.pageYOffset - 60;
        window.scrollTo({ top: offsetTop, behavior: 'smooth' });
      }
    });
  });
})();
