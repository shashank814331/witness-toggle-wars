# WeMakeDevs Submission — Witness (`Track 01: Test Something Real`)

Final non-overlapping, copy-paste answers mapped 1-to-1 to `https://www.wemakedevs.org/hackathons/flagsmith/submit`.

---

## Part 1 of 3 — Basics

### 1. Project title (`required`)

```text
Witness: A Pre-Registered Flagsmith Experiment on Counterexample Feedback
```

### 2. Which tracks are you entering? (`required`)

- `[x]` **`Track 1 — Test Something Real`**

### 3. Demo video (`required` — Under 3 minutes, YouTube or Loom, public or unlisted)

```text
https://youtu.be/ANAiP88Fszw?si=BbQnvO1Uny0EcDKd
```

### 4. GitHub repository (`required` — public, with README)

```text
https://github.com/shashank814331/witness-toggle-wars
```

### 5. Live demo or deployment

```text
https://witness-toggle-wars.vercel.app/
```

### 6. What did you build, and what problem does it solve? (`required` — Who uses it, and how does it work?)

```text
Autograders and CI checks usually print only pass counts ("7 of 8 checks passed."). Computing-education research disagrees on whether revealing a concrete failing test case improves debugging (Becker 2016) or encourages trial-and-error overfitting that hurts unaided transfer (Denny et al. 2014; Santos & Becker 2024; Koedinger & Aleven 2007).

Witness turns that open question into a fast 5-minute regex debugging workbench for developers, students, and educators. Users face three deterministic challenges (ISO Date, Semantic Version, and an unaided Hex Colour transfer checkpoint) inside a ReDoS-safe pure client engine (200-char input cap, 50 ms per-test guard). An upfront consent screen gives two choices: "Practice Without Tracking" runs 100% offline, while "Start Experiment" assigns an anonymous session ID (`wit_<uuid>`, 18+, zero PII) and reveals a post-session counterfactual comparison of both feedback styles.
```

### 7. Which parts of Flagsmith did you use? (`required`)

```text
- Multivariate Feature Flags & Experimentation: `feedback_style` (keyed variant `counterexample`, 50/50 split) and A/A sanity flag `aa_canary` (keyed variant `aa_b`, 50/50 split).
- `@flagsmith/flagsmith` v12.6.0 SDK: `createFlagsmithInstance`, `identify()`, `getExperimentFlag()`, `trackEvent()`, `flushEvents()`, custom `keepalive: true` fetch wrapper, and `FlagSource.SERVER` check so offline/fallback sessions never log exposures.
- Managed Data Warehouse (`warehouse_type: "flagsmith"`): tracks `$flag_exposure` plus 5 case-sensitive metrics (`core_set_completed`, `challenge1_solved`, `gave_up`, `transfer_solved`, `feedback_render_error`).
- `@flagsmith/cli` v2.0.0: wrapped by dry-run-by-default Node scripts (`ops/provision.mjs`, `ops/monitor.mjs`, `ops/export.mjs`) keeping Development (1429/1430) strictly isolated from Production (1672/1673).
```

---

## Part 2 of 3 — Track Details

### 8. `[Track 1] Test Something Real: Walk us through your experiment`

_(Covers: hypothesis, variants + split, metrics/events, results + simulated traffic)_

