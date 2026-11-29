# Experiment Results — Witness

> **Reporting Policy:** Real human volunteer results (`Production`) and synthetic pipeline calibration runs (`Development` — `SIMULATED`) are kept in strictly separate sections and are never combined into a single chart or statistic.

---

## 1. REAL USERS (`Production` Environment)

- **Status:** **FROZEN (`29 Nov 2026`) — Honest Verdict: Inconclusive (Retain `control`)**
- **Window:** Launched `2026-11-28 18:29:13 IST` (`2026-11-28T12:59:13Z`) → Exported post-freeze `2026-11-29 18:05 IST` (`2026-11-29T12:35:06Z`)
- **Live URL:** https://witness-toggle-wars.vercel.app/ (QR: [recruitment-qr.png](./recruitment-qr.png))
- **Demo Video (YouTube Unlisted, `0:52`):** https://youtu.be/ANAiP88Fszw?si=BbQnvO1Uny0EcDKd (Drive mirror: https://drive.google.com/file/d/1EHeyORXPdRidk7T1vb-l58Ig-MKD8cUP/view?usp=drivesdk · Narrated repo cut: [demo/witness-demo.mp4](./demo/witness-demo.mp4))
- **Pre-registration tag:** `prereg-v1` (commit `7e4e11379d4495c9093993016beb4ce43868da94`, pushed `2026-11-26 20:31 IST` before Production experiments started)
- **Production Experiments (Flagsmith Project `56540`):**
  - Primary (`feedback_style`): **`1672`** (`witness_feedback_style_prod`, `status: running`, `started_at: 2026-11-28T12:59:13.899946Z`)
  - A/A Canary (`aa_canary`): **`1673`** (`witness_aa_canary_prod`, `status: running`, `started_at: 2026-11-28T12:59:15.149526Z`)
  - Warehouse (`12937`): **`26`** total events received across **`5`** unique event types (`$flag_exposure` + session events; `last_event_received_at: 2026-11-29T10:16:14.796000+00:00`).
- **2-Browser Live Production Smoke Test (`2026-11-28 18:31 IST`):** **PASS** — Verified both `counterexample` and `control` arms in isolated headless Chrome incognito sessions on `https://witness-toggle-wars.vercel.app/` (`in_experiment: true`, no fallback-to-control, `0` CSP errors, `0` pre-consent calls, `$flag_exposure` + events returned HTTP `202 Accepted`).

| Arm (`feedback_style`) | Triggered Exposures | `core_set_completed` | `challenge1_solved` | `transfer_solved` (Guardrail) | `gave_up` | `feedback_render_error` |
| ---------------------- | ------------------- | -------------------- | ------------------- | ----------------------------- | --------- | ----------------------- |
| `control`              | **1**               | **1** (`100%`)       | **1** (`100%`)      | **1** (`100%`)                | **0**     | **0**                   |
| `counterexample`       | **4**               | **4** (`100%`)       | **4** (`100%`)      | **4** (`100%`)                | **0**     | **0**                   |

