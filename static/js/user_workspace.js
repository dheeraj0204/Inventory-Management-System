/* ==========================================================================
   User Operations Workspace — 9 Structured ERP & TQM Modules (Zero Clutter)
   ========================================================================== */

const USER_SECTIONS = [
  'cockpit', 'catalog', 'procurement', 'grn',
  'warehouse', 'dispatch', 'reconciliation', 'tqm', 'audit',
];

let catalogTimer = null;
let auditTimer = null;

window.initUserWorkspace = async function (initialSection = 'cockpit') {
  renderRolePermissionBanner();
  await refreshMasterProductsCache();
  switchUserSection(USER_SECTIONS.includes(initialSection) ? initialSection : 'cockpit');
  checkDeepLinkHash();
};

function renderRolePermissionBanner() {
  const u = window.IMSState.currentUser;
  const bar = document.getElementById('ops-role-capabilities');
  if (!u || !bar) return;
  const perms = u.permissions || [];
  bar.innerHTML = perms.slice(0, 8).map((p) =>
    `<span class="px-2 py-0.5 rounded-md text-[10px] font-mono font-semibold bg-indigo-500/15 text-cyan-300 border border-indigo-500/30">${escapeHtml(p)}</span>`
  ).join('') + (perms.length > 8 ? `<span class="text-[10px] text-slate-400">+${perms.length - 8} more</span>` : '');
}

window.switchUserSection = function (sec) {
  USER_SECTIONS.forEach((s) => {
    const view = document.getElementById(`ops-sec-${s}`);
    const btn = document.getElementById(`ops-nav-${s}`);
    if (s === sec) {
      view?.classList.remove('hidden');
      btn?.classList.add('active');
    } else {
      view?.classList.add('hidden');
      btn?.classList.remove('active');
    }
  });

  if (sec === 'cockpit') loadCockpitOverview();
  else if (sec === 'catalog') loadCatalogTable();
  else if (sec === 'procurement') loadProcurementSection();
  else if (sec === 'grn') loadGRNSection();
  else if (sec === 'warehouse') loadWarehouseSection();
  else if (sec === 'dispatch') loadDispatchSection();
  else if (sec === 'reconciliation') loadReconciliationSection();
  else if (sec === 'tqm' && typeof window.loadTQMAndQFDHub === 'function') window.loadTQMAndQFDHub();
  else if (sec === 'audit') loadAuditLedger();
};

async function refreshMasterProductsCache() {
  try {
    const res = await fetch('/api/products');
    const data = await res.json();
    if (data.success) {
      window.IMSState.products = data.products;
      populateProductDropdowns(data.products);
    }
  } catch (e) {
    console.error('Failed refreshing products cache:', e);
  }
}

function populateProductDropdowns(products) {
  const ids = [
    'po-product-select', 'grn-product-select', 'wh-product-select',
    'dsp-product-select', 'stk-product-select', 'qrn-product-select',
  ];
  const html = products.map((p) =>
    `<option value="${p.product_id}">${escapeHtml(p.product_id)} — ${escapeHtml(p.name)} (Qty: ${p.quantity} | ${escapeHtml(p.sku)})</option>`
  ).join('');
  ids.forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = html;
  });
}

// ============================================================================
// 1. EXECUTIVE COCKPIT
// ============================================================================
async function loadCockpitOverview() {
  try {
    const [sumRes, tqmRes] = await Promise.all([
      fetch('/api/inventory/summary'),
      fetch('/api/tqm/summary'),
    ]);
    const sum = await sumRes.json();
    const tqm = await tqmRes.json();

    if (sum.success) {
      IMS3D.rollNumber('kpi-valuation', sum.total_valuation, { currency: true });
      IMS3D.rollNumber('kpi-units', sum.total_units);
      IMS3D.rollNumber('kpi-skus', sum.total_items);
      IMS3D.rollNumber('kpi-lowstock', sum.low_stock_count);
      IMS3D.rollNumber('kpi-active-pos', sum.active_po_count);

      renderCategoryValuationBars(sum.category_breakdown || [], sum.total_valuation || 1);
      renderLowStockActionList(sum.low_stock_items || []);
      renderRecentActivityFeed(sum.recent_activities || []);
    }
    if (tqm.success && tqm.ctq_metrics) {
      IMS3D.rollNumber('kpi-ctq-score', tqm.ctq_metrics.overall_compliance_score || 100, { decimals: 1 });
    }
    IMS3D.attach3DTilt();
  } catch (e) {
    console.error('Error loading cockpit:', e);
  }
}

