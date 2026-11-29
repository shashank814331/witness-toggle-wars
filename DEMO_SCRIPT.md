# Demo Script — Witness (≤ 3 Minutes)

- **Primary Demo Video (YouTube Unlisted, `0:52`):** https://youtu.be/ANAiP88Fszw?si=BbQnvO1Uny0EcDKd
- **Google Drive Mirror (`0:53`):** https://drive.google.com/file/d/1EHeyORXPdRidk7T1vb-l58Ig-MKD8cUP/view?usp=drivesdk
- **Full Narrated Repo Cut (`01:49`, `2.57 MB`):** [demo/witness-demo.mp4](./demo/witness-demo.mp4) (generated via [demo/make_video.py](./demo/make_video.py))

1. **Scene 1 — The Problem (0:00–0:20):** Show a classic `"7 of 8 checks passed."` autograder failure vs. revealing one concrete failing case (`2026-1-29`). Explain the open research debate (Becker 2016 vs. Denny et al. 2014 / Santos & Becker 2024).
2. **Scene 2 — Hypothesis & Pre-Registration (0:20–0:40):** Show [PREREGISTRATION.md](./PREREGISTRATION.md), the `prereg-v1` git tag (`7e4e113` pushed `2026-11-26 20:31 IST`, predating Production start `2026-11-28 18:29 IST`), and Challenge 3's transfer guardrail.
3. **Scene 3 — Side-by-Side Live Triggered Exposure on https://witness-toggle-wars.vercel.app/ (0:40–1:20):** Open two fresh incognito sessions (`control` vs `counterexample`). Show consent screen, Network tab proving zero `feedback_style` `$flag_exposure` before failure, submit `^\d{4}-\d{1,2}-\d{2}$` on Challenge 1, and compare both feedback boxes alongside Flagsmith flag config (`feature get feedback_style --json`).
4. **Scene 4 — Metrics, Exposures & SRM Health (1:20–1:45):** Show Flagsmith Production Experiments `1672` (`witness_feedback_style_prod`) & `1673` (`witness_aa_canary_prod`), all 5 case-sensitive metrics, Dev calibration reconciliation (`control_delta=0, counterexample_delta=0`), and `analysis/verify.py`.
5. **Scene 5 — Results & Honest Verdict (1:45–2:30):** Walk through Production lift (`RESULTS.md`), 95% credible interval, chance-to-beat, `transfer_solved` guardrail, `aa_canary` status, and pre-registered decision rule outcome (separated cleanly from Development `SIMULATED` calibration runs).
6. **Scene 6 — Autograder Policy & Zero-Redeploy Rollout (2:30–2:55):** Explain what the finding implies for CI/ed-tech feedback design and show how toggling `feedback_style` in Flagsmith ships the decision immediately without redeploying Vercel.

_Backup Plan:_ Keep timestamped JSON exports (`evidence/prod/`) and screenshots of Scenes 3–5 ready locally in case of live network latency during recording.
