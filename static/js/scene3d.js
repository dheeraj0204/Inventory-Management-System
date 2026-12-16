/* ==========================================================================
   3D RGB Prismatic Canvas Engine, 3D Tilt Physics & Rolling Counters
   ========================================================================== */

window.IMS3D = (function () {
  let mode = 'intro'; // 'intro', 'auth', 'portal'

  function initBackgroundCanvas() {
    const canvas = document.getElementById('bg-3d-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w = (canvas.width = window.innerWidth);
    let h = (canvas.height = window.innerHeight);

    let mouseX = w / 2;
    let mouseY = h / 2;
    window.addEventListener('resize', () => {
      w = canvas.width = window.innerWidth;
      h = canvas.height = window.innerHeight;
    });
    window.addEventListener('mousemove', (e) => {
      mouseX = e.clientX;
      mouseY = e.clientY;
    });

    // 3D Depth Nodes
    const nodes = Array.from({ length: 68 }, () => ({
      x: (Math.random() - 0.5) * 1600,
      y: (Math.random() - 0.5) * 1000,
      z: Math.random() * 900 + 80,
      hue: [190, 238, 280, 335, 160][Math.floor(Math.random() * 5)],
      r: Math.random() * 2.1 + 1.1,
    }));

    // 3D Isometric Cube Vertices for Intro/Auth Centerpiece
    const cubeVerts = [
      [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
      [-1, -1,  1], [1, -1,  1], [1, 1,  1], [-1, 1,  1],
    ];
    const cubeEdges = [
      [0,1],[1,2],[2,3],[3,0],
      [4,5],[5,6],[6,7],[7,4],
      [0,4],[1,5],[2,6],[3,7],
    ];

    let angleX = 0.4;
    let angleY = 0.6;

    function project3D(x, y, z, fov, cx, cy) {
      const scale = fov / (fov + z);
      return { x: cx + x * scale, y: cy + y * scale, scale };
    }

    function render(ts) {
      ctx.clearRect(0, 0, w, h);
      const cx = w / 2 + (mouseX - w / 2) * 0.035;
      const cy = h / 2 + (mouseY - h / 2) * 0.035;

      // 1. Update & Draw 3D Depth Starfield / Plexus
      const projected = [];
      const speedZ = mode === 'intro' ? 2.4 : (mode === 'auth' ? 1.3 : 0.65);

      for (const n of nodes) {
        n.z -= speedZ;
        if (n.z <= 25) {
          n.z = 950;
          n.x = (Math.random() - 0.5) * 1600;
          n.y = (Math.random() - 0.5) * 1000;
        }
        const p = project3D(n.x, n.y, n.z, 520, cx, cy);
        projected.push({ ...p, hue: n.hue, r: n.r, z: n.z });
      }

      const maxAlpha = mode === 'portal' ? 0.34 : 0.68;
      for (let i = 0; i < projected.length; i++) {
        const a = projected[i];
        const alpha = Math.min(maxAlpha, (1 - a.z / 980) * maxAlpha);
        ctx.beginPath();
        ctx.arc(a.x, a.y, Math.max(0.7, a.r * a.scale * 1.4), 0, Math.PI * 2);
        ctx.fillStyle = `hsla(${a.hue}, 92%, 66%, ${alpha})`;
        ctx.fill();

        for (let j = i + 1; j < projected.length; j++) {
          const b = projected[j];
          const dx = a.x - b.x;
          const dy = a.y - b.y;
          const dist = Math.hypot(dx, dy);
          if (dist < 130) {
            const lineA = (1 - dist / 130) * (mode === 'portal' ? 0.09 : 0.2);
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.strokeStyle = `hsla(${a.hue}, 88%, 65%, ${lineA})`;
            ctx.lineWidth = 0.8;
            ctx.stroke();
          }
        }
      }

      // 2. Draw 3D Rotating Prismatic RGB Cube Wireframe in Intro & Auth Modes
      if (mode !== 'portal') {
        angleY += 0.009;
        angleX += 0.0055;
        const size = mode === 'intro' ? Math.min(w, h) * 0.22 : Math.min(w, h) * 0.16;
        const cosY = Math.cos(angleY), sinY = Math.sin(angleY);
        const cosX = Math.cos(angleX), sinX = Math.sin(angleX);

        const pts = cubeVerts.map(([vx, vy, vz]) => {
          let x1 = vx * cosY - vz * sinY;
          let z1 = vx * sinY + vz * cosY;
          let y2 = vy * cosX - z1 * sinX;
          let z2 = vy * sinX + z1 * cosX;
          return project3D(x1 * size, y2 * size, z2 * size + 260, 540, w / 2, h / 2);
        });

        const hueShift = (ts * 0.04) % 360;
        cubeEdges.forEach(([i, j], idx) => {
          const p1 = pts[i], p2 = pts[j];
          const grad = ctx.createLinearGradient(p1.x, p1.y, p2.x, p2.y);
          grad.addColorStop(0, `hsla(${(hueShift + idx * 24) % 360}, 95%, 65%, 0.42)`);
          grad.addColorStop(1, `hsla(${(hueShift + idx * 24 + 90) % 360}, 95%, 62%, 0.42)`);
          ctx.beginPath();
          ctx.moveTo(p1.x, p1.y);
          ctx.lineTo(p2.x, p2.y);
          ctx.strokeStyle = grad;
          ctx.lineWidth = 1.8;
          ctx.stroke();
        });
      }

      requestAnimationFrame(render);
    }
    requestAnimationFrame(render);
  }

  function setSceneMode(newMode) {
    mode = newMode;
  }

  function attach3DTilt(root = document) {
    root.querySelectorAll('.tilt-card-3d').forEach((card) => {
      if (card.dataset.tiltBound) return;
      card.dataset.tiltBound = '1';
      card.addEventListener('mousemove', (e) => {
        const rect = card.getBoundingClientRect();
        const x = (e.clientX - rect.left) / rect.width - 0.5;
        const y = (e.clientY - rect.top) / rect.height - 0.5;
        card.style.transform = `perspective(900px) rotateX(${(-y * 7).toFixed(2)}deg) rotateY(${(x * 7).toFixed(2)}deg) translateY(-2px)`;
      });
      card.addEventListener('mouseleave', () => {
        card.style.transform = 'perspective(900px) rotateX(0deg) rotateY(0deg) translateY(0px)';
      });
    });
  }

  function rollNumber(elementId, targetValue, opts = {}) {
    const el = document.getElementById(elementId);
    if (!el) return;
    const duration = opts.duration || 950;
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

  return { initBackgroundCanvas, setSceneMode, attach3DTilt, rollNumber };
})();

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
    ? 'w-2.5 h-2.5 rounded-full bg-rose-400 shadow shadow-rose-400'
    : 'w-2.5 h-2.5 rounded-full bg-emerald-400 shadow shadow-emerald-400';
  box.className = `fixed bottom-5 right-5 z-[90] px-4 py-3 rounded-xl glass-surface border ${
    kind === 'error' ? 'border-rose-500/50 text-rose-200' : 'border-emerald-500/40 text-emerald-200'
  } flex items-center gap-2.5 text-xs font-semibold transition-all duration-300 translate-y-0 opacity-100`;
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => {
    box.classList.add('translate-y-16', 'opacity-0');
  }, 2300);
};
