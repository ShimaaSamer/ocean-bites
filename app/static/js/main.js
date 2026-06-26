/* ═══════════════════════════════════════════════════════
   OCEAN DINE — Main JavaScript
   ═══════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initNavbar();
  initAnimations();
  initCart();
  initFlash();
});

// ── Theme System ─────────────────────────────────────────────────
function initTheme() {
  const saved = localStorage.getItem('od-theme') || 'light';
  applyTheme(saved);

  document.querySelectorAll('.theme-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const current = document.documentElement.getAttribute('data-theme') || 'light';
      const next = current === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      localStorage.setItem('od-theme', next);
    });
  });
}

function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  document.querySelectorAll('.theme-toggle').forEach(btn => {
    btn.textContent = theme === 'dark' ? '☀️' : '🌙';
    btn.title = theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode';
  });
}

// ── Navbar ───────────────────────────────────────────────────────
function initNavbar() {
  const navbar = document.querySelector('.navbar');
  const hamburger = document.querySelector('.hamburger');
  const navLinks = document.querySelector('.nav-links');

  // Scroll effect
  window.addEventListener('scroll', () => {
    navbar?.classList.toggle('scrolled', window.scrollY > 40);
  });

  // Mobile menu
  hamburger?.addEventListener('click', () => {
    navLinks?.classList.toggle('open');
    const spans = hamburger.querySelectorAll('span');
    const isOpen = navLinks?.classList.contains('open');
    if (spans.length >= 3) {
      spans[0].style.transform = isOpen ? 'rotate(45deg) translate(5px, 5px)' : '';
      spans[1].style.opacity = isOpen ? '0' : '1';
      spans[2].style.transform = isOpen ? 'rotate(-45deg) translate(5px, -5px)' : '';
    }
  });

  // Close on outside click
  document.addEventListener('click', e => {
    if (!e.target.closest('.navbar') && navLinks?.classList.contains('open')) {
      navLinks.classList.remove('open');
    }
  });

  // Active link
  const current = window.location.pathname;
  document.querySelectorAll('.nav-link').forEach(link => {
    if (link.getAttribute('href') === current) link.classList.add('active');
  });
}

// ── Scroll Animations ─────────────────────────────────────────────
function initAnimations() {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => entry.target.classList.add('visible'), i * 80);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1, rootMargin: '0px 0px -40px 0px' });

  document.querySelectorAll('.fade-up').forEach(el => observer.observe(el));

  // Counter animation
  document.querySelectorAll('.stat-number[data-target]').forEach(el => {
    const observer2 = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting) {
        animateCounter(el);
        observer2.unobserve(el);
      }
    });
    observer2.observe(el);
  });
}

function animateCounter(el) {
  const target = parseInt(el.dataset.target);
  const suffix = el.dataset.suffix || '';
  const duration = 1800;
  const start = performance.now();
  const requestFrame = (fn) => (window.requestAnimationFrame || setTimeout)(fn);

  const step = (now) => {
    const progress = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.floor(eased * target) + suffix;
    if (progress < 1) requestFrame(ts => step(ts));
  };
  requestFrame(step);
}

// ── Cart System ───────────────────────────────────────────────────
function initCart() {
  updateCartBadge();

  // Add to cart buttons
  document.querySelectorAll('.add-to-cart').forEach(btn => {
    btn.addEventListener('click', async () => {
      const id = parseInt(btn.dataset.id);
      const qty = parseInt(document.getElementById('qty-input')?.value || 1);
      await addToCart(id, qty, btn);
    });
  });
}

async function addToCart(id, qty = 1, btn = null) {
  try {
    if (btn) {
      btn.textContent = '✓ Adding...';
      btn.disabled = true;
    }

    const res = await fetch('/cart/add', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCSRFToken(),
      },
      body: JSON.stringify({ id, qty })
    });

    const data = await res.json();
    if (data.ok) {
      updateCartBadge(data.count);
      showToast(`Added to cart! 🛒`, 'success');

      if (btn) {
        btn.textContent = '✓ Added!';
        btn.style.background = '#2ECC71';
        setTimeout(() => {
          btn.textContent = '🛒 Add to Cart';
          btn.style.background = '';
          btn.disabled = false;
        }, 1800);
      }
    }
  } catch (e) {
    showToast('Something went wrong.', 'danger');
    if (btn) { btn.textContent = '🛒 Add to Cart'; btn.disabled = false; }
  }
}

async function removeFromCart(id) {
  const res = await fetch('/cart/remove', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCSRFToken() },
    body: JSON.stringify({ id })
  });
  const data = await res.json();
  if (data.ok) {
    updateCartBadge(data.count);
    const row = document.querySelector(`[data-cart-id="${id}"]`);
    if (row) {
      row.style.animation = 'slideOut 0.3s ease forwards';
      setTimeout(() => { row.remove(); recalcTotal(); }, 300);
    }
  }
}

async function updateCartBadge(count = null) {
  if (count === null) {
    const res = await fetch('/cart/count');
    const data = await res.json();
    count = data.count;
  }
  document.querySelectorAll('.cart-badge').forEach(el => {
    el.textContent = count;
    el.style.display = count > 0 ? 'flex' : 'none';
  });
}

function recalcTotal() {
  let total = 0;
  document.querySelectorAll('[data-cart-id]').forEach(row => {
    const price = parseFloat(row.dataset.price || 0);
    const qty = parseInt(row.querySelector('.item-qty')?.textContent || 1);
    total += price * qty;
    row.querySelector('.item-subtotal')?.textContent && (
      row.querySelector('.item-subtotal').textContent = `$${(price * qty).toFixed(2)}`
    );
  });
  document.getElementById('cart-total')?.textContent && (
    document.getElementById('cart-total').textContent = `$${total.toFixed(2)}`
  );
}

// ── Category Filter ───────────────────────────────────────────────
function filterCategory(catId) {
  const url = new URL(window.location);
  if (catId) url.searchParams.set('category', catId);
  else url.searchParams.delete('category');
  window.location = url.toString();
}

// ── Toast Notifications ───────────────────────────────────────────
function showToast(msg, type = 'info') {
  const container = document.getElementById('toast-container') || createToastContainer();
  const toast = document.createElement('div');
  toast.className = `flash-msg flash-${type}`;
  toast.innerHTML = `<span>${msg}</span>`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideOut 0.3s ease forwards';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

function createToastContainer() {
  const div = document.createElement('div');
  div.id = 'toast-container';
  div.className = 'flash-messages';
  document.body.appendChild(div);
  return div;
}

// ── Flash Auto-dismiss ────────────────────────────────────────────
function initFlash() {
  document.querySelectorAll('.flash-msg').forEach((msg, i) => {
    setTimeout(() => {
      msg.style.animation = 'slideOut 0.3s ease forwards';
      setTimeout(() => msg.remove(), 300);
    }, 4000 + i * 500);
  });
}

// ── CSRF ──────────────────────────────────────────────────────────
function getCSRFToken() {
  return document.querySelector('meta[name="csrf-token"]')?.getAttribute('content') || '';
}

// ── Quantity Input ────────────────────────────────────────────────
function changeQty(delta) {
  const input = document.getElementById('qty-input');
  if (!input) return;
  const val = Math.max(1, Math.min(10, parseInt(input.value) + delta));
  input.value = val;
}

// ── Admin Status Update ───────────────────────────────────────────
async function updateStatus(endpoint, id, status) {
  const res = await fetch(`/admin/${endpoint}/${id}/status`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'X-CSRFToken': getCSRFToken() },
    body: `status=${status}`
  });
  if (res.ok) {
    const badge = document.querySelector(`[data-id="${id}"] .badge`);
    if (badge) {
      badge.className = `badge badge-${status}`;
      badge.textContent = status.charAt(0).toUpperCase() + status.slice(1);
    }
    showToast(`Status updated to ${status}`, 'success');
  }
}

// ── Lazy Load Images ──────────────────────────────────────────────
function initLazyImages() {
  const imgs = document.querySelectorAll('img[data-src]');
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.src = e.target.dataset.src;
        e.target.removeAttribute('data-src');
        io.unobserve(e.target);
      }
    });
  });
  imgs.forEach(img => io.observe(img));
}

// ── Parallax Hero ─────────────────────────────────────────────────
const heroBg = document.querySelector('.hero-bg');
if (heroBg) {
  window.addEventListener('scroll', () => {
    const y = window.scrollY;
    heroBg.style.transform = `translateY(${y * 0.4}px)`;
  }, { passive: true });
}

// slideOut animation
const style = document.createElement('style');
style.textContent = '@keyframes slideOut { to { opacity: 0; transform: translateX(20px); } }';
document.head.appendChild(style);

// Expose globals
window.addToCart = addToCart;
window.removeFromCart = removeFromCart;
window.filterCategory = filterCategory;
window.changeQty = changeQty;
window.updateStatus = updateStatus;
window.showToast = showToast;
