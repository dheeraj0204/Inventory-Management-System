/* ==========================================================================
   Stage 1 (RGB Glassy Intro) -> Stage 2 (10-Role Auth) -> Stage 3 (Dual Portals)
   ========================================================================== */

window.IMSState = {
  currentUser: null,
  demoRoles: [],
  roleFilter: 'all', // 'all', 'user', 'vendor'
  products: [],
  selectedProduct: null,
};

function showScreen(screenId) {
  ['screen-intro', 'screen-auth', 'screen-user-portal', 'screen-vendor-portal'].forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    if (id === screenId) {
      el.classList.remove('hidden');
    } else {
      el.classList.add('hidden');
    }
  });

  if (screenId === 'screen-intro') window.IMS3D.setSceneMode('intro');
  else if (screenId === 'screen-auth') window.IMS3D.setSceneMode('auth');
  else window.IMS3D.setSceneMode('portal');
}

function runIntroAnimation(autoOpenAuth = true) {
  showScreen('screen-intro');
  const bar = document.getElementById('intro-progress-bar');
  const pct = document.getElementById('intro-progress-pct');
  const stepTxt = document.getElementById('intro-status-text');
  const steps = [
    'Bootstrapping ACID SQLite & 10-Role RBAC Security...',
    'Linking Real-Time User ↔ Vendor Inventory Sync Pipeline...',
    'Calibrating TQM Poka-Yoke Gates & QFD House of Quality...',
    'RGB Glassy Cockpit Ready — Opening Authentication Portal...',
  ];

  let progress = 0;
  clearInterval(window.__introTimer);
  window.__introTimer = setInterval(() => {
    progress = Math.min(100, progress + 4);
    if (bar) bar.style.width = `${progress}%`;
    if (pct) pct.textContent = `${progress}%`;
    if (stepTxt) {
      const idx = Math.min(steps.length - 1, Math.floor((progress / 100) * steps.length));
      stepTxt.textContent = steps[idx];
    }
    if (progress >= 100) {
      clearInterval(window.__introTimer);
      if (autoOpenAuth) {
        setTimeout(() => {
          if (!document.getElementById('screen-intro').classList.contains('hidden')) {
            proceedFromIntro();
          }
        }, 650);
      }
    }
  }, 95);
}

function proceedFromIntro() {
  clearInterval(window.__introTimer);
  if (window.IMSState.currentUser) {
    routeToRolePortal(window.IMSState.currentUser);
  } else {
    openAuthScreen();
  }
}

function replayIntroScreen() {
  runIntroAnimation(false);
}

async function openAuthScreen() {
  showScreen('screen-auth');
  await fetchDemoRoles();
  window.IMS3D.attach3DTilt();
}

function switchAuthMode(mode) {
  const fIn = document.getElementById('auth-form-signin');
  const fUp = document.getElementById('auth-form-signup');
  const bIn = document.getElementById('auth-tab-signin');
  const bUp = document.getElementById('auth-tab-signup');
  if (mode === 'signup') {
    fIn?.classList.add('hidden');
    fUp?.classList.remove('hidden');
    bUp.className = 'flex-1 py-2.5 rounded-xl text-xs font-bold btn-rgb text-white';
    bIn.className = 'flex-1 py-2.5 rounded-xl text-xs font-bold text-slate-400 hover:text-white';
  } else {
    fUp?.classList.add('hidden');
    fIn?.classList.remove('hidden');
    bIn.className = 'flex-1 py-2.5 rounded-xl text-xs font-bold btn-rgb text-white';
    bUp.className = 'flex-1 py-2.5 rounded-xl text-xs font-bold text-slate-400 hover:text-white';
  }
}

async function fetchDemoRoles() {
  try {
    const res = await fetch('/api/auth/demo-users');
    const data = await res.json();
    if (data.success) {
      window.IMSState.demoRoles = data.users;
      renderDemoRoleCards();
    }
  } catch (err) {
    console.error('Error loading demo roles:', err);
  }
}

