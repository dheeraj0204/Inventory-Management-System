/* ==========================================================================
   Dedicated External Vendor Partner Portal — Crisp SaaS Sync Workspace
   ========================================================================== */

const VENDOR_SECTIONS = ['vendor_inventory', 'vendor_pos', 'vendor_proactive', 'vendor_activity'];
const VENDOR_META = {
  vendor_inventory: { title: 'Live User Inventory Sync', subtitle: 'Every product created or edited by internal Users fetches here in real time.' },
  vendor_pos: { title: 'Incoming User Purchase Orders', subtitle: 'Accept pending POs or attach tracking numbers and dispatch shipments.' },
  vendor_proactive: { title: 'Dispatch Replenishment Batch', subtitle: 'Proactively restock low-stock User items directly into the GRN Quality Gate.' },
  vendor_activity: { title: 'User Inventory Activity Log', subtitle: 'Live stream of catalog creations, stock adjustments, and audits.' },
};

let vendorSearchTimer = null;

window.initVendorWorkspace = async function () {
  switchVendorSection('vendor_inventory');
  await refreshVendorLiveFeed();
};

window.switchVendorSection = function (sec) {
  VENDOR_SECTIONS.forEach((s) => {
    const view = document.getElementById(`vnd-sec-${s}`);
    const btn = document.getElementById(`vnd-nav-${s}`);
    if (s === sec) {
      view?.classList.remove('hidden');
      btn?.classList.add('active');
    } else {
      view?.classList.add('hidden');
      btn?.classList.remove('active');
    }
  });
  const meta = VENDOR_META[sec] || VENDOR_META.vendor_inventory;
  const titleEl = document.getElementById('vnd-page-title');
  const subEl = document.getElementById('vnd-page-subtitle');
  if (titleEl) titleEl.textContent = meta.title;
  if (subEl) subEl.textContent = meta.subtitle;
};

window.debouncedVendorFeed = function () {
  clearTimeout(vendorSearchTimer);
  vendorSearchTimer = setTimeout(refreshVendorLiveFeed, 240);
};

window.refreshVendorLiveFeed = async function () {
  const supplier = document.getElementById('vnd-supplier-filter')?.value || 'All';
  const search = document.getElementById('vnd-search-input')?.value || '';
  const urgency = document.getElementById('vnd-urgency-filter')?.value || 'All';

  const q = new URLSearchParams();
  if (supplier && supplier !== 'All') q.set('supplier', supplier);
  if (search) q.set('search', search);

  try {
    const res = await fetch(`/api/vendor/feed?${q.toString()}`, { credentials: 'same-origin' });
    const data = await res.json();
    if (!data.success) return;

    const k = data.kpis;
    IMS3D.rollNumber('vkpi-synced-items', k.synced_user_items);
    IMS3D.rollNumber('vkpi-user-units', k.total_user_units);
    IMS3D.rollNumber('vkpi-urgent', k.urgent_restock_items);
    IMS3D.rollNumber('vkpi-opportunity', k.replenishment_opportunity_value, { currency: true });
    IMS3D.rollNumber('vkpi-open-pos', k.open_po_count);
    IMS3D.rollNumber('vkpi-pass-rate', k.grn_quality_pass_rate, { decimals: 1 });

    const supSel = document.getElementById('vnd-supplier-filter');
    if (supSel && supSel.options.length <= 1) {
      supSel.innerHTML = '<option value="All">All User Suppliers (Full Catalog Sync)</option>' +
        (data.suppliers || []).map((s) => `<option value="${escapeHtml(s)}">${escapeHtml(s)}</option>`).join('');
    }

    const prodSel = document.getElementById('vnd-proactive-product');
    if (prodSel) {
      prodSel.innerHTML = (data.inventory_items || []).map((p) =>
        `<option value="${p.product_id}">${escapeHtml(p.product_id)} — ${escapeHtml(p.name)} [User Stock: ${p.quantity} | Reorder: ${p.reorder_level}]</option>`
      ).join('');
    }

    let items = data.inventory_items || [];
    if (urgency !== 'All') {
      items = items.filter((i) => i.urgency === urgency);
    }
    renderVendorInventoryRows(items);
    renderVendorPurchaseOrders(data.purchase_orders || []);
    renderVendorUserActivity(data.live_user_activity || []);
  } catch (e) {
    console.error('Error fetching vendor feed:', e);
  }
};