- **Flagsmith Bayesian Engine Summary ([results-1672-2026-11-29T12-34-49-714Z.json](./evidence/prod/results-1672-2026-11-29T12-34-49-714Z.json)):** Built-in `inference.counterexample = null` (`N = 5` is below Flagsmith Cloud's minimum sample threshold for posterior inference).
- **A/A Canary (`aa_canary` — `1673`, [results-1673-2026-11-29T12-35-06-369Z.json](./evidence/prod/results-1673-2026-11-29T12-35-06-369Z.json)):** `control`: `4` exposures / `4` conversions (`100%`) vs `aa_b`: `1` exposure / `1` conversion (`100%`); `srm_chi2 = 1.8`, `srm_p_value = 0.179712`, `srm_alert = false`, `prob_b_beats_a = 0.2849`, **`verdict = "inconclusive"`**.
- **Independent Check (`analysis/verify.py`, 200k Beta(1,1)-Binomial MC):**
  - `core_set_completed`: `srm_chi2 = 1.8`, `srm_p_value = 0.179712`, `srm_alert = false`, `prob_b_beats_a = 0.7142`, `rel_lift_median = +0.1941`, `rel_lift_ci95 = [-0.3844, +4.3524]`, **`verdict = "inconclusive"`**.
  - `transfer_solved` guardrail: `1/1` (`control`) vs `4/4` (`counterexample`), `prob_b_beats_a = 0.7142`, `verdict = "inconclusive"` (no guardrail regression observed).
  - `feedback_render_error`: `0` errors in both arms.
- **Pre-Registered Verdict:** **`Inconclusive — retain control`**. Under `PREREGISTRATION.md` Section 4, shipping `counterexample` requires `P(B > A) >= 95%` (`71.42% < 95%`). With `N = 5` triggered Production sessions (`1` control / `4` counterexample), the `95%` credible interval `[-38.4%, +435.2%]` spans both negative and positive lifts, so the experiment stays on `control` with zero post-hoc rule bending.

---

## 2. Interim health checks — not for decisions

> Updated by `node ops/monitor.mjs --env prod --experiment-id 1672 --aa-id 1673 --apply` before Sunday `14:00 IST`. Reports arm counts, SRM check, and `aa_canary` status only — **no treatment lift or win probability** until the Sunday `14:00 IST` freeze.

| Timestamp (IST)        | `control` exposures | `counterexample` exposures | SRM $p$-value | SRM Alert | `aa_canary` status |
| ---------------------- | ------------------- | -------------------------- | ------------- | --------- | ------------------ |
| 28 Nov 2026, 18:32 IST | 1                   | 3                          | 0.317311      | OK        | inconclusive       |
| 29 Nov 2026, 18:05 IST | 1                   | 4                          | 0.179712      | OK        | inconclusive       |

---

## 3. SIMULATED PIPELINE CALIBRATION (`Development` Environment — `SIMULATED`)

> All values below come from synthetic browser bots (`sim/simulate.ts`) and are **not behavioral evidence**.

- **Local Pipeline Dry Verification (`--mock-local --delta 0 --seed 1 --n 6`):**
  - 6 headless Chrome sessions reconciled cleanly: `3` `control` / `3` `counterexample` (`srm_chi2 = 0.0`, `srm_p_value = 1.0`, `verdict = inconclusive`).
- **Live Flagsmith Development Calibration Runs ($\delta \in \{0, +0.3, -0.2\}$, $N = 100$ per scenario, `300` total Chrome sessions against `1429` & `1430`):**
  - **Warehouse & Exact Reconciliation:** Flagsmith Dev warehouse (`12936`) received **`1,307`** events across **`6`** unique event types (`$flag_exposure` + 5 metrics). Cumulative export ([results-1429-2026-11-27T13-29-18-255Z.json](./evidence/dev/results-1429-2026-11-27T13-29-18-255Z.json)) recorded **`152`** `control` (`49` `core_set_completed`) vs **`148`** `counterexample` (`51` `core_set_completed`), `srm_chi2 = 0.0533`, `srm_p_value = 0.817361`, `srm_alert = false`, **`reconciliation = { matched_exactly: true, control_delta: 0, counterexample_delta: 0 }`**.
  - **Scenario $\delta = 0$ (`seed=1, n=100`):** `57` `control` (`17` conv) vs `43` `counterexample` (`18` conv), `srm_p_value = 0.161513`, `verdict = inconclusive`.
  - **Scenario $\delta = +0.3$ (`seed=2, n=100`):** `50` `control` (`13` conv, `26.0%`) vs `50` `counterexample` (`19` conv, `38.0%`), `srm_p_value = 1.0`, `prob_b_beats_a = 0.8981`, `rel_lift_median = +0.4357`.
  - **Scenario $\delta = -0.2$ (`seed=3, n=100`):** `45` `control` (`19` conv, `42.2%`) vs `55` `counterexample` (`14` conv, `25.5%`), `srm_p_value = 0.317311`, `prob_b_beats_a = 0.0392`, `verdict = losing`.
  - **Guardrails & Dev A/A Canary (`1430`):** `transfer_solved` remained neutral (`104/152` vs `101/148`, `rel_lift_median = -0.0024`, `verdict = inconclusive`); `feedback_render_error = 0` in both arms; Dev `aa_canary` (`1430`) stayed balanced (`155` vs `145`, `srm_p_value = 0.563703`, `verdict = inconclusive`).
