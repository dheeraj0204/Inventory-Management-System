/* ==========================================================================
   TQM, 10-Role Voice of Customer (24 VoCs) & QFD House of Quality Hub
   ========================================================================== */

let qfdVocCache = null;
let activeVocRole = 'All';

window.switchTQMSubtab = function (sub) {
  ['ctq', 'fmea', 'voc', 'hoq'].forEach((k) => {
    const el = document.getElementById(`tqm-sub-${k}`);
    const btn = document.getElementById(`tqm-subbtn-${k}`);
    if (k === sub) {
      el?.classList.remove('hidden');
      if (btn) btn.className = 'px-3.5 py-2 text-xs font-semibold btn-primary';
    } else {
      el?.classList.add('hidden');
      if (btn) btn.className = 'px-3.5 py-2 text-xs font-semibold btn-secondary';
    }
  });
};

window.loadTQMAndQFDHub = async function () {
  try {
    const [tqmRes, defRes, fmeaRes, pdcaRes, vocRes, hoqRes] = await Promise.all([
      fetch('/api/tqm/summary', { credentials: 'same-origin' }),
      fetch('/api/tqm/defects', { credentials: 'same-origin' }),
      fetch('/api/tqm/fmea', { credentials: 'same-origin' }),
      fetch('/api/tqm/pdca', { credentials: 'same-origin' }),
      fetch('/api/qfd/stakeholders-voc', { credentials: 'same-origin' }),
      fetch('/api/qfd/house-of-quality', { credentials: 'same-origin' }),
    ]);

    const tqm = await tqmRes.json();
    const defs = await defRes.json();
    const fmea = await fmeaRes.json();
    const pdca = await pdcaRes.json();
    const voc = await vocRes.json();
    const hoq = await hoqRes.json();

    if (tqm.success) {
      renderCTQCards(tqm.ctq_metrics?.metrics || []);
      renderParetoBars(tqm.pareto);
    }
    if (defs.success) renderDefectChecksheet(defs.defects || []);
    if (fmea.success) renderFMEAMatrix(fmea.items || []);
    if (pdca.success) renderPDCACards(pdca.items || []);
    if (voc.success) {
      qfdVocCache = voc;
      renderVoCFilterChips(voc.roles || []);
      renderVoCCards();
    }
    if (hoq.success) {
      renderHouseOfQualityView(hoq);
    }
  } catch (e) {
    console.error('Error loading TQM & QFD Hub:', e);
  }
};

function renderCTQCards(metrics) {
  const box = document.getElementById('tqm-ctq-grid');
  if (!box) return;
  box.innerHTML = metrics.map((m) => {
    const ok = m.status === 'PASS';
    return `
      <div class="saas-card p-4 space-y-1">
        <div class="flex items-center justify-between">
          <span class="font-mono text-[11px] font-bold text-violet-700 dark:text-violet-300">${escapeHtml(m.ctq_id)}</span>
          <span class="status-pill ${ok ? 'pill-green' : 'pill-amber'}">${escapeHtml(m.status)}</span>
        </div>
        <div class="text-xs font-bold saas-text pt-1">${escapeHtml(m.characteristic)}</div>
        <div class="text-xl font-bold ${ok ? 'text-emerald-600 dark:text-emerald-400' : 'text-amber-600 dark:text-amber-300'}">${escapeHtml(m.actual)}</div>
        <div class="text-[11px] saas-muted">Target: ${escapeHtml(m.target)}</div>
      </div>
    `;
  }).join('');
}