```text
Hypothesis (locked behind git tag `prereg-v1` at `7e4e113` 41 hours before Production launch):
Among consenting participants who fail at least one submission on Challenge 1 or 2, showing one concrete failing test case (`counterexample`: "7 of 8 checks passed. `2026-1-29` should NOT match, but your pattern matched it.") vs pass counts only (`control`: "7 of 8 checks passed.") increases `core_set_completed` by >=10% relative without lowering unaided `transfer_solved` on Challenge 3.

Variants, Traffic Split & Triggered Exposure:
Both arms share identical UI before any failure. `getExperimentFlag('feedback_style')` (Prod Exp `1672`) triggers 50/50 assignment ONLY on the first failed Challenge 1/2 attempt so first-try solvers never dilute the exposure denominator. A/A canary `aa_canary` (Prod Exp `1673`, 50/50 `control` vs `aa_b`, identical UI) evaluates immediately after consent. All 5 occurrence/count events fire once per `wit_<uuid>` and flush on `pagehide`/Finish.

Results (Real Production vs Strictly Separated Development Calibration):
- Production (`1672` & `1673`, frozen 29 Nov 2026): Warehouse `12937` ingested 26 events across 5 metrics. Triggered N = 5: `control` (1/1 `core_set_completed`, 1/1 `challenge1_solved`, 1/1 `transfer_solved`, 0 `gave_up`, 0 `feedback_render_error`) vs `counterexample` (4/4 core, 4/4 C1, 4/4 transfer, 0 gave_up, 0 errors). Flagsmith built-in Bayesian `inference` is null at N = 5; our independent 200k-draw Beta(1,1)-Binomial verifier (`analysis/verify.py`) yields P(B > A) = 71.42%, median relative lift = +19.41% (95% CI: [-38.44%, +435.24%]), SRM chi2 = 1.8 (p = 0.179712, no alert), and `aa_canary` `inconclusive` (4/4 vs 1/1, p = 0.179712). Per our >=95% pre-registered decision rule, verdict is Inconclusive — retain `control`.
- Development Calibration (`SIMULATED`, `1429` & `1430`): 300 Playwright Chrome sessions across delta in {0, +0.3, -0.2} sent 1,307 events (152 control vs 148 counterexample) and reconciled 100% with local CSV ledgers (`control_delta = 0`, `counterexample_delta = 0`, Dev SRM p = 0.817361). Freeze artifacts, Python verifier, and full narrated demo (`01:49`) are on branch `feat/depth-and-reliability` (`https://github.com/shashank814331/witness-toggle-wars/tree/feat/depth-and-reliability`).
```

### 9. `[Track 1] Test Something Real: Experiment results` _(Upload up to 3 Flagsmith UI screenshots, < 5 MB each)_

Screenshot these 3 pages in your signed-in Flagsmith Cloud tab (`coreteam605@gmail.com`):

1. Prod Main (`1672`): `https://app.flagsmith.com/project/56540/environment/fUSzWEkMKFAKwiZw3oQ4bP/experiments/1672`
2. Prod A/A (`1673`): `https://app.flagsmith.com/project/56540/environment/fUSzWEkMKFAKwiZw3oQ4bP/experiments/1673`
3. Dev Calibration (`1429`): `https://app.flagsmith.com/project/56540/environment/jvXsNxHMx6CRtXZM95CDSY/experiments/1429`

---

## Part 3 of 3 — Feedback

### 10. What did you like about Flagsmith, and what would you improve? (`required` — What worked, what got in the way, what you want next)

```text
What worked well:
- `getExperimentFlag()` checking `FlagSource.SERVER` and `in_experiment` alongside automatic `$flag_exposure` deduplication prevented offline fallbacks and pre-trigger UI states from corrupting experiment denominators.
- Managed Data Warehouse let us run a full 5-metric Bayesian experiment without standing up external Snowflake/ClickHouse infrastructure.
- Injecting a custom `keepalive: true` fetch and explicit `flushEvents()` ensured short browser sessions delivered every event reliably.

What got in the way & what we would want next:
- CLI/REST schema drift: `@flagsmith/cli@2.0.0` `feature get --json` returns `variants`, whereas `POST experiments/` expects `multivariate_feature_state_values`; `experiment-metrics/` `direction` uses `up|down|informational` while `experiments/` `expected_direction` requires underscores (`not_decrease`, `not_increase`). First-class `flagsmith experiment create/start/export` subcommands with `--dry-run` payload validation would remove raw REST boilerplate.
- Results refresh & inference feedback: `/results/refresh/` hits HTTP 429 cooldowns without a `retry_after` field, and `inference: null` at small N would be much clearer if Flagsmith displayed the exact minimum exposure count required before posterior intervals compute.
```
