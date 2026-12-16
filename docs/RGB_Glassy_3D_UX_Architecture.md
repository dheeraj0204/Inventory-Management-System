# 3D RGB Glassy UX & Dual-Portal Frontend Architecture

## Three-Stage Progressive User Journey
1. **Stage 1 (`#screen-intro`)**: Animated RGB iridescent frosted-glass starting intro featuring a 3D rotating prismatic cube wireframe canvas (`scene3d.js`), live subsystem readiness loader, and 1-click transition.
2. **Stage 2 (`#screen-auth`)**: Dedicated 10-role authentication & registration portal with filterable 1-click `⚡ Use (Autofill)` and `🚀 Instant Login` launchers.
3. **Stage 3A / 3B (`#screen-user-portal` & `#screen-vendor-portal`)**:
   - Strict workspace separation so operational modules and vendor supply feeds never look mixed or cluttered.
   - Sticky desktop sidebars, 3D tilt KPI cards with eased rolling counters, single-line `.status-pill` capsules, and ergonomic `Esc` / `/` keyboard shortcuts.
