/* ==========================================================================
   Dedicated External Vendor Partner Workspace — Real-Time User Inventory Sync
   ========================================================================== */

const VENDOR_SECTIONS = ['vendor_inventory', 'vendor_pos', 'vendor_proactive', 'vendor_activity'];
let vendorCache = null;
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
};

window.debouncedVendorFeed = function () {
  clearTimeout(vendorSearchTimer);
  vendorSearchTimer = setTimeout(refreshVendorLiveFeed, 250);
};

window.refreshVendorLiveFeed = async function () {
  const supplier = document.getElementById('vnd-supplier-filter')?.value || 'All';
  const search = document.getElementById('vnd-search-input')?.value || '';
  const urgency = document.getElementById('vnd-urgency-filter')?.value || 'All';

  const q = new URLSearchParams();
  if (supplier && supplier !== 'All') q.set('supplier', supplier);
  if (search) q.set('search', search);

  try {
    const res = await fetch(`/api/vendor/feed?${q.toString()}`);
    const data = await res.json();
    if (!data.success) return;
    vendorCache = data;

    // 1. Update Rolling Vendor KPIs
    const k = data.kpis;
    IMS3D.rollNumber('vkpi-synced-items', k.synced_user_items);
    IMS3D.rollNumber('vkpi-user-units', k.total_user_units);
    IMS3D.rollNumber('vkpi-urgent', k.urgent_restock_items);
    IMS3D.rollNumber('vkpi-opportunity', k.replenishment_opportunity_value, { currency: true });
    IMS3D.rollNumber('vkpi-open-pos', k.open_po_count);
    IMS3D.rollNumber('vkpi-pass-rate', k.grn_quality_pass_rate, { decimals: 1 });

    // 2. Populate Supplier filter preserving selection
    const supSel = document.getElementById('vnd-supplier-filter');
    if (supSel && supSel.options.length <= 1) {
      supSel.innerHTML = '<option value="All">All User Suppliers (Full Catalog Sync)</option>' +
        (data.suppliers || []).map((s) => `<option value="${escapeHtml(s)}">${escapeHtml(s)}</option>`).join('');
    }

    // 3. Populate Proactive Dispatch Product Select
    const prodSel = document.getElementById('vnd-proactive-product');
    if (prodSel) {
      prodSel.innerHTML = (data.inventory_items || []).map((p) =>
        `<option value="${p.product_id}">${escapeHtml(p.product_id)} — ${escapeHtml(p.name)} [User Stock: ${p.quantity} | Reorder: ${p.reorder_level}]</option>`
      ).join('');
    }

    // 4. Render Synced User Inventory Table
    let items = data.inventory_items || [];
    if (urgency !== 'All') {
      items = items.filter((i) => i.urgency === urgency);
    }
    renderVendorInventoryRows(items);

    // 5. Render Vendor Purchase Orders Queue
    renderVendorPurchaseOrders(data.purchase_orders || []);

    // 6. Render Live User Activity Stream
    renderVendorUserActivity(data.live_user_activity || []);
    IMS3D.attach3DTilt();
  } catch (e) {
    console.error('Error fetching vendor feed:', e);
  }
};