function renderCategoryValuationBars(cats, grandTotal) {
  const box = document.getElementById('cockpit-category-bars');
  if (!box) return;
  if (!cats.length) {
    box.innerHTML = '<div class="text-xs text-slate-500">No category data available.</div>';
    return;
  }
  box.innerHTML = cats.map((c) => {
    const pct = Math.max(4, Math.min(100, Math.round((c.valuation / Math.max(grandTotal, 1)) * 100)));
    return `
      <div class="space-y-1">
        <div class="flex items-center justify-between text-xs">
          <span class="font-semibold text-slate-200">${escapeHtml(c.category)} <span class="text-slate-500">(${c.product_count} SKUs • ${c.units} units)</span></span>
          <span class="font-mono font-bold text-emerald-400">₹${Math.round(c.valuation).toLocaleString('en-IN')} (${pct}%)</span>
        </div>
        <div class="w-full h-2 rounded-full bg-slate-900 overflow-hidden border border-slate-800">
          <div class="h-full rounded-full bg-gradient-to-r from-indigo-500 via-purple-500 to-cyan-400" style="width:${pct}%"></div>
        </div>
      </div>
    `;
  }).join('');
}

function renderLowStockActionList(items) {
  const box = document.getElementById('cockpit-lowstock-list');
  if (!box) return;
  if (!items.length) {
    box.innerHTML = '<div class="p-4 rounded-xl bg-emerald-950/30 border border-emerald-500/30 text-xs text-emerald-300 font-semibold">✔ All SKUs are currently above safety reorder thresholds.</div>';
    return;
  }
  box.innerHTML = items.map((p) => `
    <div class="p-3 rounded-xl bg-slate-900/80 border border-amber-500/30 flex items-center justify-between gap-2">
      <div>
        <div class="flex items-center gap-2">
          <span class="font-mono text-xs font-bold text-amber-300">${escapeHtml(p.product_id)}</span>
          <span class="text-xs font-bold text-white">${escapeHtml(p.name)}</span>
        </div>
        <div class="text-[11px] text-slate-400 mt-0.5">
          Stock: <strong class="text-rose-400">${p.quantity}</strong> / Reorder: <strong>${p.reorder_level}</strong> • Supplier: ${escapeHtml(p.supplier_name)}
        </div>
      </div>
      <button onclick="quickRaisePOForProduct('${p.product_id}')" class="px-3 py-1.5 rounded-lg text-[11px] font-bold btn-rgb whitespace-nowrap">
        🛒 Raise PO
      </button>
    </div>
  `).join('');
}

function renderRecentActivityFeed(list) {
  const box = document.getElementById('cockpit-recent-feed');
  if (!box) return;
  box.innerHTML = list.map((a) => `
    <div class="p-2.5 rounded-xl bg-slate-900/70 border border-slate-800/90 flex items-center justify-between gap-2 text-xs">
      <div class="truncate">
        <span class="px-1.5 py-0.5 rounded text-[10px] font-bold bg-indigo-500/20 text-cyan-300 mr-1.5">${escapeHtml(a.action)}</span>
        <span class="font-mono text-cyan-300 font-semibold">${escapeHtml(a.entity_id)}</span>
        <span class="text-slate-300 ml-1">${escapeHtml(a.reason || '')}</span>
      </div>
      <span class="text-[10px] font-mono text-slate-500 whitespace-nowrap">${escapeHtml((a.timestamp || '').slice(0, 16))}</span>
    </div>
  `).join('');
}

// ============================================================================
// 2. ITEM MASTER & CATALOG + DEEP-LINK & CRUD MODALS
// ============================================================================
window.debouncedCatalogLoad = function () {
  clearTimeout(catalogTimer);
  catalogTimer = setTimeout(loadCatalogTable, 260);
};

async function loadCatalogTable() {
  const search = document.getElementById('cat-search')?.value || '';
  const category = document.getElementById('cat-category')?.value || '';
  const bin = document.getElementById('cat-bin')?.value || '';
  const low = document.getElementById('cat-low-only')?.checked || false;

  const q = new URLSearchParams();
  if (search) q.set('search', search);
  if (category) q.set('category', category);
  if (bin) q.set('storage_bin', bin);
  if (low) q.set('low_stock', '1');

  try {
    const res = await fetch(`/api/products?${q.toString()}`);
    const data = await res.json();
    if (data.success) {
      window.IMSState.products = data.products;
      populateProductDropdowns(data.products);
      renderCatalogRows(data.products);
    }
  } catch (e) {
    console.error('Error loading catalog:', e);
  }
}