function renderParetoBars(pareto) {
  const box = document.getElementById('tqm-pareto-box');
  const note = document.getElementById('tqm-pareto-vital');
  if (!box || !pareto || !pareto.categories?.length) return;
  const maxC = Math.max(...pareto.counts, 1);
  box.innerHTML = `
    <div class="flex items-end justify-between gap-2.5 h-52 px-2 pt-6 pb-2">
      ${pareto.categories.map((cat, i) => {
        const hPct = Math.max(10, Math.round((pareto.counts[i] / maxC) * 76));
        const cum = pareto.cumulative_percentages[i];
        return `
          <div class="flex-1 flex flex-col items-center justify-end h-full">
            <span class="text-[10px] font-mono font-bold text-violet-700 dark:text-violet-300 mb-1">${cum}%</span>
            <div class="w-full max-w-[44px] rounded-t-md bg-violet-600" style="height:${hPct}%"></div>
            <span class="text-[10px] saas-body font-semibold mt-1.5 truncate w-full text-center" title="${escapeHtml(cat)}">${escapeHtml(cat.split(' ')[0])}</span>
            <span class="text-[10px] font-mono saas-muted">${pareto.counts[i]}</span>
          </div>
        `;
      }).join('')}
    </div>
  `;
  if (note) {
    note.innerHTML = `<strong class="text-violet-700 dark:text-violet-300">Pareto 80/20 Vital Few:</strong> <span class="saas-text font-semibold">${escapeHtml((pareto.vital_few || []).join(', '))}</span> account for ~80% of cumulative quality non-conformances (${pareto.total_defects} occurrences).`;
  }
}

function renderDefectChecksheet(defects) {
  const box = document.getElementById('tqm-defects-list');
  if (!box) return;
  box.innerHTML = defects.map((d) => `
    <div class="p-3 rounded-lg saas-subcard flex items-start justify-between gap-2 text-xs">
      <div>
        <div class="flex items-center gap-1.5 flex-wrap">
          <span class="font-mono font-bold text-violet-700 dark:text-violet-300">${escapeHtml(d.defect_code)}</span>
          <span class="font-semibold saas-text">${escapeHtml(d.category)}</span>
          <span class="status-pill pill-amber">${escapeHtml(d.severity)} (${d.occurrence_count}x)</span>
          <span class="status-pill ${d.status === 'Resolved' ? 'pill-green' : 'pill-red'}">${escapeHtml(d.status)}</span>
        </div>
        <div class="saas-body mt-1">${escapeHtml(d.description)}</div>
        ${d.corrective_action ? `<div class="text-[11px] text-emerald-700 dark:text-emerald-400 mt-1">Poka-Yoke: ${escapeHtml(d.corrective_action)}</div>` : ''}
      </div>
      ${d.status !== 'Resolved' ? `<button onclick="resolveDefectItem('${d.defect_code}')" class="px-2.5 py-1 text-[11px] btn-secondary whitespace-nowrap">Resolve</button>` : ''}
    </div>
  `).join('');
}