function renderVendorInventoryRows(items) {
  const tbody = document.getElementById('vnd-inventory-tbody');
  if (!tbody) return;
  if (!items.length) {
    tbody.innerHTML = '<tr><td colspan="9" class="text-center py-10 saas-muted">No synced user inventory items match this filter.</td></tr>';
    return;
  }

  tbody.innerHTML = items.map((p) => {
    const urgBadge = p.urgency === 'CRITICAL'
      ? '<span class="status-pill pill-red">Critical (0)</span>'
      : p.urgency === 'HIGH'
      ? '<span class="status-pill pill-amber">Low Stock</span>'
      : p.urgency === 'WATCH'
      ? '<span class="status-pill pill-blue">Watch</span>'
      : '<span class="status-pill pill-green">Healthy</span>';

    return `
      <tr>
        <td class="font-mono text-xs font-semibold text-teal-700 dark:text-teal-300">${escapeHtml(p.product_id)}</td>
        <td>
          <div class="font-semibold saas-text">${escapeHtml(p.name)}</div>
          <div class="text-[11px] saas-muted">${escapeHtml(p.supplier_name)}</div>
        </td>
        <td><span class="status-pill pill-slate">${escapeHtml(p.category)}</span></td>
        <td class="font-mono text-xs saas-body">${escapeHtml(p.sku)}</td>
        <td class="text-right font-bold ${p.is_low_stock ? 'text-rose-600 dark:text-rose-400' : 'saas-text'}">${p.quantity}</td>
        <td class="text-right font-mono saas-muted">${p.reorder_level}</td>
        <td class="text-right font-mono font-semibold text-teal-700 dark:text-teal-300">${p.suggested_restock_qty > 0 ? '+' + p.suggested_restock_qty : '—'}</td>
        <td>${urgBadge}</td>
        <td class="text-center">
          <button onclick="prefillVendorProactive('${p.product_id}', ${Math.max(5, p.suggested_restock_qty || 10)})" class="px-2.5 py-1 text-[11px] btn-vendor whitespace-nowrap">
            Dispatch Restock
          </button>
        </td>
      </tr>
    `;
  }).join('');
}

function renderVendorPurchaseOrders(pos) {
  const tbody = document.getElementById('vnd-po-tbody');
  if (!tbody) return;
  tbody.innerHTML = pos.map((po) => {
    const canAct = po.status === 'Sent to Vendor' || po.status === 'Vendor Accepted';
    const actHtml = canAct
      ? `
        <div class="flex items-center justify-center gap-1.5">
          ${po.status === 'Sent to Vendor' ? `<button onclick="vendorQuickAcceptPO('${po.po_number}')" class="px-2.5 py-1 text-[11px] btn-secondary">Accept</button>` : ''}
          <button onclick="openVendorDispatchModal('${po.po_number}', '${escapeHtml(po.product_name)}', ${po.ordered_qty})" class="px-2.5 py-1 text-[11px] btn-vendor">Dispatch</button>
        </div>
      `
      : `<span class="text-[11px] font-mono text-emerald-700 dark:text-emerald-300">${escapeHtml(po.status)} ${po.tracking_code ? '• ' + escapeHtml(po.tracking_code) : ''}</span>`;

    return `
      <tr>
        <td class="font-mono text-xs font-semibold text-teal-700 dark:text-teal-300">${escapeHtml(po.po_number)}</td>
        <td class="font-semibold saas-text">${escapeHtml(po.product_name)} <span class="text-xs font-mono saas-muted">(${escapeHtml(po.product_id)})</span></td>
        <td class="saas-body">${escapeHtml(po.vendor_name)}</td>
        <td class="text-right font-bold saas-text">${po.ordered_qty}</td>
        <td class="text-right font-mono saas-text">₹${po.total_amount.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
        <td class="text-xs saas-body">${escapeHtml(po.requested_by)}</td>
        <td class="font-mono text-xs saas-muted">${escapeHtml(po.expected_date)}</td>
        <td class="text-center">${actHtml}</td>
      </tr>
    `;
  }).join('');
}