function filterDemoRoles(filterType) {
  window.IMSState.roleFilter = filterType;
  ['all', 'user', 'vendor'].forEach((k) => {
    const btn = document.getElementById(`role-filter-${k}`);
    if (!btn) return;
    if (k === filterType) {
      btn.className = k === 'vendor'
        ? 'px-3 py-1.5 rounded-lg text-xs font-bold btn-vendor-rgb text-white'
        : 'px-3 py-1.5 rounded-lg text-xs font-bold btn-rgb text-white';
    } else {
      btn.className = 'px-3 py-1.5 rounded-lg text-xs font-semibold btn-glass';
    }
  });
  renderDemoRoleCards();
}

function renderDemoRoleCards() {
  const box = document.getElementById('demo-roles-grid');
  if (!box) return;
  const f = window.IMSState.roleFilter;
  const list = window.IMSState.demoRoles.filter((u) => f === 'all' || u.portal_type === f);

  box.innerHTML = list.map((u) => {
    const isVendor = u.portal_type === 'vendor';
    const borderCls = isVendor
      ? 'border-rose-500/45 bg-gradient-to-br from-rose-950/45 to-slate-900/85'
      : 'border-slate-700/70 bg-slate-900/75';
    const portalTag = isVendor
      ? '<span class="status-pill px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-rose-500/25 text-rose-300 border border-rose-500/40 shrink-0">VENDOR PORTAL</span>'
      : '<span class="status-pill px-2 py-0.5 rounded-full text-[10px] font-bold bg-indigo-500/20 text-cyan-300 border border-indigo-500/30 shrink-0">USER PORTAL</span>';

    return `
      <div class="p-3 rounded-xl border ${borderCls} hover:border-cyan-400/60 transition-all flex flex-col justify-between gap-2">
        <div>
          <div class="flex items-start justify-between gap-1.5">
            <span class="text-xs font-extrabold text-white">${escapeHtml(u.display_role)}</span>
            ${portalTag}
          </div>
          <div class="text-[11px] text-slate-400 mt-1">${escapeHtml(u.desc)}</div>
          <div class="mt-1.5 flex items-center gap-2 text-[10px] font-mono text-slate-300">
            <span class="px-1.5 py-0.5 rounded bg-slate-950 border border-slate-800">User: <strong class="text-cyan-300">${escapeHtml(u.username)}</strong></span>
            <span class="px-1.5 py-0.5 rounded bg-slate-950 border border-slate-800">Pass: <strong class="text-emerald-300">${escapeHtml(u.password)}</strong></span>
          </div>
        </div>
        <div class="flex items-center gap-1.5 pt-1">
          <button type="button" onclick="autofillRoleCredentials('${u.username}', '${u.password}')" class="flex-1 py-1.5 px-2 rounded-lg text-[11px] font-bold btn-glass text-cyan-300">
            ⚡ Use (Autofill)
          </button>
          <button type="button" onclick="instantDemoLogin('${u.username}', '${u.password}')" class="flex-1 py-1.5 px-2 rounded-lg text-[11px] font-bold ${isVendor ? 'btn-vendor-rgb' : 'btn-rgb'}">
            🚀 Instant Login
          </button>
        </div>
      </div>
    `;
  }).join('');
}

function autofillRoleCredentials(username, password) {
  switchAuthMode('signin');
  const uEl = document.getElementById('signin-username');
  const pEl = document.getElementById('signin-password');
  if (uEl && pEl) {
    uEl.value = username;
    pEl.value = password;
    [uEl, pEl].forEach((el) => {
      el.classList.add('ring-2', 'ring-cyan-400');
      setTimeout(() => el.classList.remove('ring-2', 'ring-cyan-400'), 750);
    });
  }
  notifyToast(`Autofilled credentials for '${username}' — click Sign In!`);
}

async function instantDemoLogin(username, password) {
  autofillRoleCredentials(username, password);
  await performLogin(username, password);
}

async function handleSignInSubmit(e) {
  e.preventDefault();
  const u = document.getElementById('signin-username').value.trim();
  const p = document.getElementById('signin-password').value;
  await performLogin(u, p);
}

