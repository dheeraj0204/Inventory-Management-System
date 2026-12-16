/* ==========================================================================
   Clean SaaS Auth, 10-Role Switcher, and User/Vendor Portal Routing
   ========================================================================== */

window.IMSState = {
  currentUser: null,
  demoRoles: [],
  roleFilter: 'all',
  products: [],
  selectedProduct: null,
};

function showScreen(screenId) {
  ['screen-intro', 'screen-auth', 'screen-user-portal', 'screen-vendor-portal'].forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    if (id === screenId) el.classList.remove('hidden');
    else el.classList.add('hidden');
  });
}

function proceedFromIntro() {
  if (window.IMSState.currentUser) {
    routeToRolePortal(window.IMSState.currentUser);
  } else {
    openAuthScreen();
  }
}

function replayIntroScreen() {
  showScreen('screen-intro');
}

async function openAuthScreen() {
  showScreen('screen-auth');
  await fetchDemoRoles();
}

function switchAuthMode(mode) {
  const fIn = document.getElementById('auth-form-signin');
  const fUp = document.getElementById('auth-form-signup');
  const bIn = document.getElementById('auth-tab-signin');
  const bUp = document.getElementById('auth-tab-signup');
  if (mode === 'signup') {
    fIn?.classList.add('hidden');
    fUp?.classList.remove('hidden');
    bUp.className = 'flex-1 py-2 rounded-md text-xs font-semibold btn-primary';
    bIn.className = 'flex-1 py-2 rounded-md text-xs font-semibold saas-muted hover:text-violet-600';
  } else {
    fUp?.classList.add('hidden');
    fIn?.classList.remove('hidden');
    bIn.className = 'flex-1 py-2 rounded-md text-xs font-semibold btn-primary';
    bUp.className = 'flex-1 py-2 rounded-md text-xs font-semibold saas-muted hover:text-violet-600';
  }
}

async function fetchDemoRoles() {
  try {
    const res = await fetch('/api/auth/demo-users', { credentials: 'same-origin' });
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
        ? 'px-3 py-1.5 rounded-lg text-xs font-semibold btn-vendor whitespace-nowrap'
        : 'px-3 py-1.5 rounded-lg text-xs font-semibold btn-primary whitespace-nowrap';
    } else {
      btn.className = 'px-3 py-1.5 rounded-lg text-xs font-semibold btn-secondary whitespace-nowrap';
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
    const portalTag = isVendor
      ? '<span class="status-pill pill-teal shrink-0">Vendor Portal</span>'
      : '<span class="status-pill pill-violet shrink-0">User Portal</span>';

    return `
      <div class="p-3.5 rounded-lg saas-card-interactive flex flex-col justify-between gap-2.5">
        <div>
          <div class="flex items-start justify-between gap-2">
            <span class="text-xs font-bold saas-text">${escapeHtml(u.display_role)}</span>
            ${portalTag}
          </div>
          <p class="text-[11px] saas-muted mt-1 leading-snug">${escapeHtml(u.desc)}</p>
          <div class="mt-2 flex items-center gap-2 text-[11px] font-mono saas-body">
            <span class="px-2 py-0.5 rounded saas-subcard">user: <strong>${escapeHtml(u.username)}</strong></span>
            <span class="px-2 py-0.5 rounded saas-subcard">pass: <strong>${escapeHtml(u.password)}</strong></span>
          </div>
        </div>
        <div class="flex items-center gap-2 pt-1">
          <button type="button" onclick="autofillRoleCredentials('${u.username}', '${u.password}')" class="flex-1 py-1.5 px-2.5 text-[11px] btn-secondary">
            Use Credentials
          </button>
          <button type="button" onclick="instantDemoLogin('${u.username}', '${u.password}')" class="flex-1 py-1.5 px-2.5 text-[11px] ${isVendor ? 'btn-vendor' : 'btn-primary'}">
            Sign In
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
    uEl.focus();
  }
  notifyToast(`Filled credentials for '${username}'`);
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

async function postJSON(url, payload) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const raw = await res.text();
  try {
    return JSON.parse(raw);
  } catch (e) {
    return { success: false, message: `Server error (HTTP ${res.status}). Please retry in a moment.` };
  }
}

async function performLogin(username, password) {
  const errBox = document.getElementById('signin-error');
  errBox?.classList.add('hidden');
  if (!username || !password) {
    if (errBox) {
      errBox.textContent = 'Username and password are required.';
      errBox.classList.remove('hidden');
    }
    return;
  }
  try {
    const data = await postJSON('/api/auth/login', { username, password });
    if (!data.success) {
      if (errBox) {
        errBox.textContent = data.message || 'Authentication failed.';
        errBox.classList.remove('hidden');
      }
      return;
    }
    window.IMSState.currentUser = data.user;
    notifyToast(`Signed in as ${data.user.full_name} (${data.user.display_role})`);
    routeToRolePortal(data.user);
  } catch (err) {
    if (errBox) {
      errBox.textContent = 'Cannot reach the server. Check that the app is running, then retry.';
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
    const data = await postJSON('/api/auth/register', payload);
    if (!data.success) {
      if (errBox) {
        errBox.textContent = data.message || 'Registration failed.';
        errBox.classList.remove('hidden');
      }
      return;
    }
    window.IMSState.currentUser = data.user;
    notifyToast(`Account created for ${data.user.full_name}`);
    routeToRolePortal(data.user);
  } catch (err) {
    if (errBox) {
      errBox.textContent = 'Cannot reach the server. Check that the app is running, then retry.';
      errBox.classList.remove('hidden');
    }
  }
}

async function signOutSession() {
  try {
    await fetch('/api/auth/logout', { method: 'POST', credentials: 'same-origin' });
  } catch (e) {}
  window.IMSState.currentUser = null;
  const uEl = document.getElementById('signin-username');
  const pEl = document.getElementById('signin-password');
  if (uEl) uEl.value = '';
  if (pEl) pEl.value = '';
  filterDemoRoles('all');
  notifyToast('Signed out');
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
  try {
    const res = await fetch('/api/auth/me', { credentials: 'same-origin' });
    const data = await res.json();
    if (data.success && data.authenticated && data.user) {
      window.IMSState.currentUser = data.user;
      routeToRolePortal(data.user);
      return;
    }
  } catch (e) {}

  // Open clean SaaS Sign In & 10-Role Launcher directly (no AI neon splash delay)
  openAuthScreen();
});
