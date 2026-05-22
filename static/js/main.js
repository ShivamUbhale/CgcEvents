/* ═══════════════════════════════════════════════════════════
   CGCEventHub — Main JavaScript
   ═══════════════════════════════════════════════════════════ */

'use strict';

/* ─────────────────────────────────────────────
   1. AOS INIT
───────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', function () {
  if (typeof AOS !== 'undefined') {
    AOS.init({ duration: 700, once: true, offset: 60 });
  }
});

/* ─────────────────────────────────────────────
   2. NAVBAR SCROLL EFFECT
───────────────────────────────────────────── */
(function () {
  var navbar = document.querySelector('.navbar');
  if (!navbar) return;

  function onScroll() {
    if (window.scrollY > 50) {
      navbar.classList.add('scrolled');
    } else {
      navbar.classList.remove('scrolled');
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll(); // run on load
})();

/* ─────────────────────────────────────────────
   3. MOBILE MENU TOGGLE
───────────────────────────────────────────── */
(function () {
  var hamburger = document.getElementById('hamburgerBtn');
  var mobileMenu = document.getElementById('mobileMenu');
  if (!hamburger || !mobileMenu) return;

  hamburger.addEventListener('click', function () {
    var isOpen = mobileMenu.classList.toggle('open');
    hamburger.setAttribute('aria-expanded', String(isOpen));
    var spans = hamburger.querySelectorAll('span');
    if (isOpen) {
      if (spans[0]) spans[0].style.transform = 'rotate(45deg) translate(5px, 5px)';
      if (spans[1]) spans[1].style.opacity = '0';
      if (spans[2]) spans[2].style.transform = 'rotate(-45deg) translate(5px, -5px)';
    } else {
      spans.forEach(function (s) { s.style.transform = ''; s.style.opacity = ''; });
    }
  });

  // Close on outside click
  document.addEventListener('click', function (e) {
    if (!hamburger.contains(e.target) && !mobileMenu.contains(e.target)) {
      mobileMenu.classList.remove('open');
      hamburger.setAttribute('aria-expanded', 'false');
      hamburger.querySelectorAll('span').forEach(function (s) { s.style.transform = ''; s.style.opacity = ''; });
    }
  });
})();

/* ─────────────────────────────────────────────
   4. AUTO-DISMISS TOAST MESSAGES
───────────────────────────────────────────── */
(function () {
  var toasts = document.querySelectorAll('.alert-toast');
  toasts.forEach(function (toast) {
    // Close button
    var btn = toast.querySelector('.alert-toast__close');
    if (btn) {
      btn.addEventListener('click', function () { dismissToast(toast); });
    }
    // Auto-dismiss after 4 seconds
    setTimeout(function () { dismissToast(toast); }, 4000);
  });

  function dismissToast(toast) {
    toast.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    setTimeout(function () {
      if (toast.parentNode) toast.parentNode.removeChild(toast);
    }, 400);
  }
})();

/* ─────────────────────────────────────────────
   5. LIGHTBOX
───────────────────────────────────────────── */
(function () {
  var overlay = document.getElementById('lightboxOverlay');
  var img = document.getElementById('lightboxImg');
  var caption = document.getElementById('lightboxCaption');
  var closeBtn = document.getElementById('lightboxClose');

  if (!overlay || !img) return;

  // Open triggers: any [data-lightbox] element
  document.querySelectorAll('[data-lightbox]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      e.preventDefault();
      var src = el.getAttribute('data-lightbox') || el.href || el.querySelector('img').src;
      var cap = el.getAttribute('data-caption') || '';
      img.src = src;
      if (caption) caption.textContent = cap;
      overlay.classList.add('active');
      document.body.style.overflow = 'hidden';
    });
  });

  function closeLightbox() {
    overlay.classList.remove('active');
    document.body.style.overflow = '';
    img.src = '';
  }

  if (closeBtn) closeBtn.addEventListener('click', closeLightbox);
  overlay.addEventListener('click', function (e) {
    if (e.target === overlay) closeLightbox();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeLightbox();
  });
})();

/* ─────────────────────────────────────────────
   6. DASHBOARD SIDEBAR TOGGLE (MOBILE)
───────────────────────────────────────────── */
(function () {
  var sidebarToggle = document.getElementById('sidebarToggle');
  var sidebar = document.querySelector('.dashboard-sidebar');
  var overlay = document.getElementById('sidebarOverlay');
  if (!sidebarToggle || !sidebar) return;

  function openSidebar() {
    sidebar.classList.add('sidebar-open');
    if (overlay) overlay.classList.add('active');
    document.body.style.overflow = 'hidden';
  }
  function closeSidebar() {
    sidebar.classList.remove('sidebar-open');
    if (overlay) overlay.classList.remove('active');
    document.body.style.overflow = '';
  }

  sidebarToggle.addEventListener('click', function () {
    if (sidebar.classList.contains('sidebar-open')) closeSidebar();
    else openSidebar();
  });
  if (overlay) overlay.addEventListener('click', closeSidebar);
})();

/* ─────────────────────────────────────────────
   7. SMOOTH SCROLL FOR ANCHOR LINKS
───────────────────────────────────────────── */
document.querySelectorAll('a[href^="#"]').forEach(function (link) {
  link.addEventListener('click', function (e) {
    var target = document.querySelector(link.getAttribute('href'));
    if (target) {
      e.preventDefault();
      var offset = 80;
      var top = target.getBoundingClientRect().top + window.scrollY - offset;
      window.scrollTo({ top: top, behavior: 'smooth' });
    }
  });
});

/* ─────────────────────────────────────────────
   8. PASSWORD SHOW/HIDE TOGGLE
───────────────────────────────────────────── */
document.querySelectorAll('.input-icon-right[data-toggle-pw]').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var targetId = btn.getAttribute('data-toggle-pw');
    var input = document.getElementById(targetId);
    if (!input) return;
    var isPassword = input.type === 'password';
    input.type = isPassword ? 'text' : 'password';
    var icon = btn.querySelector('i');
    if (icon) {
      icon.className = isPassword ? 'bi bi-eye-slash' : 'bi bi-eye';
    }
  });
});

/* ─────────────────────────────────────────────
   9. GALLERY FILTER EVENT CHIPS (no page reload)
───────────────────────────────────────────── */
// Handled by server-side GET params — filter chips just submit forms

/* ─────────────────────────────────────────────
   10. CONFIRM DIALOGS (already inline via onsubmit)
───────────────────────────────────────────── */

/* ─────────────────────────────────────────────
   11. MARK ALERT AS READ (AJAX)
───────────────────────────────────────────── */
document.querySelectorAll('.btn-mark-read[data-alert-id]').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var alertId = btn.getAttribute('data-alert-id');
    var csrfToken = document.querySelector('[name=csrfmiddlewaretoken]');
    if (!csrfToken) return;

    fetch('/alerts/mark-read/' + alertId + '/', {
      method: 'POST',
      headers: { 'X-CSRFToken': csrfToken.value, 'Content-Type': 'application/json' },
      credentials: 'same-origin'
    }).then(function (r) {
      if (r.ok) {
        var card = btn.closest('.alert-card');
        if (card) card.classList.add('is-read');
        btn.textContent = 'Read';
        btn.disabled = true;
      }
    }).catch(function () {});
  });
});
