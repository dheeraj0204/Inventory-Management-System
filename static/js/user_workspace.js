/* ==========================================================================
   InventoryPro Operations Workspace — 9 Clean ERP & TQM Modules
   ========================================================================== */

const USER_SECTIONS = [
  'cockpit', 'catalog', 'procurement', 'grn',
  'warehouse', 'dispatch', 'reconciliation', 'tqm', 'audit',
];

const SECTION_META = {
  cockpit: { title: 'Dashboard', subtitle: "Welcome back! Here's what's happening with your inventory today." },
  catalog: { title: 'Inventory Management', subtitle: 'Manage your Item Master catalog, SKU codes, pricing, and warehouse bins.' },
  procurement: { title: 'Purchase Orders & Suppliers', subtitle: 'Raise replenishment POs and track live Vendor Partner dispatches.' },
  grn: { title: 'Goods Receipt & Quality Gate (GRN)', subtitle: 'Inspect incoming deliveries before adding accepted units into usable stock.' },
  warehouse: { title: 'Storage Bins & Transfers', subtitle: 'Monitor warehouse bin utilization and execute zone-to-zone moves.' },
  dispatch: { title: 'Dispatch, Issues & Customer Returns', subtitle: 'Record outbound dispatches, departmental issues, and RMA returns.' },
  reconciliation: { title: 'Stocktaking & Quarantine', subtitle: 'Run cycle count variance reconciliations and damaged/expired write-offs.' },
  tqm: { title: 'TQM Quality, VoC & House of Quality', subtitle: 'CTQ scorecards, Pareto 80/20, FMEA RPN, 24 VoCs, and 6-platform benchmark.' },
  audit: { title: 'Immutable Audit Trail', subtitle: 'Inspect atomic before-and-after JSON diffs across every transaction.' },
};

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
  bar.innerHTML = perms.slice(0, 6).map((p) =>
    `<span class="status-pill pill-violet font-mono">${escapeHtml(p)}</span>`
  ).join('') + (perms.length > 6 ? `<span class="text-[11px] saas-muted font-medium">+${perms.length - 6} more</span>` : '');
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

  const meta = SECTION_META[sec] || SECTION_META.cockpit;
  const titleEl = document.getElementById('ops-page-title');
  const subEl = document.getElementById('ops-page-subtitle');
  if (titleEl) titleEl.textContent = meta.title;
  if (subEl) subEl.textContent = meta.subtitle;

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
    const res = await fetch('/api/products', { credentials: 'same-origin' });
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
// 1. EXECUTIVE DASHBOARD (InventoryPro Clean Cards + Activity + Low Stock)
// ============================================================================
async function loadCockpitOverview() {
  try {
    const [sumRes, tqmRes] = await Promise.all([
      fetch('/api/inventory/summary', { credentials: 'same-origin' }),
      fetch('/api/tqm/summary', { credentials: 'same-origin' }),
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
  } catch (e) {
    console.error('Error loading dashboard:', e);
  }
}

function renderCategoryValuationBars(cats, grandTotal) {
  const box = document.getElementById('cockpit-category-bars');
  if (!box) return;
  if (!cats.length) {
    box.innerHTML = '<div class="text-xs saas-muted">No category valuation records yet.</div>';
    return;
  }
  box.innerHTML = cats.map((c) => {
    const pct = Math.max(4, Math.min(100, Math.round((c.valuation / Math.max(grandTotal, 1)) * 100)));
    return `
      <div class="space-y-1.5">
        <div class="flex items-center justify-between text-xs gap-2">
          <span class="font-semibold saas-text">${escapeHtml(c.category)} <span class="saas-muted font-normal">(${c.product_count} SKUs • ${c.units} units)</span></span>
          <span class="font-mono font-semibold saas-text whitespace-nowrap">₹${Math.round(c.valuation).toLocaleString('en-IN')} (${pct}%)</span>
        </div>
        <div class="w-full h-2.5 progress-track">
          <div class="h-full rounded-full bg-violet-600" style="width:${pct}%"></div>
        </div>
      </div>
    `;
  }).join('');
}

function renderLowStockActionList(items) {
  const box = document.getElementById('cockpit-lowstock-list');
  if (!box) return;
  if (!items.length) {
    box.innerHTML = '<div class="p-4 rounded-lg saas-subcard text-xs font-semibold text-emerald-700 dark:text-emerald-300">All SKUs are currently above safety reorder thresholds.</div>';
    return;
  }
  box.innerHTML = items.map((p) => {
    const pct = Math.max(6, Math.min(100, Math.round((p.quantity / Math.max(p.reorder_level * 2, 1)) * 100)));
    return `
      <div class="p-3 rounded-lg saas-subcard space-y-2">
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0">
            <div class="text-xs font-semibold saas-text truncate">${escapeHtml(p.name)}</div>
            <div class="text-[11px] font-mono saas-muted">SKU: ${escapeHtml(p.sku)} • ${escapeHtml(p.supplier_name)}</div>
          </div>
          <button onclick="quickRaisePOForProduct('${p.product_id}')" class="px-2.5 py-1 text-[11px] btn-primary whitespace-nowrap shrink-0">
            Raise PO
          </button>
        </div>
        <div class="w-full h-1.5 progress-track">
          <div class="h-full rounded-full ${p.quantity === 0 ? 'bg-rose-600' : 'bg-amber-500'}" style="width:${pct}%"></div>
        </div>
        <div class="flex items-center justify-between text-[11px]">
          <span class="font-semibold text-rose-600 dark:text-rose-400">Stock: ${p.quantity}</span>
          <span class="saas-muted">Reorder: ${p.reorder_level}</span>
        </div>
      </div>
    `;
  }).join('');
}

function renderRecentActivityFeed(list) {
  const box = document.getElementById('cockpit-recent-feed');
  if (!box) return;
  if (!list.length) {
    box.innerHTML = '<div class="text-xs saas-muted">No recent audit activity recorded.</div>';
    return;
  }
  box.innerHTML = list.map((a) => {
    const pillCls = a.action === 'CREATE'
      ? 'pill-green'
      : a.action === 'DELETE'
      ? 'pill-red'
      : a.action === 'STOCK_ADJUSTMENT'
      ? 'pill-violet'
      : 'pill-blue';
    return `
      <div class="p-3 rounded-lg saas-subcard flex items-center justify-between gap-3">
        <div class="flex items-center gap-3 min-w-0">
          <span class="status-pill ${pillCls} shrink-0">${escapeHtml(a.action)}</span>
          <div class="min-w-0">
            <div class="text-xs font-semibold saas-text truncate">${escapeHtml(a.entity_id)} ${a.product_name ? '— ' + escapeHtml(a.product_name) : ''}</div>
            <div class="text-[11px] saas-muted truncate">${escapeHtml(a.reason || 'System transaction')}</div>
          </div>
        </div>
        <span class="text-[11px] font-mono saas-muted whitespace-nowrap shrink-0">${escapeHtml((a.timestamp || '').slice(0, 16))}</span>
      </div>
    `;
  }).join('');
}

// ============================================================================
// 2. ITEM MASTER & CATALOG + DEEP-LINK & CRUD MODALS
// ============================================================================
window.debouncedCatalogLoad = function () {
  clearTimeout(catalogTimer);
  catalogTimer = setTimeout(loadCatalogTable, 240);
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
    const res = await fetch(`/api/products?${q.toString()}`, { credentials: 'same-origin' });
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
    tbody.innerHTML = '<tr><td colspan="9" class="text-center py-10 saas-muted">No inventory items match your filter.</td></tr>';
    return;
  }
  tbody.innerHTML = items.map((p) => {
    const statusHtml = p.quantity === 0
      ? '<span class="status-pill pill-red">Out of Stock</span>'
      : p.is_low_stock
      ? `<span class="status-pill pill-amber">Low Stock (≤${p.reorder_level})</span>`
      : '<span class="status-pill pill-green">In Stock</span>';

    return `
      <tr onclick="openProductDetailModal('${p.product_id}')" class="cursor-pointer">
        <td class="font-mono text-xs font-semibold text-violet-700 dark:text-violet-300">${escapeHtml(p.product_id)}</td>
        <td>
          <div class="font-semibold saas-text">${escapeHtml(p.name)}</div>
          <div class="text-[11px] saas-muted">${escapeHtml((p.storage_bin || 'WH-A-01').split('(')[0].trim())} • ${escapeHtml(p.supplier_name)}</div>
        </td>
        <td><span class="status-pill pill-slate">${escapeHtml(p.category)}</span></td>
        <td class="font-mono text-xs saas-body">${escapeHtml(p.sku)}</td>
        <td class="text-right font-bold tabular-num ${p.is_low_stock ? 'text-amber-600 dark:text-amber-300' : 'saas-text'}">${p.quantity.toLocaleString('en-IN')}</td>
        <td class="text-right font-mono tabular-num saas-body">₹${p.unit_price.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
        <td class="text-right font-mono font-semibold tabular-num saas-text">₹${p.total_valuation.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
        <td>${statusHtml}</td>
        <td class="text-center" onclick="event.stopPropagation()">
          <div class="flex items-center justify-center gap-1.5">
            <button onclick="openProductDetailModal('${p.product_id}')" class="px-2 py-1 text-xs btn-secondary" title="View Details">View</button>
            <button onclick="openStockAdjustModal('${p.product_id}', ${p.quantity})" class="px-2 py-1 text-xs btn-secondary" title="Adjust Stock">Stock</button>
            <button onclick="openEditProductModal('${p.product_id}')" class="px-2 py-1 text-xs btn-secondary" title="Edit Product">Edit</button>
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
    const res = await fetch(`/api/products/${productId}`, { credentials: 'same-origin' });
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
          <div class="p-2.5 rounded-lg saas-subcard flex items-center justify-between gap-2 text-xs">
            <div class="min-w-0">
              <span class="font-bold ${m.quantity_change >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'}">${m.quantity_change >= 0 ? '+' : ''}${m.quantity_change}</span>
              <span class="saas-body ml-2">${escapeHtml(m.reason)}</span>
            </div>
            <span class="font-mono text-[11px] saas-muted shrink-0">${escapeHtml((m.timestamp || '').slice(0, 16))}</span>
          </div>
        `).join('')
      : '<div class="text-xs saas-muted">No stock movements logged yet.</div>';

    openModalById('modal-detail');
  } catch (e) {
    notifyToast('Error loading product details', 'error');
  }
};

window.openAddProductModal = async function () {
  document.getElementById('form-add-prod')?.reset();
  try {
    const r = await fetch('/api/products/next-id', { credentials: 'same-origin' });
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
    credentials: 'same-origin',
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
  const res = await fetch(`/api/products/${productId}`, { credentials: 'same-origin' });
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
    credentials: 'same-origin',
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
    credentials: 'same-origin',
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
    credentials: 'same-origin',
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

// ============================================================================
// 3. PURCHASE & SUPPLIERS (PO PIPELINE)
// ============================================================================
window.quickRaisePOForProduct = function (productId) {
  switchUserSection('procurement');
  const sel = document.getElementById('po-product-select');
  if (sel) sel.value = productId;
};

async function loadProcurementSection() {
  await refreshMasterProductsCache();
  const res = await fetch('/api/erp/purchase-orders', { credentials: 'same-origin' });
  const data = await res.json();
  if (!data.success) return;
  const tbody = document.getElementById('po-tbody');
  if (!tbody) return;

  tbody.innerHTML = data.purchase_orders.map((po) => {
    const statusBadge = po.status === 'GRN Completed'
      ? '<span class="status-pill pill-green">GRN Completed</span>'
      : po.status === 'Vendor Dispatched'
      ? '<span class="status-pill pill-blue">Dispatched by Vendor</span>'
      : po.status === 'Vendor Accepted'
      ? '<span class="status-pill pill-violet">Vendor Accepted</span>'
      : '<span class="status-pill pill-amber">Sent to Vendor</span>';

    const actionHtml = po.status === 'Vendor Dispatched'
      ? `<button onclick="prefillGRNFromPO('${po.po_number}', '${po.product_id}', ${po.ordered_qty}, '${escapeHtml(po.vendor_name)}')" class="px-2.5 py-1 text-[11px] btn-primary whitespace-nowrap">Inspect in GRN</button>`
      : `<span class="text-[11px] saas-muted font-mono whitespace-nowrap">${escapeHtml(po.tracking_code || 'Awaiting Vendor')}</span>`;

    return `
      <tr>
        <td class="font-mono text-xs font-semibold text-violet-700 dark:text-violet-300">${escapeHtml(po.po_number)}</td>
        <td class="font-semibold saas-text">${escapeHtml(po.product_name)} <span class="saas-muted font-mono text-[11px]">(${escapeHtml(po.product_id)})</span></td>
        <td class="saas-body">${escapeHtml(po.vendor_name)}</td>
        <td class="text-right font-bold saas-text">${po.ordered_qty}</td>
        <td class="text-right font-mono saas-text">₹${po.total_amount.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
        <td>${statusBadge}</td>
        <td class="font-mono text-xs saas-body">${escapeHtml(po.tracking_code || '—')}</td>
        <td class="text-xs saas-muted">${escapeHtml(po.vendor_notes || '—')}</td>
        <td class="text-center">${actionHtml}</td>
      </tr>
    `;
  }).join('');
}

window.submitCreatePO = async function (e) {
  e.preventDefault();
  const payload = {
    product_id: document.getElementById('po-product-select').value,
    ordered_qty: parseInt(document.getElementById('po-qty').value, 10),
    expected_date: document.getElementById('po-date').value || '2026-12-28',
    notes: document.getElementById('po-notes').value.trim(),
  };
  const res = await fetch('/api/erp/purchase-orders', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Failed to create PO', 'error');
    return;
  }
  notifyToast(data.message);
  document.getElementById('po-notes').value = '';
  loadProcurementSection();
};

// ============================================================================
// 4. GRN & QUALITY INSPECTION GATE
// ============================================================================
window.prefillGRNFromPO = function (poNumber, productId, qty, vendorName) {
  switchUserSection('grn');
  document.getElementById('grn-po-num').value = poNumber;
  document.getElementById('grn-product-select').value = productId;
  document.getElementById('grn-rec-qty').value = qty;
  document.getElementById('grn-acc-qty').value = qty;
  document.getElementById('grn-rej-qty').value = 0;
  document.getElementById('grn-vendor').value = vendorName;
  syncGRNBalanceHint();
};

window.syncGRNBalanceHint = function () {
  const rec = parseInt(document.getElementById('grn-rec-qty')?.value, 10) || 0;
  const acc = parseInt(document.getElementById('grn-acc-qty')?.value, 10) || 0;
  const rejEl = document.getElementById('grn-rej-qty');
  const hint = document.getElementById('grn-poka-hint');
  if (!rejEl || !hint) return;
  const rej = parseInt(rejEl.value, 10) || 0;
  if (acc + rej === rec && rec > 0) {
    hint.className = 'status-pill pill-green';
    hint.textContent = `Poka-Yoke Valid: ${acc} + ${rej} = ${rec}`;
  } else {
    hint.className = 'status-pill pill-red';
    hint.textContent = `Mismatch: ${acc} + ${rej} ≠ ${rec}`;
  }
};

async function loadGRNSection() {
  await refreshMasterProductsCache();
  syncGRNBalanceHint();
  const res = await fetch('/api/erp/grn', { credentials: 'same-origin' });
  const data = await res.json();
  if (!data.success) return;
  const tbody = document.getElementById('grn-tbody');
  if (!tbody) return;
  tbody.innerHTML = data.grns.map((g) => {
    const badge = g.quality_status === 'Passed'
      ? '<span class="status-pill pill-green">Passed (100%)</span>'
      : g.quality_status === 'Rejected'
      ? '<span class="status-pill pill-red">Rejected</span>'
      : `<span class="status-pill pill-amber">Partial (${g.acceptance_rate}%)</span>`;
    return `
      <tr>
        <td class="font-mono text-xs font-semibold text-violet-700 dark:text-violet-300">${escapeHtml(g.grn_number)}</td>
        <td class="font-mono text-xs saas-body">${escapeHtml(g.po_number || 'Direct')}</td>
        <td class="font-semibold saas-text">${escapeHtml(g.product_name)}</td>
        <td class="saas-body">${escapeHtml(g.vendor_name)}</td>
        <td class="text-right font-semibold saas-text">${g.received_qty}</td>
        <td class="text-right font-bold text-emerald-600 dark:text-emerald-400">+${g.accepted_qty}</td>
        <td class="text-right font-bold text-rose-600 dark:text-rose-400">${g.rejected_qty}</td>
        <td>${badge}</td>
        <td class="text-xs saas-muted">${escapeHtml(g.storage_bin)}</td>
        <td class="text-xs saas-muted">${escapeHtml(g.remarks || '—')}</td>
      </tr>
    `;
  }).join('');
}

window.submitGRNInspection = async function (e) {
  e.preventDefault();
  const payload = {
    po_number: document.getElementById('grn-po-num').value.trim(),
    product_id: document.getElementById('grn-product-select').value,
    vendor_name: document.getElementById('grn-vendor').value.trim(),
    received_qty: parseInt(document.getElementById('grn-rec-qty').value, 10),
    accepted_qty: parseInt(document.getElementById('grn-acc-qty').value, 10),
    rejected_qty: parseInt(document.getElementById('grn-rej-qty').value, 10),
    storage_bin: document.getElementById('grn-bin').value,
    remarks: document.getElementById('grn-remarks').value.trim(),
  };
  const res = await fetch('/api/erp/grn', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'GRN inspection rejected by Poka-Yoke gate', 'error');
    return;
  }
  notifyToast(data.message);
  document.getElementById('grn-po-num').value = '';
  document.getElementById('grn-remarks').value = '';
  loadGRNSection();
};

// ============================================================================
// 5. STORAGE BINS & WAREHOUSE TRANSFERS
// ============================================================================
async function loadWarehouseSection() {
  await refreshMasterProductsCache();
  const [sumRes, trfRes] = await Promise.all([
    fetch('/api/inventory/summary', { credentials: 'same-origin' }),
    fetch('/api/erp/transfers?type=BIN_TRANSFER', { credentials: 'same-origin' }),
  ]);
  const sum = await sumRes.json();
  const trf = await trfRes.json();

  const grid = document.getElementById('wh-bins-grid');
  if (grid && sum.success) {
    grid.innerHTML = (sum.bin_breakdown || []).map((b) => `
      <div class="saas-card p-4 space-y-1">
        <div class="text-xs font-bold text-violet-700 dark:text-violet-300 truncate">${escapeHtml(b.storage_bin)}</div>
        <div class="flex items-baseline justify-between">
          <span class="text-2xl font-bold saas-text">${b.total_units.toLocaleString('en-IN')} <span class="text-xs font-normal saas-muted">units</span></span>
          <span class="status-pill pill-slate">${b.sku_count} SKUs</span>
        </div>
        <div class="text-xs font-mono text-emerald-700 dark:text-emerald-400">₹${Math.round(b.valuation).toLocaleString('en-IN')}</div>
      </div>
    `).join('');
  }

  const tbody = document.getElementById('wh-transfers-tbody');
  if (tbody && trf.success) {
    tbody.innerHTML = trf.transfers.map((t) => `
      <tr>
        <td class="font-mono text-xs font-semibold text-violet-700 dark:text-violet-300">${escapeHtml(t.transfer_code)}</td>
        <td class="font-semibold saas-text">${escapeHtml(t.product_name)}</td>
        <td class="text-xs saas-muted">${escapeHtml(t.from_location)}</td>
        <td class="text-xs font-semibold text-emerald-700 dark:text-emerald-400">→ ${escapeHtml(t.to_location)}</td>
        <td class="text-right font-bold saas-text">${t.quantity}</td>
        <td class="text-xs saas-body">${escapeHtml(t.handled_by)}</td>
        <td class="font-mono text-xs saas-muted">${escapeHtml((t.created_at || '').slice(0, 16))}</td>
      </tr>
    `).join('');
  }
}

window.submitBinTransfer = async function (e) {
  e.preventDefault();
  const payload = {
    product_id: document.getElementById('wh-product-select').value,
    transfer_type: 'BIN_TRANSFER',
    to_location: document.getElementById('wh-target-bin').value,
    quantity: parseInt(document.getElementById('wh-qty').value, 10),
    reference_note: document.getElementById('wh-note').value.trim(),
  };
  const res = await fetch('/api/erp/transfers', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Transfer failed', 'error');
    return;
  }
  notifyToast(data.message);
  loadWarehouseSection();
};

// ============================================================================
// 6. DISPATCH, MATERIAL ISSUES & CUSTOMER RETURNS
// ============================================================================
async function loadDispatchSection() {
  await refreshMasterProductsCache();
  const res = await fetch('/api/erp/transfers', { credentials: 'same-origin' });
  const data = await res.json();
  if (!data.success) return;
  const tbody = document.getElementById('dsp-tbody');
  if (!tbody) return;
  const rows = data.transfers.filter((t) => t.transfer_type !== 'BIN_TRANSFER');
  tbody.innerHTML = rows.map((t) => {
    const isReturn = t.transfer_type === 'CUSTOMER_RETURN';
    return `
      <tr>
        <td class="font-mono text-xs font-semibold text-violet-700 dark:text-violet-300">${escapeHtml(t.transfer_code)}</td>
        <td><span class="status-pill ${isReturn ? 'pill-green' : 'pill-amber'}">${escapeHtml(t.transfer_type)}</span></td>
        <td class="font-semibold saas-text">${escapeHtml(t.product_name)}</td>
        <td class="text-xs saas-body">${escapeHtml(t.to_location)}</td>
        <td class="text-right font-bold ${isReturn ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'}">${isReturn ? '+' : '-'}${t.quantity}</td>
        <td class="text-xs saas-muted">${escapeHtml(t.reference_note || '—')}</td>
        <td class="font-mono text-xs saas-muted">${escapeHtml((t.created_at || '').slice(0, 16))}</td>
      </tr>
    `;
  }).join('');
}

window.submitDispatchOrReturn = async function (e) {
  e.preventDefault();
  const payload = {
    product_id: document.getElementById('dsp-product-select').value,
    transfer_type: document.getElementById('dsp-type').value,
    to_location: document.getElementById('dsp-party').value.trim(),
    quantity: parseInt(document.getElementById('dsp-qty').value, 10),
    reference_note: document.getElementById('dsp-note').value.trim(),
  };
  const res = await fetch('/api/erp/transfers', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Dispatch blocked by Poka-Yoke guard', 'error');
    return;
  }
  notifyToast(data.message);
  document.getElementById('dsp-party').value = '';
  document.getElementById('dsp-note').value = '';
  loadDispatchSection();
};

// ============================================================================
// 7. PHYSICAL STOCKTAKING RECONCILIATION & QUARANTINE WRITE-OFF
// ============================================================================
async function loadReconciliationSection() {
  await refreshMasterProductsCache();
  const [stkRes, qrnRes] = await Promise.all([
    fetch('/api/erp/stocktakes', { credentials: 'same-origin' }),
    fetch('/api/erp/quarantine', { credentials: 'same-origin' }),
  ]);
  const stk = await stkRes.json();
  const qrn = await qrnRes.json();

  const stkBody = document.getElementById('stk-tbody');
  if (stkBody && stk.success) {
    stkBody.innerHTML = stk.stocktakes.map((s) => `
      <tr>
        <td class="font-mono text-xs font-semibold text-violet-700 dark:text-violet-300">${escapeHtml(s.audit_code)}</td>
        <td class="font-semibold saas-text">${escapeHtml(s.product_name)}</td>
        <td class="text-right font-mono saas-body">${s.system_qty}</td>
        <td class="text-right font-mono font-bold saas-text">${s.physical_qty}</td>
        <td class="text-right font-bold ${s.variance === 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-amber-600 dark:text-amber-300'}">${s.variance >= 0 ? '+' : ''}${s.variance}</td>
        <td class="text-xs saas-muted">${escapeHtml(s.auditor)}</td>
        <td class="text-xs saas-muted">${escapeHtml(s.notes || 'Reconciled')}</td>
      </tr>
    `).join('');
  }

  const qrnBody = document.getElementById('qrn-tbody');
  if (qrnBody && qrn.success) {
    const lossEl = document.getElementById('qrn-total-loss');
    if (lossEl) lossEl.textContent = `₹${(qrn.total_financial_loss || 0).toLocaleString('en-IN', { minimumFractionDigits: 2 })}`;
    qrnBody.innerHTML = qrn.quarantine_logs.map((q) => `
      <tr>
        <td class="font-mono text-xs font-semibold text-rose-600 dark:text-rose-400">${escapeHtml(q.record_code)}</td>
        <td class="font-semibold saas-text">${escapeHtml(q.product_name)}</td>
        <td><span class="status-pill pill-red">${escapeHtml(q.issue_type)}</span></td>
        <td class="text-right font-bold text-rose-600 dark:text-rose-400">-${q.quantity}</td>
        <td class="text-right font-mono text-amber-700 dark:text-amber-300">₹${q.financial_loss.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
        <td class="text-xs saas-body">${escapeHtml(q.disposition)}</td>
        <td class="text-xs saas-muted">${escapeHtml(q.reason || '—')}</td>
      </tr>
    `).join('');
  }
}

window.submitStocktakeAudit = async function (e) {
  e.preventDefault();
  const payload = {
    product_id: document.getElementById('stk-product-select').value,
    physical_qty: parseInt(document.getElementById('stk-phys-qty').value, 10),
    auto_reconcile: true,
    notes: document.getElementById('stk-notes').value.trim(),
  };
  const res = await fetch('/api/erp/stocktakes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Stocktake error', 'error');
    return;
  }
  notifyToast(data.message);
  loadReconciliationSection();
};

window.submitQuarantineLog = async function (e) {
  e.preventDefault();
  const payload = {
    product_id: document.getElementById('qrn-product-select').value,
    issue_type: document.getElementById('qrn-type').value,
    quantity: parseInt(document.getElementById('qrn-qty').value, 10),
    disposition: document.getElementById('qrn-disp').value,
    reason: document.getElementById('qrn-reason').value.trim(),
  };
  const res = await fetch('/api/erp/quarantine', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Quarantine action blocked', 'error');
    return;
  }
  notifyToast(data.message);
  loadReconciliationSection();
};

// ============================================================================
// 9. IMMUTABLE JSON AUDIT LEDGER
// ============================================================================
window.debouncedAuditLoad = function () {
  clearTimeout(auditTimer);
  auditTimer = setTimeout(loadAuditLedger, 240);
};

async function loadAuditLedger() {
  const s = document.getElementById('aud-search')?.value || '';
  const act = document.getElementById('aud-action')?.value || 'All';
  const q = new URLSearchParams();
  if (s) q.set('search', s);
  if (act) q.set('action', act);

  const res = await fetch(`/api/audit/logs?${q.toString()}`, { credentials: 'same-origin' });
  const data = await res.json();
  if (!data.success) return;
  const tbody = document.getElementById('aud-tbody');
  if (!tbody) return;
  tbody.innerHTML = data.logs.map((l) => `
    <tr>
      <td class="font-mono text-xs saas-muted">#${l.id}</td>
      <td class="font-mono text-xs saas-body">${escapeHtml(l.timestamp)}</td>
      <td><span class="status-pill pill-violet">${escapeHtml(l.action)}</span></td>
      <td class="font-mono text-xs font-semibold saas-text">${escapeHtml(l.entity_type)}:${escapeHtml(l.entity_id)}</td>
      <td class="text-xs saas-body">${escapeHtml(l.reason || '—')}</td>
      <td class="font-mono text-[11px] text-emerald-700 dark:text-emerald-300 max-w-md truncate" title="${escapeHtml(JSON.stringify(l.new_values || {}))}">
        ${l.new_values ? escapeHtml(JSON.stringify(l.new_values)) : '—'}
      </td>
    </tr>
  `).join('');
}

function checkDeepLinkHash() {
  if (window.location.hash.startsWith('#product/')) {
    const pid = window.location.hash.replace('#product/', '').trim();
    if (pid) window.openProductDetailModal(pid);
  }
}
window.addEventListener('hashchange', checkDeepLinkHash);

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    ['modal-detail', 'modal-add-prod', 'modal-edit-prod', 'modal-adjust-stock', 'modal-vendor-dispatch', 'modal-log-defect']
      .forEach((id) => window.closeModalById(id));
  } else if (e.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName || '')) {
    const vPortal = document.getElementById('screen-vendor-portal');
    const uCat = document.getElementById('ops-sec-catalog');
    if (vPortal && !vPortal.classList.contains('hidden')) {
      e.preventDefault();
      document.getElementById('vnd-search-input')?.focus();
    } else if (uCat && !uCat.classList.contains('hidden')) {
      e.preventDefault();
      document.getElementById('cat-search')?.focus();
    }
  }
});