function renderVendorInventoryRows(items) {
  const tbody = document.getElementById('vnd-inventory-tbody');
  if (!tbody) return;
  if (!items.length) {
    tbody.innerHTML = '<tr><td colspan="10" class="text-center py-10 text-slate-400">No synced user inventory items match this filter.</td></tr>';
    return;
  }

  tbody.innerHTML = items.map((p) => {
    const urgBadge = p.urgency === 'CRITICAL'
      ? '<span class="status-pill px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-rose-500/25 text-rose-300 border border-rose-500/50">🚨 CRITICAL (0)</span>'
      : p.urgency === 'HIGH'
      ? '<span class="status-pill px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-amber-500/25 text-amber-300 border border-amber-500/50">⚡ LOW STOCK</span>'
      : p.urgency === 'WATCH'
      ? '<span class="status-pill px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-cyan-500/20 text-cyan-300 border border-cyan-500/40">👁️ WATCH</span>'
      : '<span class="status-pill px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/35">✔ HEALTHY</span>';

    return `
      <tr>
        <td class="font-mono text-xs font-bold text-rose-300">${escapeHtml(p.product_id)}</td>
        <td class="font-semibold text-white">${escapeHtml(p.name)}</td>
        <td><span class="status-pill px-2 py-0.5 rounded text-[11px] bg-slate-800 text-slate-200">${escapeHtml(p.category)}</span></td>
        <td class="font-mono text-xs text-slate-300">${escapeHtml(p.sku)}</td>
        <td class="text-xs text-slate-300">${escapeHtml(p.supplier_name)}</td>
        <td class="text-right font-extrabold ${p.is_low_stock ? 'text-rose-300' : 'text-white'}">${p.quantity}</td>
        <td class="text-right font-mono text-slate-300">${p.reorder_level}</td>
        <td class="text-right font-mono font-bold text-cyan-300">${p.suggested_restock_qty > 0 ? '+' + p.suggested_restock_qty : '—'}</td>
        <td>${urgBadge}</td>
        <td class="text-center">
          <button onclick="prefillVendorProactive('${p.product_id}', ${Math.max(5, p.suggested_restock_qty || 10)})" class="px-2.5 py-1 rounded-lg text-[11px] font-bold btn-vendor-rgb whitespace-nowrap">
            🚚 Dispatch Restock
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
          ${po.status === 'Sent to Vendor' ? `<button onclick="vendorQuickAcceptPO('${po.po_number}')" class="px-2.5 py-1 rounded-lg text-[11px] font-bold btn-glass text-emerald-300">✅ Accept</button>` : ''}
          <button onclick="openVendorDispatchModal('${po.po_number}', '${escapeHtml(po.product_name)}', ${po.ordered_qty})" class="px-2.5 py-1 rounded-lg text-[11px] font-bold btn-vendor-rgb">🚚 Dispatch</button>
        </div>
      `
      : `<span class="text-[11px] font-mono text-emerald-300">${escapeHtml(po.status)} ${po.tracking_code ? '• ' + escapeHtml(po.tracking_code) : ''}</span>`;

    return `
      <tr>
        <td class="font-mono text-xs font-bold text-rose-300">${escapeHtml(po.po_number)}</td>
        <td class="font-semibold text-white">${escapeHtml(po.product_name)} <span class="text-xs font-mono text-slate-400">(${escapeHtml(po.product_id)})</span></td>
        <td class="text-slate-300">${escapeHtml(po.vendor_name)}</td>
        <td class="text-right font-bold text-white">${po.ordered_qty}</td>
        <td class="text-right font-mono text-emerald-300">₹${po.total_amount.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</td>
        <td class="text-xs text-slate-300">${escapeHtml(po.requested_by)}</td>
        <td class="font-mono text-xs text-slate-400">${escapeHtml(po.expected_date)}</td>
        <td class="text-center">${actHtml}</td>
      </tr>
    `;
  }).join('');
}

function renderVendorUserActivity(logs) {
  const box = document.getElementById('vnd-activity-list');
  if (!box) return;
  box.innerHTML = logs.map((l) => `
    <div class="p-3 rounded-xl bg-slate-900/80 border border-slate-800 flex items-center justify-between gap-3 text-xs">
      <div>
        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/20 text-rose-300 mr-2">${escapeHtml(l.action)}</span>
        <span class="font-mono font-bold text-cyan-300">${escapeHtml(l.entity_type)}:${escapeHtml(l.entity_id)}</span>
        <span class="text-slate-300 ml-2">${escapeHtml(l.reason || '')}</span>
      </div>
      <span class="font-mono text-[11px] text-slate-500 whitespace-nowrap">${escapeHtml((l.timestamp || '').slice(0, 16))}</span>
    </div>
  `).join('');
}

window.vendorQuickAcceptPO = async function (poNumber) {
  const res = await fetch(`/api/vendor/po/${poNumber}/respond`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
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
