# AGENTS.md — Persistent Rules for AI Coding Agents

> **Project:** Bangla Input Platform  
> **Master Source of Truth:** `ROADMAP.md`  
> **Operating Environment:** Windows (x64) with pwsh

This file defines non-negotiable operational rules for all AI coding agents working on this codebase.

---

## 1. Scope Control & Roadmap Governance

1. **One Milestone at a Time:** Work ONLY on the currently approved milestone (e.g. `M0`). Do not start or implement future milestones (`M0.1`, `M1`, etc.) until the current milestone is verified and its completion report is approved.
2. **Never Speculate or Anticipate:** Do not create detailed implementation files for future milestones in advance. Each milestone instruction file must be created immediately before that milestone, informed by real evidence from prior work.
3. **No Decorative Placeholders:** Do not introduce mock or decorative components that pretend to be functional. All state, events, and UI interactions must connect to real code in the core engine.
4. **Preserve Existing Files:** Never delete or overwrite working code, user-created files, or master planning documents without clear technical justification and developer consent.

---

## 2. Evidence-Based Development & Reporting

1. **Strict Truth in Status:** Never claim a tool, test, build, or platform works unless you have executed the command and verified the actual output.
2. **Explicit Verification States:**
   - `Not started`
   - `In progress`
   - `Blocked`
   - `Implemented — not verified`
   - `Verified` (Only when executable evidence exists)
   - `Deferred`
   - `Out of scope`
3. **Honest Platform Support:**
   - **Windows host verification:** Desktop sandbox (`bornomala-desktop`) builds/checks and native Windows TSF COM (`bornomala_tsf.dll`) host tests must be reported separately with exact verification scope; historical M7 COM tests do not replace post-change live host COM re-testing.
   - **WSL2/WSLg Linux verification:** Tested WSL2/WSLg (`XWayland`, `--disable waylandim`) results cover only that environment and must not be generalized to native Linux desktop sessions, native Wayland (`waylandim`), untested toolkits, or other distributions.
   - **Native Linux desktop verification:** Native X11 and native Wayland desktop sessions require direct execution on those environments before claiming support.
   - **Hosted GitHub Actions verification:** Authoring a workflow (e.g. `.github/workflows/ci.yml`) or creating a triggered run is NOT verification of hosted CI; report hosted CI as unverified or blocked unless actual runner jobs started and passed.
   - **macOS verification:** macOS remains unverified/deferred until built and executed end-to-end on real macOS hardware.

---

## 3. Architecture Boundaries & Dependencies

1. **Shared Rust Core:** Reusable input and language logic resides in the Rust core (`crates/bornomala-core`), decoupled from any specific GUI or OS adapter.
2. **Separation of Concerns:** Keep platform adapters thin and engine interfaces clean.
3. **No Unjustified Dependencies:** Do not add external crates or npm packages without explaining the technical rationale.
4. **Offline & Privacy by Default:** Never introduce mandatory cloud dependencies, network calls for standard typing, or background keystroke logging.

---

## 4. Testing & Checkpoint Integrity

1. **Every Milestone Keeps the App Runnable:** A milestone is only complete if the sandbox application compiles, launches, and can be interactively checked.
2. **Automated Baseline:** Every milestone must include automated tests that run locally via reproducible commands and can run in CI.
3. **Regression Discipline:** All previous tests must continue to pass before declaring a milestone complete.
4. **Completion Report:** Every milestone must conclude with the standard completion report documenting files changed, architectural decisions, exact commands, test results, manual verification, known issues, acceptance criteria evidence, and next steps.

---

## 5. Windows project storage

1. Run local BornoMala work from the active checkout on the project drive (currently `E:`). Put generated builds, dependency caches, datasets, model exports, and temporary experiment files on that drive.
2. Keep untracked M10 outputs under `.m10-local/` in the project-drive checkout. Keep reproducibility scripts and approved aggregate evidence in their tracked locations.
3. If the project-drive checkout is inaccessible or read-only, stop the affected local build or experiment and report the access issue. Resume when the project-drive checkout is writable.
