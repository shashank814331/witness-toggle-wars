# WeMakeDevs Submission — Witness (Toggle Wars 2026, Track 01)

- **Project Name / Title:** `Witness`
- **Track:** `Track 01 — Test Something Real`
- **Tagline / Short Description:** `Pre-registered Flagsmith A/B lab testing whether one concrete counterexample beats pass-count feedback in regex debugging without hurting unaided transfer.`
- **GitHub Repository URL:** `https://github.com/shashank814331/witness-toggle-wars`
- **GitHub Code + Evidence Branch:** `https://github.com/shashank814331/witness-toggle-wars/tree/feat/depth-and-reliability`
- **Live Demo URL:** `https://witness-toggle-wars.vercel.app/`
- **Demo Video URL (Public Google Drive, `0:53`):** `https://drive.google.com/file/d/1EHeyORXPdRidk7T1vb-l58Ig-MKD8cUP/view?usp=drivesdk`
- **Repo Demo Video Backup (`01:49`, `2.57 MB`):** `https://github.com/shashank814331/witness-toggle-wars/blob/feat/depth-and-reliability/demo/witness-demo.mp4`
- **Pre-Registration Tag:** `https://github.com/shashank814331/witness-toggle-wars/tree/prereg-v1` (`7e4e113`, pushed `2026-11-26 20:31 IST`, 41 hours before Production launch)

## Project Description

> **Witness** is a pre-registered Flagsmith Experimentation lab built for **Toggle Wars 2026 — Track 01 ("Test Something Real")**. Programming-education literature disagrees on whether revealing concrete failing test cases accelerates debugging (Becker 2016) or yields weak gains / encourages overfitting that harms unaided transfer (Denny et al. 2014; Santos & Becker 2024; Koedinger & Aleven 2007).
>
> Witness puts that question to a real Flagsmith experiment inside a static Vite + TypeScript regex-debugging app (`Control`: `"7 of 8 checks passed."` vs. `Counterexample`: count + first failing input `2026-1-29`).
>
> **How Flagsmith Is Wired (`@flagsmith/flagsmith@12.6.0` & `@flagsmith/cli@2.0.0`):**
>
> - **Consent-first isolation:** Participants choose `Start Experiment` (`18+`, no PII, anonymous `localStorage` UUID `wit_<uuid>`) or offline `Practice Without Tracking` (`0` Flagsmith requests).
> - **Triggered exposure (`feedback_style`, Exp `1672`):** Both arms share identical UI prior to failure. `getExperimentFlag('feedback_style')` is invoked **only** on the first failed submission on Core Challenge 1 or 2 (`$flag_exposure` recorded when `FlagSource.SERVER` and `flag.experiment?.inExperiment`), with keyed variation `counterexample`.
> - **A/A sanity check (`aa_canary`, Exp `1673`):** Evaluates right after consent (`control` vs. `aa_b`) with identical UI to catch allocator skew.
> - **Transfer guardrail & reliability:** Challenge 3 stays count-only for both arms (`transfer_solved`), occurrence metrics are deduplicated per identity in `localStorage` and flushed via `keepalive` + `flushEvents()` on `pagehide`/Finish, and offline/401 errors degrade safely to `control`.
>
> **Measured Freeze Results (`29 Nov 2026` — Real Production Users Only):**
>
> - **Flagsmith Production (`fUSzWEkMKFAKwiZw3oQ4bP`, launched `28 Nov 18:29 IST`):** Warehouse `12937` ingested `26` events across `5` unique types (`core_set_completed`, `challenge1_solved`, `gave_up`, `transfer_solved`, `feedback_render_error`).
> - **Triggered counts (`N = 5`):** `control` (`1` exposure / `1` `core_set_completed` / `1` `transfer_solved` / `0` errors) vs. `counterexample` (`4` exposures / `4` `core_set_completed` / `4` `transfer_solved` / `0` errors).
> - **Pre-Registered Bayesian Cross-Check (`analysis/verify.py`, 200k MC):** `P(B > A) = 71.42%`, median relative lift `+19.41%` (`95% CI: [-38.44%, +435.24%]`), SRM $\chi^2 = 1.8$ ($p = 0.179712$, no alert), `aa_canary` `inconclusive` (`4/4` vs `1/1`, $p = 0.179712$).
> - **Honest Verdict:** **`Inconclusive — retain control`**. Under `prereg-v1`, rollout requires `P(B > A) >= 95%`, so `counterexample` is not shipped on $N = 5$.
>
> **Strictly Separated Pipeline Calibration (`Development` — `SIMULATED`) & QA:**
>
> - **300 simulated Chrome sessions** (`delta in {0, +0.3, -0.2}`, $N=100$ each against Dev Exp `1429`/`1430`) sent `1,307` events across `6` unique types (`152` control vs `148` counterexample) with exact local CSV reconciliation (`matched_exactly: true`, `control_delta = 0`, `counterexample_delta = 0`).
> - **Verification:** `27/27` Vitest unit tests (`strict` TypeScript, ESLint `0` errors), `7/7` Python SRM + QR tests, `7/7` Playwright + `@axe-core/playwright` WCAG AA & blocked-network E2E checks, and `0` CSP violations live on Vercel.
>
> **Limitations:** Web-only English regex debugging over a 24-hour live window after launch (`N=5` triggered Production identities is below the pre-registered `~150/arm` power target); real data and `SIMULATED` Dev calibration runs are reported in strictly separate sections of `RESULTS.md`.