async function performLogin(username, password) {
  const errBox = document.getElementById('signin-error');
  errBox?.classList.add('hidden');
  try {
    const res = await fetch('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    if (!data.success) {
      if (errBox) {
        errBox.textContent = data.message || 'Authentication failed.';
        errBox.classList.remove('hidden');
      }
      return;
    }
    window.IMSState.currentUser = data.user;
    notifyToast(`Signed in as ${data.user.full_name} [${data.user.display_role}]`);
    routeToRolePortal(data.user);
  } catch (err) {
    if (errBox) {
      errBox.textContent = 'Network error while signing in.';
      errBox.classList.remove('hidden');
    }
  }
}

async function handleSignUpSubmit(e) {
  e.preventDefault();
  const errBox = document.getElementById('signup-error');
  errBox?.classList.add('hidden');
  const payload = {
    full_name: document.getElementById('signup-fullname').value.trim(),
    username: document.getElementById('signup-username').value.trim(),
    role: document.getElementById('signup-role').value,
    email: document.getElementById('signup-email').value.trim(),
    password: document.getElementById('signup-password').value,
  };
  try {
    const res = await fetch('/api/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!data.success) {
      if (errBox) {
        errBox.textContent = data.message || 'Registration failed.';
        errBox.classList.remove('hidden');
      }
      return;
    }
    window.IMSState.currentUser = data.user;
    notifyToast(`Registered & signed in as ${data.user.full_name} (${data.user.display_role})!`);
    routeToRolePortal(data.user);
  } catch (err) {
    if (errBox) {
      errBox.textContent = 'Network error during registration.';
      errBox.classList.remove('hidden');
    }
  }
}

async function signOutSession() {
  try {
    await fetch('/api/auth/logout', { method: 'POST' });
  } catch (e) {}
  window.IMSState.currentUser = null;
  const uEl = document.getElementById('signin-username');
  const pEl = document.getElementById('signin-password');
  if (uEl) uEl.value = '';
  if (pEl) pEl.value = '';
  filterDemoRoles('all');
  notifyToast('Signed out cleanly.');
  openAuthScreen();
}

function routeToRolePortal(user, forcePortal = null) {
  const targetPortal = forcePortal || user.portal_type || 'user';
  if (targetPortal === 'vendor') {
    showScreen('screen-vendor-portal');
    document.getElementById('vendor-user-name').textContent = user.full_name || user.username;
    document.getElementById('vendor-user-role').textContent = user.display_role || user.role;
    const backBtn = document.getElementById('vendor-admin-back-btn');
    if (backBtn) {
      if (user.role === 'Admin') backBtn.classList.remove('hidden');
      else backBtn.classList.add('hidden');
    }
    if (typeof window.initVendorWorkspace === 'function') {
      window.initVendorWorkspace();
    }
  } else {
    showScreen('screen-user-portal');
    document.getElementById('ops-user-name').textContent = user.full_name || user.username;
    document.getElementById('ops-user-role').textContent = user.display_role || user.role;
    document.getElementById('ops-role-dept').textContent = user.department || 'Operations';
    const previewVendorBtn = document.getElementById('ops-admin-vendor-preview-btn');
    if (previewVendorBtn) {
      if (user.role === 'Admin') previewVendorBtn.classList.remove('hidden');
      else previewVendorBtn.classList.add('hidden');
    }
    if (typeof window.initUserWorkspace === 'function') {
      window.initUserWorkspace(user.default_section || 'cockpit');
    }
  }
}

document.addEventListener('DOMContentLoaded', async () => {
  window.IMS3D.initBackgroundCanvas();
  // Check existing session
  try {
    const res = await fetch('/api/auth/me');
    const data = await res.json();
    if (data.success && data.authenticated && data.user) {
      window.IMSState.currentUser = data.user;
    }
  } catch (e) {}

  // Always greet with the classy RGB Glassy Animated Starting Intro on initial page load!
  runIntroAnimation(true);
});
