# WeMakeDevs Submission — Witness (`Track 01: Test Something Real`)

Copy-paste ready answers mapped 1-to-1 to `https://www.wemakedevs.org/hackathons/flagsmith/submit`.

---

## Part 1 of 3 — Project Basics

### 1. Project title (required)

```text
Witness: A Pre-Registered Flagsmith Experiment on Counterexample Feedback
```

### 2. Which tracks are you entering? (required)

- `[x]` **Track 1 — Test Something Real**

### 3. Demo video (required — under 3 minutes, on YouTube or Loom, public or unlisted)

- Upload `demo/witness-demo.mp4` (`01:49.30`, `2.57 MB`, voiced + captioned) to **Loom** or **YouTube (Unlisted)** and paste that URL.
- **Public Google Drive backup (`0:53`, HTTP `200`, Anyone with the link):** `https://drive.google.com/file/d/1EHeyORXPdRidk7T1vb-l58Ig-MKD8cUP/view?usp=drivesdk`
- **GitHub repo narrated MP4 (`01:49.30`, `2.57 MB`):** `https://github.com/shashank814331/witness-toggle-wars/blob/feat/depth-and-reliability/demo/witness-demo.mp4`

### 4. GitHub repository (required — public, README with setup & Flagsmith usage)

```text
https://github.com/shashank814331/witness-toggle-wars
```

_(Pre-registration tag `prereg-v1` @ `7e4e113`; post-freeze results, exports, `analysis/verify.py`, and demo video are on `feat/depth-and-reliability`: `https://github.com/shashank814331/witness-toggle-wars/tree/feat/depth-and-reliability`.)_

### 5. Live demo or deployment

```text
https://witness-toggle-wars.vercel.app/
```

### 6. What did you build, and what problem does it solve? (required)

```text
Programming autograders and CI checks usually print pass counts only ("7 of 8 checks passed."). Computing-education research is divided on whether showing a concrete failing test case speeds up debugging (Becker 2016) or causes shallow overfitting that hurts unaided transfer (Denny et al. 2014; Santos & Becker 2024; Koedinger & Aleven 2007).

Witness turns that debate into a live, pre-registered Flagsmith Experimentation app built with static Vite + TypeScript (zero framework bloat, strict CSP on Vercel). Participants solve three regex debugging challenges: two core tasks (ISO Date + Semantic Version) where arm assignment activates ONLY on their first failed submission, followed by a third Hex Colour transfer checkpoint where everyone receives pass-count-only feedback so unaided transfer can be audited without leaking hints. Clicking "Practice Without Tracking" runs the full lab locally with zero network requests; opting in ("18+, no PII") generates an anonymous `wit_<uuid>` in localStorage and records clean triggered-exposure metrics.
```

### 7. Which parts of Flagsmith did you use? (required)

```text
- Flagsmith Multivariate Feature Flags + Experimentation (`feedback_style` with keyed variant `counterexample`, and A/A canary `aa_canary` with keyed variant `aa_b`).
- `@flagsmith/flagsmith` JS/TS SDK (`createFlagsmithInstance`, `enableEvents: true`, `preventFetch: true`, `cacheFlags: false`, `identify(vid)`, synchronous `getExperimentFlag()`, `trackEvent()`, `flushEvents()` with `keepalive: true` fetch and `FlagSource.SERVER` guard so offline/fallback sessions never emit fake exposures).
- Flagsmith Managed Data Warehouse (`warehouse_type: "flagsmith"`) tracking 5 case-sensitive metrics (`core_set_completed`, `challenge1_solved`, `gave_up`, `transfer_solved`, `feedback_render_error`) + `$flag_exposure`.
- `@flagsmith/cli` v2.0.0 (`feature create`, `feature variant add --key`, `api`) wrapped in idempotent Node ops scripts (`ops/provision.mjs`, `ops/monitor.mjs`, `ops/export.mjs`) with strict Development vs Production isolation (`Production` IDs 1672/1673, `Development` IDs 1429/1430).
```

---

## Part 2 of 3 — Track 1 Details

### 8. [Track 1] Test Something Real: Walk us through your experiment

