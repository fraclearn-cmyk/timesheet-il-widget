# Fixed-Width Workday Timeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace horizontally scrollable activity timelines with one fixed-width line where activity is green, inactivity is gray, the base range is eight hours, and overtime is proportionally compressed.

**Architecture:** Keep the authoritative backend timeline bounds unchanged because they already provide an eight-hour minimum and extend through overtime. Convert detailed frontend layout from pixel-per-minute zoom to percentage positions, remove modal zoom state and controls, and retain accessible event markers and tooltips above the green/gray line. The dashboard uses the same server bounds and fixed-width color model.

**Tech Stack:** JavaScript CommonJS/AMD modules, CSS, Node test runner with JSDOM, Playwright, amoCRM widget packaging.

**Spec:** `docs/superpowers/specs/2026-10-25-fixed-width-workday-timeline-design.md`

## Global Constraints

- Timeline minimum duration remains eight hours; overtime must remain visible by proportional compression.
- Activity is green; time without confirmed activity is gray.
- No horizontal timeline scrollbar and no `1×`, `2×`, `4×` controls.
- The normal activity drawer remains `520px` wide and retains fullscreen, tooltip, focus and close behavior.
- No new runtime dependency.
- Release cache-busting version is `3.0.30`.

## Review Focus

- Overtime longer than eight hours must stay visible without overflow: covered in Task 1 percentage-layout tests.
- Overnight ranges must keep increasing percentage positions while time labels cross midnight: covered in Task 1 label test.
- Point events must remain keyboard-accessible without turning the timeline into vertical bars: covered in Task 1 render test.
- Removing zoom must not break modal focus trapping, updates or fullscreen: covered in Task 2 modal tests.
- Dashboard and drawer must render the same green/gray meaning: covered by Task 1 dashboard and timeline assertions.

---

### Task 1: Fixed-width green/gray timelines

**Files:**
- Modify: `frontend/tests/monitoring-timeline.test.js`
- Modify: `frontend/tests/monitoring-dashboard.test.js`
- Modify: `frontend/monitoring/timeline.js`
- Modify: `frontend/monitoring/styles.css`

**Interfaces:**
- Consumes: server `timeline_started_at`, `timeline_ended_at`, `intervals`, and dashboard `activity_segments`.
- Produces: `Timeline.layoutDay(day)` with percentage `left` and `width`, and `Timeline.render(root, day, { timezone })` with a full-width track.

- [x] **Step 1: Write RED tests for percentage layout and no overflow**

Add tests asserting an eight-hour range maps one hour to `12.5%`, a twelve-hour overtime range maps one hour to `8.333...%`, rendered tracks have `width: 100%`, confirmed intervals are green classes, and the gray track remains visible around them. Assert stylesheet text contains hidden horizontal overflow and no pixel hour-width variable.

- [x] **Step 2: Run focused tests and verify RED**

Run: `node --test frontend/tests/monitoring-timeline.test.js frontend/tests/monitoring-dashboard.test.js`

Expected: FAIL on pixel widths, zoom API and scrollable CSS.

- [x] **Step 3: Implement percentage positioning**

Change `layoutDay(day)` to return percentage item positions independent of zoom. Render five labels with percentage `left`, use a `100%` track, preserve grouping/tooltips, and style the track gray with confirmed activity green. Keep point events accessible and visually compact.

- [x] **Step 4: Run focused tests and verify GREEN**

Run the Step 2 command. Expected: all focused tests pass.

- [x] **Step 5: Mark Task 1 complete in this plan and `Plan.md`**

Record the RED reason, GREEN count, changed files, and what can already be checked.

### Task 2: Remove modal zoom without losing drawer behavior

**Files:**
- Modify: `frontend/tests/monitoring-timeline.test.js`
- Modify: `frontend/tests/monitoring.spec.js`
- Modify: `frontend/monitoring/activity-modal.js`
- Modify: `frontend/monitoring/styles.css`

**Interfaces:**
- Consumes: Task 1 `Timeline.render(root, day, { timezone })`.
- Produces: modal with header, totals, fixed-width timelines, fullscreen and close controls, without zoom state or buttons.

- [x] **Step 1: Write RED tests for absent zoom controls and preserved interaction**

Replace zoom-preservation assertions with assertions that no `[data-zoom]` or «Масштаб» text is rendered, updates reuse the drawer, fullscreen works, Escape closes, and focus returns to the selected employee.

- [x] **Step 2: Run Node and monitoring Playwright tests and verify RED**

Run: `node --test frontend/tests/monitoring-timeline.test.js` and `playwright test frontend/tests/monitoring.spec.js --workers=1 --reporter=line`.

Expected: FAIL because zoom controls still exist.

- [x] **Step 3: Remove zoom state, controls and listeners**

Delete modal zoom DOM/state/listeners, call Task 1 render without zoom, and remove obsolete modal-control CSS while retaining fullscreen and focus handling.

- [x] **Step 4: Run Task 2 tests and verify GREEN**

Run the Step 2 commands. Expected: Node and Playwright pass.

- [x] **Step 5: Mark Task 2 complete in this plan and `Plan.md`**

Record changed files and user-checkable behavior.

### Task 3: Release 3.0.30 and live verification

**Files:**
- Modify: `widget/manifest.json`
- Modify: `widget/script.js`
- Modify: `frontend/tests/widget-lifecycle.test.js`
- Modify: `test_widget_package.py`
- Modify: `validate_widget_zip.py`
- Modify: `docs/release-checklist.md`
- Modify: `Plan.md`

**Interfaces:**
- Consumes: Tasks 1-2 runtime behavior.
- Produces: validated `widget.zip` version `3.0.30` and live Edge evidence.

- [x] **Step 1: Write RED version tests**

Update package/lifecycle expectations to `3.0.30`, run them against `3.0.29`, and confirm the expected version failures.

- [x] **Step 2: Bump runtime version to 3.0.30 and verify GREEN**

Update manifest, all AMD dependency URLs and validator version, then rerun package and lifecycle tests.

- [x] **Step 3: Run the full release gate**

Run full backend, Node and Playwright suites, Alembic current/heads, `git diff --check`, build `widget.zip`, validate exact contents, and record file count, size and SHA-256.

- [x] **Step 4: Review the complete diff**

Check percentage math, overnight/overtime labels, color semantics, tooltip accessibility, role isolation and package contents. Fix every Critical/Important issue through RED→GREEN.

- [ ] **Step 5: Upload and verify in Edge**

Upload `widget.zip` to the private integration. Verify admin and manager fixed-width eight-hour-minimum/overtime scales, no horizontal scrollbar or zoom controls, employee self-only behavior, drawer width `520px`, and local/public health `200`.

- [ ] **Step 6: Finish documentation, commit and push**

Mark completed tasks in this plan and `Plan.md`, list files and user-checkable steps, commit the release and push `main`.

Commit: `release: publish widget 3.0.30`