function renderCatalogRows(items) {
  const tbody = document.getElementById('catalog-tbody');
  if (!tbody) return;
  if (!items.length) {
    tbody.innerHTML = '<tr><td colspan="10" class="text-center py-10 text-slate-400">No inventory items match the current filter.</td></tr>';
    return;
  }
  tbody.innerHTML = items.map((p) => {
    const statusHtml = p.quantity === 0
      ? '<span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-rose-500/20 text-rose-300 border border-rose-500/40">OUT OF STOCK</span>'
      : p.is_low_stock
      ? `<span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-amber-500/20 text-amber-300 border border-amber-500/40">LOW (≤${p.reorder_level})</span>`
      : '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/35">OPTIMAL</span>';

    return `
      <tr onclick="openProductDetailModal('${p.product_id}')" class="cursor-pointer">
        <td class="font-mono text-xs font-bold text-cyan-300">${escapeHtml(p.product_id)}</td>
        <td class="font-semibold text-white">${escapeHtml(p.name)}</td>
        <td><span class="px-2 py-0.5 rounded text-[11px] bg-slate-800 text-slate-200 border border-slate-700">${escapeHtml(p.category)}</span></td>
        <td class="font-mono text-xs text-slate-300">${escapeHtml(p.sku)}</td>
        <td class="text-xs text-indigo-200">${escapeHtml(p.storage_bin || 'WH-A-01')}</td>
        <td class="text-right font-extrabold ${p.is_low_stock ? 'text-amber-300' : 'text-white'}">${p.quantity.toLocaleString('en-IN')}</td>
        <td class="text-right font-mono text-emerald-300">₹${p.unit_price.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
        <td class="text-right font-mono font-bold text-emerald-400">₹${p.total_valuation.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
        <td>${statusHtml}</td>
        <td class="text-center" onclick="event.stopPropagation()">
          <div class="flex items-center justify-center gap-1.5">
            <button onclick="openProductDetailModal('${p.product_id}')" class="px-2 py-1 rounded-lg btn-glass text-xs" title="Inspect Deep-Link">👁️</button>
            <button onclick="openStockAdjustModal('${p.product_id}', ${p.quantity})" class="px-2 py-1 rounded-lg btn-glass text-cyan-300 text-xs" title="Adjust Stock">⚡</button>
            <button onclick="openEditProductModal('${p.product_id}')" class="px-2 py-1 rounded-lg btn-glass text-indigo-300 text-xs" title="Edit Item">✏️</button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}

window.openModalById = function (id) {
  document.getElementById(id)?.classList.remove('hidden');
};
window.closeModalById = function (id) {
  document.getElementById(id)?.classList.add('hidden');
  if (id === 'modal-detail' && window.location.hash.startsWith('#product/')) {
    history.replaceState(null, '', window.location.pathname);
  }
};

window.openProductDetailModal = async function (productId) {
  try {
    const res = await fetch(`/api/products/${productId}`);
    const data = await res.json();
    if (!data.success) {
      notifyToast(data.message || 'Product not found', 'error');
      return;
    }
    const p = data.product;
    window.IMSState.selectedProduct = p;
    window.location.hash = `product/${p.product_id}`;

    document.getElementById('dtl-id').textContent = p.product_id;
    document.getElementById('dtl-name').textContent = p.name;
    document.getElementById('dtl-sku').textContent = p.sku;
    document.getElementById('dtl-cat').textContent = p.category;
    document.getElementById('dtl-bin').textContent = p.storage_bin || 'WH-A-01';
    document.getElementById('dtl-price').textContent = `₹${p.unit_price.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`;
    document.getElementById('dtl-val').textContent = `₹${p.total_valuation.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`;
    document.getElementById('dtl-qty').textContent = p.quantity.toLocaleString('en-IN');
    document.getElementById('dtl-reorder').textContent = `${p.reorder_level} units`;
    document.getElementById('dtl-supplier').textContent = p.supplier_name;

    const mvBox = document.getElementById('dtl-movements');
    const mvs = data.movements || [];
    mvBox.innerHTML = mvs.length
      ? mvs.map((m) => `
          <div class="p-2 rounded-lg bg-slate-900/85 border border-slate-800 flex items-center justify-between text-xs">
            <div>
              <span class="font-bold ${m.quantity_change >= 0 ? 'text-emerald-400' : 'text-rose-400'}">${m.quantity_change >= 0 ? '+' : ''}${m.quantity_change}</span>
              <span class="text-slate-300 ml-2">${escapeHtml(m.reason)}</span>
            </div>
            <span class="font-mono text-[10px] text-slate-500">${escapeHtml((m.timestamp || '').slice(0, 16))}</span>
          </div>
        `).join('')
      : '<div class="text-xs text-slate-500">No movements logged yet.</div>';

    openModalById('modal-detail');
  } catch (e) {
    notifyToast('Error loading product details', 'error');
  }
};

window.openAddProductModal = async function () {
  document.getElementById('form-add-prod')?.reset();
  try {
    const r = await fetch('/api/products/next-id');
    const d = await r.json();
    if (d.success) document.getElementById('add-prod-nextid').textContent = d.next_id;
  } catch (e) {}
  generateAutoSKU();
  openModalById('modal-add-prod');
};

window.generateAutoSKU = function () {
  const cat = document.getElementById('add-prod-cat')?.value || 'ELE';
  const prefix = cat.slice(0, 4).toUpperCase().replace(/[^A-Z]/g, 'X');
  const num = Math.floor(100 + Math.random() * 899);
  const skuInput = document.getElementById('add-prod-sku');
  if (skuInput) skuInput.value = `${prefix}-ITM-${num}`;
};

window.submitAddProduct = async function (e) {
  e.preventDefault();
  const payload = {
    name: document.getElementById('add-prod-name').value.trim(),
    category: document.getElementById('add-prod-cat').value,
    sku: document.getElementById('add-prod-sku').value.trim().toUpperCase(),
    quantity: parseInt(document.getElementById('add-prod-qty').value, 10),
    unit_price: parseFloat(document.getElementById('add-prod-price').value),
    reorder_level: parseInt(document.getElementById('add-prod-reorder').value, 10),
    supplier_name: document.getElementById('add-prod-supplier').value.trim(),
    storage_bin: document.getElementById('add-prod-bin').value,
  };
  const res = await fetch('/api/products', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Validation failed', 'error');
    return;
  }
  notifyToast(data.message);
  closeModalById('modal-add-prod');
  await loadCatalogTable();
  loadCockpitOverview();
};

window.openEditProductModal = async function (productId) {
  closeModalById('modal-detail');
  const res = await fetch(`/api/products/${productId}`);
  const data = await res.json();
  if (!data.success) return;
  const p = data.product;
  document.getElementById('edit-prod-id').value = p.product_id;
  document.getElementById('edit-prod-badge').textContent = p.product_id;
  document.getElementById('edit-prod-name').value = p.name;
  document.getElementById('edit-prod-cat').value = p.category;
  document.getElementById('edit-prod-sku').value = p.sku;
  document.getElementById('edit-prod-price').value = p.unit_price;
  document.getElementById('edit-prod-reorder').value = p.reorder_level;
  document.getElementById('edit-prod-supplier').value = p.supplier_name;
  document.getElementById('edit-prod-bin').value = p.storage_bin || 'WH-A-01 (Main Electronics Bay)';
  openModalById('modal-edit-prod');
};

window.submitEditProduct = async function (e) {
  e.preventDefault();
  const pid = document.getElementById('edit-prod-id').value;
  const payload = {
    name: document.getElementById('edit-prod-name').value.trim(),
    category: document.getElementById('edit-prod-cat').value,
    sku: document.getElementById('edit-prod-sku').value.trim().toUpperCase(),
    unit_price: parseFloat(document.getElementById('edit-prod-price').value),
    reorder_level: parseInt(document.getElementById('edit-prod-reorder').value, 10),
    supplier_name: document.getElementById('edit-prod-supplier').value.trim(),
    storage_bin: document.getElementById('edit-prod-bin').value,
    change_reason: document.getElementById('edit-prod-reason').value.trim() || 'Master record update',
  };
  const res = await fetch(`/api/products/${pid}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Update failed', 'error');
    return;
  }
  notifyToast(data.message);
  closeModalById('modal-edit-prod');
  await loadCatalogTable();
  loadCockpitOverview();
};

window.deleteCurrentDetailProduct = async function () {
  const p = window.IMSState.selectedProduct;
  if (!p) return;
  if (!confirm(`Delete ${p.product_id} (${p.name}) permanently? An immutable audit log will be recorded.`)) return;
  const res = await fetch(`/api/products/${p.product_id}`, {
    method: 'DELETE',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ reason: 'Decommissioned via Operations Workspace' }),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Delete failed', 'error');
    return;
  }
  notifyToast(data.message);
  closeModalById('modal-detail');
  await loadCatalogTable();
  loadCockpitOverview();
};

window.openStockAdjustModal = function (productId, currentQty) {
  closeModalById('modal-detail');
  document.getElementById('adj-prod-id').value = productId;
  document.getElementById('adj-prod-badge').textContent = productId;
  document.getElementById('adj-cur-qty').textContent = currentQty;
  document.getElementById('adj-new-qty').value = currentQty;
  openModalById('modal-adjust-stock');
};

window.stepAdjustQty = function (delta) {
  const inp = document.getElementById('adj-new-qty');
  inp.value = Math.max(0, (parseInt(inp.value, 10) || 0) + delta);
};

window.submitStockAdjust = async function (e) {
  e.preventDefault();
  const payload = {
    product_id: document.getElementById('adj-prod-id').value,
    new_quantity: parseInt(document.getElementById('adj-new-qty').value, 10),
    reason: document.getElementById('adj-reason').value,
  };
  const res = await fetch('/api/inventory/adjust', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Stock adjustment failed', 'error');
    return;
  }
  notifyToast(data.message);
  closeModalById('modal-adjust-stock');
  await loadCatalogTable();
  loadCockpitOverview();
};