window.resolveDefectItem = async function (code) {
  const res = await fetch(`/api/tqm/defects/${code}/resolve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify({ corrective_action: 'Verified Poka-Yoke control in Web Operations Portal' }),
  });
  const data = await res.json();
  if (data.success) {
    notifyToast(data.message);
    window.loadTQMAndQFDHub();
  }
};

window.submitNewDefect = async function (e) {
  e.preventDefault();
  const payload = {
    category: document.getElementById('def-cat').value,
    severity: document.getElementById('def-sev').value,
    occurrence_count: parseInt(document.getElementById('def-cnt').value, 10),
    description: document.getElementById('def-desc').value.trim(),
    corrective_action: document.getElementById('def-act').value.trim(),
  };
  const res = await fetch('/api/tqm/defects', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'same-origin',
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Could not log defect', 'error');
    return;
  }
  notifyToast(`Defect ${data.defect.defect_code} logged to Checksheet`);
  closeModalById('modal-log-defect');
  window.loadTQMAndQFDHub();
};

function renderFMEAMatrix(items) {
  const tbody = document.getElementById('tqm-fmea-tbody');
  if (!tbody) return;
  tbody.innerHTML = items.map((i) => `
    <tr>
      <td class="font-semibold saas-text">${escapeHtml(i.process_step)}</td>
      <td class="font-semibold text-violet-700 dark:text-violet-300">${escapeHtml(i.failure_mode)}</td>
      <td class="text-xs saas-body">${escapeHtml(i.failure_effect)}</td>
      <td class="text-xs text-emerald-700 dark:text-emerald-400">${escapeHtml(i.existing_controls)}</td>
      <td class="text-center font-semibold saas-text">${i.severity}</td>
      <td class="text-center font-semibold saas-text">${i.occurrence}</td>
      <td class="text-center font-semibold saas-text">${i.detection}</td>
      <td class="text-center font-bold text-amber-700 dark:text-amber-300">${i.rpn}</td>
      <td class="text-xs saas-muted">${escapeHtml(i.recommended_action)}</td>
    </tr>
  `).join('');
}

function renderPDCACards(items) {
  const box = document.getElementById('tqm-pdca-grid');
  if (!box) return;
  box.innerHTML = items.map((p) => `
    <div class="saas-card p-4 space-y-1.5">
      <div class="flex items-center justify-between">
        <span class="status-pill pill-violet">Stage: ${escapeHtml(p.stage)}</span>
        <span class="status-pill pill-green">${escapeHtml(p.status)}</span>
      </div>
      <div class="text-xs font-bold saas-text pt-1">${escapeHtml(p.title)}</div>
      <div class="text-[11px] saas-muted">${escapeHtml(p.problem_statement)}</div>
      <div class="text-[11px] saas-muted pt-1.5 border-t border-slate-200 dark:border-zinc-800">Owner: ${escapeHtml(p.owner)}</div>
    </div>
  `).join('');
}

function renderVoCFilterChips(roles) {
  const bar = document.getElementById('voc-role-chips');
  if (!bar) return;
  const allChip = `<button onclick="selectVoCRole('All')" class="px-3 py-1.5 text-xs ${activeVocRole === 'All' ? 'btn-primary' : 'btn-secondary'}">All 10 Roles (24 VoCs)</button>`;
  const roleChips = roles.map((r) => `
    <button onclick="selectVoCRole('${r.code}')" class="px-3 py-1.5 text-xs ${activeVocRole === r.code ? 'btn-primary' : 'btn-secondary'}">
      ${escapeHtml(r.display_name)} (${r.voc_count})
    </button>
  `).join('');
  bar.innerHTML = allChip + roleChips;
}

window.selectVoCRole = function (roleCode) {
  activeVocRole = roleCode;
  if (qfdVocCache) {
    renderVoCFilterChips(qfdVocCache.roles || []);
    renderVoCCards();
  }
};

function renderVoCCards() {
  const grid = document.getElementById('voc-cards-grid');
  if (!grid || !qfdVocCache) return;
  const list = (qfdVocCache.voc_catalog || []).filter((v) => activeVocRole === 'All' || v.role_code === activeVocRole);
  grid.innerHTML = list.map((v) => `
    <div class="saas-card p-4 space-y-2">
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-2">
          <span class="status-pill pill-violet font-mono">${escapeHtml(v.voc_id)}</span>
          <span class="text-xs font-bold saas-text">${escapeHtml(v.role_display)}</span>
        </div>
        <span class="status-pill pill-green">Rating: ${v.importance}/5 ★</span>
      </div>
      <div class="text-xs italic saas-body saas-subcard p-2.5">"${escapeHtml(v.verbatim_quote)}"</div>
      <div class="text-xs"><strong class="text-violet-700 dark:text-violet-300">WHAT (Need):</strong> <span class="saas-text">${escapeHtml(v.customer_need)}</span></div>
      <div class="text-xs"><strong class="text-emerald-700 dark:text-emerald-400">HOW (Implemented):</strong> <span class="saas-text">${escapeHtml(v.implemented_feature)}</span></div>
      <div class="text-[11px] saas-muted"><strong class="saas-body">CTQ & Poka-Yoke:</strong> ${escapeHtml(v.ctq_metric)} • ${escapeHtml(v.poka_yoke_control)}</div>
    </div>
  `).join('');
}

function renderHouseOfQualityView(hoq) {
  const compBox = document.getElementById('hoq-competitor-cards');
  if (compBox) {
    compBox.innerHTML = (hoq.competitor_summary || []).map((c, idx) => `
      <div class="saas-card p-4 ${idx === 0 ? 'ring-2 ring-violet-500/40' : ''}">
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold ${idx === 0 ? 'text-violet-700 dark:text-violet-300' : 'saas-text'}">#${c.market_rank} ${escapeHtml(c.label)}</span>
          <span class="font-mono text-sm font-bold ${idx === 0 ? 'text-emerald-600 dark:text-emerald-400' : 'saas-text'}">${c.overall_market_index_pct}%</span>
        </div>
        <div class="w-full h-2 progress-track mt-2">
          <div class="h-full rounded-full ${idx === 0 ? 'bg-violet-600' : 'bg-slate-400 dark:bg-zinc-600'}" style="width:${c.overall_market_index_pct}%"></div>
        </div>
        <div class="mt-2 flex justify-between text-[11px] saas-muted">
          <span>VoC Score: <strong class="saas-text">${c.voc_rating_out_of_5}/5</strong></span>
          <span>Features: <strong class="saas-text">${c.feature_coverage_pct}%</strong></span>
        </div>
      </div>
    `).join('');
  }

  const tbl = document.getElementById('hoq-matrix-container');
  if (!tbl) return;
  const hows = hoq.hows || [];

  const thead = `
    <thead>
      <tr>
        <th>VoC</th>
        <th>Role</th>
        <th>Customer Need (WHAT)</th>
        <th class="text-center">Rating</th>
        ${hows.map((h) => `<th class="text-center" title="${escapeHtml(h.metric_name)}">${escapeHtml(h.how_id)}<br><span class="text-[9px] text-violet-700 dark:text-violet-300 normal-case">${escapeHtml(h.short_name)}</span></th>`).join('')}
        <th class="text-center">Our IMS</th>
        <th class="text-center">ERPNext</th>
        <th class="text-center">Odoo</th>
        <th class="text-center">Zoho</th>
      </tr>
    </thead>
  `;

  const symFor = (w) => {
    if (w === 9) return '<span class="status-pill pill-green" title="Strong (9)">● 9</span>';
    if (w === 3) return '<span class="status-pill pill-blue" title="Moderate (3)">○ 3</span>';
    if (w === 1) return '<span class="status-pill pill-amber" title="Weak (1)">△ 1</span>';
    return '<span class="saas-muted">·</span>';
  };

  const rowsHtml = (hoq.whats_rows || []).map((row) => `
    <tr>
      <td class="font-mono text-xs font-semibold text-violet-700 dark:text-violet-300 whitespace-nowrap">${escapeHtml(row.voc_id)}</td>
      <td class="text-xs saas-muted whitespace-nowrap">${escapeHtml(row.role_code)}</td>
      <td class="text-xs font-medium saas-text min-w-[210px]">${escapeHtml(row.customer_need)}</td>
      <td class="text-center font-bold saas-text">${row.importance}</td>
      ${hows.map((h) => `<td class="text-center text-xs">${symFor(row.relationships[h.how_id] || 0)}</td>`).join('')}
      <td class="text-center font-bold text-emerald-700 dark:text-emerald-400">${row.benchmarks.Our_IMS_v2}</td>
      <td class="text-center saas-body">${row.benchmarks.ERPNext}</td>
      <td class="text-center saas-body">${row.benchmarks.Odoo_Inventory}</td>
      <td class="text-center saas-body">${row.benchmarks.Zoho_Inventory}</td>
    </tr>
  `).join('');

  const footerRows = `
    <tr>
      <td colspan="4" class="font-bold text-violet-700 dark:text-violet-300 text-right">ABSOLUTE IMPORTANCE = Σ(Rating × Weight)</td>
      ${hows.map((h) => `<td class="text-center font-mono font-bold saas-text">${h.absolute_importance}</td>`).join('')}
      <td colspan="4" class="text-center text-xs font-semibold text-emerald-700 dark:text-emerald-400">Ratings-Driven</td>
    </tr>
    <tr>
      <td colspan="4" class="font-semibold saas-muted text-right">RELATIVE WEIGHT (%)</td>
      ${hows.map((h) => `<td class="text-center font-mono font-semibold text-emerald-700 dark:text-emerald-400">${h.relative_importance_pct}%</td>`).join('')}
      <td colspan="4" class="text-center text-xs saas-muted">100.0%</td>
    </tr>
    <tr>
      <td colspan="4" class="font-bold text-amber-700 dark:text-amber-300 text-right">ENGINEERING PRIORITY RANK</td>
      ${hows.map((h) => `<td class="text-center font-bold text-amber-700 dark:text-amber-300">#${h.priority_rank}</td>`).join('')}
      <td colspan="4" class="text-center text-xs font-semibold text-violet-700 dark:text-violet-300">Priority Ranked</td>
    </tr>
  `;

  tbl.innerHTML = `<table class="enterprise-table">${thead}<tbody>${rowsHtml}${footerRows}</tbody></table>`;
}