function renderVendorUserActivity(logs) {
  const box = document.getElementById('vnd-activity-list');
  if (!box) return;
  box.innerHTML = logs.map((l) => `
    <div class="p-3 rounded-lg saas-subcard flex items-center justify-between gap-3 text-xs">
      <div class="flex items-center gap-2 min-w-0">
        <span class="status-pill pill-teal shrink-0">${escapeHtml(l.action)}</span>
        <span class="font-mono font-semibold saas-text shrink-0">${escapeHtml(l.entity_type)}:${escapeHtml(l.entity_id)}</span>
        <span class="saas-muted truncate">${escapeHtml(l.reason || '')}</span>
      </div>
      <span class="font-mono text-[11px] saas-muted whitespace-nowrap shrink-0">${escapeHtml((l.timestamp || '').slice(0, 16))}</span>
    </div>
  `).join('');
}

window.vendorQuickAcceptPO = async function (poNumber) {
  const res = await fetch(`/api/vendor/po/${poNumber}/respond`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify({
      status: 'Vendor Accepted',
      vendor_notes: 'Order acknowledged by Vendor Partner; preparing batch.',
    }),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Could not accept PO', 'error');
    return;
  }
  notifyToast(data.message);
  refreshVendorLiveFeed();
};

window.openVendorDispatchModal = function (poNumber, prodName, qty) {
  document.getElementById('vdisp-po-num').value = poNumber;
  document.getElementById('vdisp-po-label').textContent = `${poNumber} — ${prodName} (${qty} units)`;
  document.getElementById('vdisp-tracking').value = `TRK-VND-${Math.floor(10000 + Math.random() * 89999)}`;
  document.getElementById('vdisp-notes').value = 'QC-certified batch dispatched with packing list';
  openModalById('modal-vendor-dispatch');
};

window.submitVendorPODispatch = async function (e) {
  e.preventDefault();
  const poNum = document.getElementById('vdisp-po-num').value;
  const payload = {
    status: 'Vendor Dispatched',
    tracking_code: document.getElementById('vdisp-tracking').value.trim(),
    vendor_notes: document.getElementById('vdisp-notes').value.trim(),
  };
  const res = await fetch(`/api/vendor/po/${poNum}/respond`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Dispatch update failed', 'error');
    return;
  }
  notifyToast(data.message);
  closeModalById('modal-vendor-dispatch');
  refreshVendorLiveFeed();
};

window.prefillVendorProactive = function (productId, suggestedQty) {
  switchVendorSection('vendor_proactive');
  const sel = document.getElementById('vnd-proactive-product');
  if (sel) sel.value = productId;
  document.getElementById('vnd-proactive-qty').value = suggestedQty;
  document.getElementById('vnd-proactive-trk').value = `TRK-SUP-${Math.floor(10000 + Math.random() * 89999)}`;
};

window.submitVendorProactiveShipment = async function (e) {
  e.preventDefault();
  const payload = {
    product_id: document.getElementById('vnd-proactive-product').value,
    dispatch_qty: parseInt(document.getElementById('vnd-proactive-qty').value, 10),
    tracking_code: document.getElementById('vnd-proactive-trk').value.trim(),
    vendor_notes: document.getElementById('vnd-proactive-notes').value.trim(),
  };
  const res = await fetch('/api/vendor/proactive-shipment', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Shipment failed', 'error');
    return;
  }
  notifyToast(data.message);
  switchVendorSection('vendor_pos');
  refreshVendorLiveFeed();
};
