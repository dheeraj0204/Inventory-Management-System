/* ==========================================================================
   TQM, 10-Role Voice of Customer (24 VoCs) & QFD House of Quality Hub
   ========================================================================== */

let qfdVocCache = null;
let qfdHoqCache = null;
let activeVocRole = 'All';

window.switchTQMSubtab = function (sub) {
  ['ctq', 'fmea', 'voc', 'hoq'].forEach((k) => {
    const el = document.getElementById(`tqm-sub-${k}`);
    const btn = document.getElementById(`tqm-subbtn-${k}`);
    if (k === sub) {
      el?.classList.remove('hidden');
      if (btn) btn.className = 'px-3.5 py-2 rounded-xl text-xs font-bold btn-rgb text-white';
    } else {
      el?.classList.add('hidden');
      if (btn) btn.className = 'px-3.5 py-2 rounded-xl text-xs font-semibold btn-glass';
    }
  });
};

window.loadTQMAndQFDHub = async function () {
  try {
    const [tqmRes, defRes, fmeaRes, pdcaRes, vocRes, hoqRes] = await Promise.all([
      fetch('/api/tqm/summary'),
      fetch('/api/tqm/defects'),
      fetch('/api/tqm/fmea'),
      fetch('/api/tqm/pdca'),
      fetch('/api/qfd/stakeholders-voc'),
      fetch('/api/qfd/house-of-quality'),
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
      qfdHoqCache = hoq;
      renderHouseOfQualityView(hoq);
    }
    IMS3D.attach3DTilt();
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
      <div class="tilt-card-3d p-4 border ${ok ? 'border-emerald-500/35' : 'border-amber-500/45'}">
        <div class="flex items-center justify-between">
          <span class="font-mono text-[11px] font-bold text-cyan-300">${escapeHtml(m.ctq_id)}</span>
          <span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold ${ok ? 'bg-emerald-500/20 text-emerald-300' : 'bg-amber-500/20 text-amber-300'}">${escapeHtml(m.status)}</span>
        </div>
        <div class="text-xs font-bold text-white mt-1.5">${escapeHtml(m.characteristic)}</div>
        <div class="text-xl font-extrabold ${ok ? 'text-emerald-400' : 'text-amber-300'} mt-1">${escapeHtml(m.actual)}</div>
        <div class="text-[11px] text-slate-400 mt-1">Target: ${escapeHtml(m.target)}</div>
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
            <span class="text-[10px] font-mono font-bold text-cyan-300 mb-1">${cum}%</span>
            <div class="w-full max-w-[44px] rounded-t-lg bg-gradient-to-t from-indigo-600 via-purple-500 to-cyan-400 shadow-lg" style="height:${hPct}%"></div>
            <span class="text-[10px] text-slate-300 font-semibold mt-1.5 truncate w-full text-center" title="${escapeHtml(cat)}">${escapeHtml(cat.split(' ')[0])}</span>
            <span class="text-[10px] font-mono text-slate-500">${pareto.counts[i]}</span>
          </div>
        `;
      }).join('')}
    </div>
  `;
  if (note) {
    note.innerHTML = `<strong class="text-cyan-300">Pareto 80/20 Vital Few:</strong> <span class="text-white font-semibold">${escapeHtml((pareto.vital_few || []).join(', '))}</span> account for ~80% of cumulative quality non-conformances (${pareto.total_defects} occurrences).`;
  }
}

function renderDefectChecksheet(defects) {
  const box = document.getElementById('tqm-defects-list');
  if (!box) return;
  box.innerHTML = defects.map((d) => `
    <div class="p-3 rounded-xl bg-slate-900/80 border border-slate-800 flex items-start justify-between gap-2 text-xs">
      <div>
        <div class="flex items-center gap-2 flex-wrap">
          <span class="font-mono font-bold text-cyan-300">${escapeHtml(d.defect_code)}</span>
          <span class="font-bold text-white">${escapeHtml(d.category)}</span>
          <span class="px-1.5 py-0.5 rounded text-[10px] font-bold bg-slate-800 text-amber-300">${escapeHtml(d.severity)} (${d.occurrence_count}x)</span>
          <span class="px-1.5 py-0.5 rounded text-[10px] font-bold ${d.status === 'Resolved' ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'}">${escapeHtml(d.status)}</span>
        </div>
        <div class="text-slate-300 mt-1">${escapeHtml(d.description)}</div>
        ${d.corrective_action ? `<div class="text-[11px] text-emerald-400 mt-1">Poka-Yoke: ${escapeHtml(d.corrective_action)}</div>` : ''}
      </div>
      ${d.status !== 'Resolved' ? `<button onclick="resolveDefectItem('${d.defect_code}')" class="px-2 py-1 rounded-lg text-[10px] font-bold btn-glass text-emerald-300 whitespace-nowrap">✔ Resolve</button>` : ''}
    </div>
  `).join('');
}

window.resolveDefectItem = async function (code) {
  const res = await fetch(`/api/tqm/defects/${code}/resolve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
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
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!data.success) {
    notifyToast(data.message || 'Could not log defect', 'error');
    return;
  }
  notifyToast(`Defect ${data.defect.defect_code} logged to Checksheet!`);
  closeModalById('modal-log-defect');
  window.loadTQMAndQFDHub();
};

function renderFMEAMatrix(items) {
  const tbody = document.getElementById('tqm-fmea-tbody');
  if (!tbody) return;
  tbody.innerHTML = items.map((i) => `
    <tr>
      <td class="font-semibold text-white">${escapeHtml(i.process_step)}</td>
      <td class="font-bold text-cyan-300">${escapeHtml(i.failure_mode)}</td>
      <td class="text-xs text-slate-300">${escapeHtml(i.failure_effect)}</td>
      <td class="text-xs text-emerald-300">${escapeHtml(i.existing_controls)}</td>
      <td class="text-center font-bold">${i.severity}</td>
      <td class="text-center font-bold">${i.occurrence}</td>
      <td class="text-center font-bold">${i.detection}</td>
      <td class="text-center font-extrabold text-amber-300 text-sm">${i.rpn}</td>
      <td class="text-xs text-slate-300">${escapeHtml(i.recommended_action)}</td>
    </tr>
  `).join('');
}

function renderPDCACards(items) {
  const box = document.getElementById('tqm-pdca-grid');
  if (!box) return;
  box.innerHTML = items.map((p) => `
    <div class="tilt-card-3d p-4 space-y-1.5">
      <div class="flex items-center justify-between">
        <span class="px-2 py-0.5 rounded text-[10px] font-extrabold bg-indigo-500/25 text-cyan-300">STAGE: ${escapeHtml(p.stage)}</span>
        <span class="text-[10px] font-semibold text-emerald-300">${escapeHtml(p.status)}</span>
      </div>
      <div class="text-xs font-bold text-white">${escapeHtml(p.title)}</div>
      <div class="text-[11px] text-slate-400">${escapeHtml(p.problem_statement)}</div>
      <div class="text-[10px] text-slate-500 pt-1 border-t border-slate-800">Owner: ${escapeHtml(p.owner)}</div>
    </div>
  `).join('');
}

function renderVoCFilterChips(roles) {
  const bar = document.getElementById('voc-role-chips');
  if (!bar) return;
  const allChip = `<button onclick="selectVoCRole('All')" class="px-3 py-1.5 rounded-lg text-xs font-bold ${activeVocRole === 'All' ? 'btn-rgb text-white' : 'btn-glass'}">All 10 Roles (24 VoCs)</button>`;
  const roleChips = roles.map((r) => `
    <button onclick="selectVoCRole('${r.code}')" class="px-3 py-1.5 rounded-lg text-xs font-semibold ${activeVocRole === r.code ? 'btn-rgb text-white' : 'btn-glass'}">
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
    <div class="tilt-card-3d p-4 space-y-2">
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-2">
          <span class="px-2 py-0.5 rounded font-mono text-[11px] font-extrabold bg-indigo-500/25 text-cyan-300">${escapeHtml(v.voc_id)}</span>
          <span class="text-xs font-bold text-white">${escapeHtml(v.role_display)}</span>
        </div>
        <span class="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-emerald-500/25 text-emerald-300 border border-emerald-500/40">Rating: ${v.importance}/5 ★</span>
      </div>
      <div class="text-xs italic text-slate-300 bg-slate-950/60 p-2.5 rounded-lg border border-slate-800/80">"${escapeHtml(v.verbatim_quote)}"</div>
      <div class="text-xs"><strong class="text-cyan-300">WHAT (Need):</strong> <span class="text-slate-200">${escapeHtml(v.customer_need)}</span></div>
      <div class="text-xs"><strong class="text-emerald-300">HOW (Implemented):</strong> <span class="text-slate-200">${escapeHtml(v.implemented_feature)}</span></div>
      <div class="text-[11px] text-slate-400"><strong class="text-amber-300">CTQ & Poka-Yoke:</strong> ${escapeHtml(v.ctq_metric)} • ${escapeHtml(v.poka_yoke_control)}</div>
    </div>
  `).join('');
  IMS3D.attach3DTilt(grid);
}

function renderHouseOfQualityView(hoq) {
  // 1. Competitor Leaderboard Cards
  const compBox = document.getElementById('hoq-competitor-cards');
  if (compBox) {
    compBox.innerHTML = (hoq.competitor_summary || []).map((c, idx) => `
      <div class="tilt-card-3d p-4 border ${idx === 0 ? 'border-emerald-400/60' : 'border-slate-800'}">
        <div class="flex items-center justify-between">
          <span class="text-xs font-extrabold ${idx === 0 ? 'text-emerald-300' : 'text-slate-200'}">#${c.market_rank} ${escapeHtml(c.label)}</span>
          <span class="font-mono text-sm font-extrabold ${idx === 0 ? 'text-emerald-400' : 'text-cyan-300'}">${c.overall_market_index_pct}%</span>
        </div>
        <div class="w-full h-2 rounded-full bg-slate-900 mt-2 overflow-hidden">
          <div class="h-full rounded-full ${idx === 0 ? 'bg-gradient-to-r from-emerald-400 to-cyan-400' : 'bg-indigo-500/70'}" style="width:${c.overall_market_index_pct}%"></div>
        </div>
        <div class="mt-2 flex justify-between text-[11px] text-slate-400">
          <span>VoC Score: <strong class="text-white">${c.voc_rating_out_of_5}/5</strong></span>
          <span>Features: <strong class="text-white">${c.feature_coverage_pct}%</strong></span>
        </div>
      </div>
    `).join('');
  }

  // 2. Full 24 x 12 House of Quality Matrix Table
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
        ${hows.map((h) => `<th class="text-center" title="${escapeHtml(h.metric_name)}">${escapeHtml(h.how_id)}<br><span class="text-[9px] text-cyan-300 normal-case">${escapeHtml(h.short_name)}</span></th>`).join('')}
        <th class="text-center">Our IMS</th>
        <th class="text-center">ERPNext</th>
        <th class="text-center">Odoo</th>
        <th class="text-center">Zoho</th>
      </tr>
    </thead>
  `;

  const symFor = (w) => {
    if (w === 9) return '<span class="status-pill px-1.5 py-0.5 rounded bg-emerald-500/30 text-emerald-200 font-extrabold" title="Strong (9)">● 9</span>';
    if (w === 3) return '<span class="status-pill px-1.5 py-0.5 rounded bg-cyan-500/25 text-cyan-200 font-bold" title="Moderate (3)">○ 3</span>';
    if (w === 1) return '<span class="status-pill px-1.5 py-0.5 rounded bg-amber-500/25 text-amber-200 font-semibold" title="Weak (1)">△ 1</span>';
    return '<span class="text-slate-700">·</span>';
  };

  const rowsHtml = (hoq.whats_rows || []).map((row) => `
    <tr>
      <td class="font-mono text-xs font-bold text-cyan-300 whitespace-nowrap">${escapeHtml(row.voc_id)}</td>
      <td class="text-xs text-slate-300 whitespace-nowrap">${escapeHtml(row.role_code)}</td>
      <td class="text-xs font-medium text-white min-w-[210px]">${escapeHtml(row.customer_need)}</td>
      <td class="text-center font-extrabold text-indigo-200 bg-indigo-950/50">${row.importance}</td>
      ${hows.map((h) => `<td class="text-center text-xs">${symFor(row.relationships[h.how_id] || 0)}</td>`).join('')}
      <td class="text-center font-extrabold text-emerald-400">${row.benchmarks.Our_IMS_v2}</td>
      <td class="text-center text-slate-300">${row.benchmarks.ERPNext}</td>
      <td class="text-center text-slate-300">${row.benchmarks.Odoo_Inventory}</td>
      <td class="text-center text-slate-300">${row.benchmarks.Zoho_Inventory}</td>
    </tr>
  `).join('');

  const footerRows = `
    <tr class="bg-indigo-950/70">
      <td colspan="4" class="font-extrabold text-cyan-300 text-right">ABSOLUTE IMPORTANCE = Σ(Rating × Weight)</td>
      ${hows.map((h) => `<td class="text-center font-mono font-extrabold text-white">${h.absolute_importance}</td>`).join('')}
      <td colspan="4" class="text-center text-xs font-bold text-emerald-300">Ratings-Driven Priority</td>
    </tr>
    <tr class="bg-slate-950/90">
      <td colspan="4" class="font-bold text-slate-300 text-right">RELATIVE WEIGHT (%)</td>
      ${hows.map((h) => `<td class="text-center font-mono font-bold text-emerald-400">${h.relative_importance_pct}%</td>`).join('')}
      <td colspan="4" class="text-center text-xs text-slate-400">100.0% Total</td>
    </tr>
    <tr class="bg-slate-900">
      <td colspan="4" class="font-extrabold text-amber-300 text-right">ENGINEERING PRIORITY RANK</td>
      ${hows.map((h) => `<td class="text-center font-extrabold text-amber-300">#${h.priority_rank}</td>`).join('')}
      <td colspan="4" class="text-center text-xs font-bold text-cyan-300">Top Focus Ranked</td>
    </tr>
  `;

  tbl.innerHTML = `<table class="enterprise-table">${thead}<tbody>${rowsHtml}${footerRows}</tbody></table>`;
}
