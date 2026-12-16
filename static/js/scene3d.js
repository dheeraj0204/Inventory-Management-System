/* ==========================================================================
   InventoryPro Theme Engine (Light / Dark) & Rolling Counter Utilities
   ========================================================================== */

window.IMS3D = (function () {
  function initTheme() {
    const saved = localStorage.getItem('ims_theme') || 'light';
    applyTheme(saved);
  }

  function applyTheme(mode) {
    const root = document.documentElement;
    if (mode === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    localStorage.setItem('ims_theme', mode);
    document.querySelectorAll('.theme-toggle-icon').forEach((el) => {
      el.textContent = mode === 'dark' ? '☀️ Light' : '🌙 Dark';
    });
  }

  function toggleTheme() {
    const isDark = document.documentElement.classList.contains('dark');
    applyTheme(isDark ? 'light' : 'dark');
  }

  // Kept as no-ops for backwards API compatibility without AI-generated particle clutter
  function initBackgroundCanvas() {
    initTheme();
  }
  function setSceneMode() {}
  function attach3DTilt() {}

  function rollNumber(elementId, targetValue, opts = {}) {
    const el = document.getElementById(elementId);
    if (!el) return;
    const duration = opts.duration || 650;
    const decimals = opts.decimals || 0;
    const isINR = Boolean(opts.currency);
    const startVal = parseFloat(el.dataset.rawVal || '0') || 0;
    const endVal = Number(targetValue) || 0;
    el.dataset.rawVal = String(endVal);
    const t0 = performance.now();

    function frame(now) {
      const p = Math.min((now - t0) / duration, 1);
      const ease = 1 - Math.pow(1 - p, 3);
      const cur = startVal + (endVal - startVal) * ease;
      if (isINR) {
        el.textContent = Math.round(cur).toLocaleString('en-IN');
      } else if (decimals > 0) {
        el.textContent = cur.toFixed(decimals);
      } else {
        el.textContent = Math.round(cur).toLocaleString('en-IN');
      }
      if (p < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  return { initBackgroundCanvas, setSceneMode, attach3DTilt, rollNumber, toggleTheme, initTheme };
})();

window.toggleThemeMode = function () {
  window.IMS3D.toggleTheme();
};

window.escapeHtml = function (val) {
  if (val === null || val === undefined) return '';
  return String(val)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
};

window.notifyToast = function (message, kind = 'success') {
  const box = document.getElementById('ims-toast');
  const txt = document.getElementById('ims-toast-text');
  const dot = document.getElementById('ims-toast-dot');
  if (!box || !txt || !dot) return;
  txt.textContent = message;
  dot.className = kind === 'error'
    ? 'w-2 h-2 rounded-full bg-rose-600'
    : 'w-2 h-2 rounded-full bg-emerald-600';
  box.className = `fixed bottom-5 right-5 z-[90] px-4 py-2.5 rounded-lg saas-card border ${
    kind === 'error' ? 'border-rose-300 text-rose-700 dark:border-rose-700 dark:text-rose-300' : 'border-emerald-300 text-emerald-700 dark:border-emerald-700 dark:text-emerald-300'
  } flex items-center gap-2 text-xs font-semibold shadow-lg transition-all duration-200 translate-y-0 opacity-100`;
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => {
    box.classList.add('translate-y-16', 'opacity-0');
  }, 2400);
};