```text
Hypothesis (pre-registered behind git tag `prereg-v1` at commit `7e4e113` 41 hours before Production launch):
Among consenting participants (`wit_<uuid>`) who fail at least one non-syntax submission on Core Challenge 1 or 2, displaying one concrete failing input (`counterexample`: "7 of 8 checks passed. `2026-1-29` should NOT match, but your pattern matched it.") vs count-only feedback (`control`: "7 of 8 checks passed.") increases `core_set_completed` by >=10% relative without lowering unaided `transfer_solved` on Challenge 3.

Variants, Traffic Split & Triggered Exposure:
- Flag `feedback_style` (Exp `1672` Prod / `1429` Dev): 50/50 split (`control` vs `counterexample`, variation key `counterexample`, 100% rollout of triggered users). Crucially, `getExperimentFlag('feedback_style')` is called ONLY at the first failed core attempt so first-try solvers never pollute the denominator.
- A/A Canary `aa_canary` (Exp `1673` Prod / `1430` Dev): 50/50 split (`control` vs `control_copy`, key `aa_b`), identical UI, evaluated right after consent to verify allocator health.

Metrics Tracked (exact case-sensitive events):
- Primary: `core_set_completed` (occurrence, up)
- Secondary: `challenge1_solved` (occurrence, up), `gave_up` (occurrence, down)
- Guardrails: `transfer_solved` on C3 (occurrence, not_decrease), `feedback_render_error` (count, not_increase)
All occurrence metrics are guarded once-per-identity in localStorage and flushed reliably on `pagehide`, `visibilitychange`, and Finish.

Results — Real Production vs Strictly Separated Development Calibration:
1. Production (`1672` & `1673`, frozen 29 Nov 2026): Warehouse `12937` ingested 26 events across 5 metrics. Triggered N = 5: `control` (1/1 `core_set_completed`, 1/1 `challenge1_solved`, 1/1 `transfer_solved`, 0 `gave_up`, 0 errors) vs `counterexample` (4/4 core, 4/4 C1, 4/4 transfer, 0 gave_up, 0 errors). Flagsmith Bayesian `inference` is null at N = 5; our independent 200k-draw Beta(1,1)-Binomial verifier (`analysis/verify.py`) yields P(B > A) = 71.42%, median relative lift = +19.41% (95% CI: [-38.44%, +435.24%]), SRM chi2 = 1.8 (p = 0.179712, no alert), and `aa_canary` `inconclusive` (4/4 vs 1/1, p = 0.179712). Per our pre-registered >=95% rule, the honest verdict is: Inconclusive — retain `control`.
2. Development Calibration (`SIMULATED`, `1429` & `1430`): 300 automated Playwright Chrome sessions across delta in {0, +0.3, -0.2} (N=100 each) sent 1,307 events across 6 unique types (152 control vs 148 counterexample) and reconciled 100% against local CSV ledgers (`matched_exactly: true`, `control_delta = 0`, `counterexample_delta = 0`, Dev SRM p = 0.817361). Both datasets remain strictly separated in `RESULTS.md`.
```

### 9. [Track 1] Test Something Real: Experiment results (Upload up to 3 screenshots from `app.flagsmith.com`)

Capture screenshots (`.png`/`.jpg`, `< 5 MB`) while signed in as `coreteam605@gmail.com` at:

1. Production Main Experiment `1672`: `https://app.flagsmith.com/project/56540/environment/fUSzWEkMKFAKwiZw3oQ4bP/experiments/1672`
2. Production A/A Canary `1673`: `https://app.flagsmith.com/project/56540/environment/fUSzWEkMKFAKwiZw3oQ4bP/experiments/1673`
3. Development Calibration Experiment `1429`: `https://app.flagsmith.com/project/56540/environment/jvXsNxHMx6CRtXZM95CDSY/experiments/1429`

---

## Part 3 of 3 — Feedback

### 10. What did you like about Flagsmith, and what would you improve? (required)

```text
What worked well:
- `getExperimentFlag()` enforcing `FlagSource.SERVER` + `in_experiment` alongside built-in `$flag_exposure` deduplication prevented offline fallbacks and pre-trigger UI states from corrupting experiment denominators.
- Managed Flagsmith Data Warehouse (`warehouse_type: "flagsmith"`) let us run full 5-metric Bayesian experimentation cleanly without provisioning external Snowflake/ClickHouse infrastructure.
- Supporting custom `fetch` injection (`keepalive: true`) + `flushEvents()` made short browser sessions reliably deliver all analytics events before tab close.

What got in the way / what to improve next:
- CLI/API contract consistency: `@flagsmith/cli@2.0.0` `feature get --json` outputs `variants` while the REST `experiments/` API uses `multivariate_feature_state_values`; `experiment-metrics/` `direction` requires `up|down|informational` while `experiments/` `expected_direction` requires underscores (`not_decrease`, `not_increase`). Exposing `flagsmith experiment create/start/export` directly in CLI v2 with `--dry-run` schema validation would eliminate raw JSON boilerplate.
- Results refresh & threshold transparency: `experiments/{id}/results/refresh/` rate-limits rapid consecutive calls (HTTP 429 cooldown) and shows `inference: null` at small N without stating the minimum sample count needed before Flagsmith displays credible intervals.
```
