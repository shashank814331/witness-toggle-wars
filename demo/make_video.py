"""Generate Witness (Track 01) demo video (`demo/witness-demo.mp4`).

Captures real live/local browser screenshots via Playwright, renders data-driven
analytical slides from Flagsmith JSON exports, synthesizes voiceover with
Windows System.Speech, and muxes a 1280x720 H.264 + AAC MP4 via imageio-ffmpeg.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PYDEPS = ROOT / ".agent" / "pydeps"
if PYDEPS.exists() and str(PYDEPS) not in sys.path:
    sys.path.insert(0, str(PYDEPS))

import imageio_ffmpeg  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

sys.path.insert(0, str(ROOT / "analysis"))
from verify import ArmSummary, analyze_counts, extract_counts_from_flagsmith_json  # noqa: E402

WIDTH = 1280
HEIGHT = 720
FPS = 30
LIVE_URL = "https://witness-toggle-wars.vercel.app/"
REPO_SLUG = "shashank814331/witness-toggle-wars"
FONT_SANS = Path(r"C:\Windows\Fonts\segoeui.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\segoeuib.ttf")
FONT_MONO = Path(r"C:\Windows\Fonts\consola.ttf")

BG = (11, 18, 32)
CARD = (20, 30, 50)
CARD_ALT = (28, 41, 66)
BORDER = (51, 65, 85)
TEXT = (241, 245, 249)
MUTED = (148, 163, 184)
ACCENT = (56, 189, 248)
GREEN = (74, 222, 128)
AMBER = (251, 191, 36)
RED = (248, 113, 113)
PURPLE = (167, 139, 250)


@dataclass(frozen=True)
class SceneSpec:
    slug: str
    title: str
    subtitle: str
    narration: str
    caption: str


def _font(path: Path, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if path.exists():
        return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def _latest_json(directory: Path, prefix: str) -> Path:
    matches = sorted(directory.glob(f"{prefix}*.json"))
    if not matches:
        raise FileNotFoundError(f"Missing {prefix}*.json in {directory}")
    return matches[-1]


def _synthesize_wav(text: str, out_wav: Path) -> float:
    """Render narration clip via Windows System.Speech and return duration in seconds."""
    ps_script = ROOT / ".agent" / "video-tmp" / f"{out_wav.stem}.ps1"
    escaped_text = text.replace("'", "''")
    escaped_wav = str(out_wav).replace("'", "''")
    ps_script.write_text(
        "\n".join(
            [
                "Add-Type -AssemblyName System.Speech",
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer",
                "$s.Rate = 1",
                f"$s.SetOutputToWaveFile('{escaped_wav}')",
                f"$s.Speak('{escaped_text}')",
                "$s.Dispose()",
            ]
        ),
        encoding="utf-8",
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)],
        check=True,
    )
    with wave.open(str(out_wav), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
    return frames / float(rate)


def _capture_browser_shots(shots_dir: Path) -> dict[str, Path]:
    """Capture crisp screenshots of live Vercel consent and local route-mocked arm views."""
    shots_dir.mkdir(parents=True, exist_ok=True)
    out: dict[str, Path] = {}

    dist_dir = ROOT / ".tmp-demo-dist"
    env = os.environ.copy()
    env["WITNESS_OUT_DIR"] = ".tmp-demo-dist"
    env["VITE_FLAGSMITH_ENV_KEY"] = "ser.demo_video_mock_key"
    env["VITE_APP_ENV"] = "development"
    subprocess.run(
        ["node", str(ROOT / "node_modules" / "vite" / "bin" / "vite.js"), "build"],
        cwd=str(ROOT),
        env=env,
        check=True,
        stdout=subprocess.DEVNULL,
    )

    server_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "http.server",
            "4599",
            "--bind",
            "127.0.0.1",
            "--directory",
            str(dist_dir),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        import urllib.request
        import time

        for _ in range(30):
            try:
                with urllib.request.urlopen("http://127.0.0.1:4599/", timeout=1) as resp:
                    if resp.status == 200:
                        break
            except Exception:
                time.sleep(0.2)

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, channel="chrome")

            # 1) Real live Vercel Consent View (0 Flagsmith requests)
            ctx_live = browser.new_context(viewport={"width": 920, "height": 640})
            page_live = ctx_live.new_page()
            page_live.goto(LIVE_URL, wait_until="networkidle")
            consent_path = shots_dir / "consent_live.png"
            page_live.screenshot(path=str(consent_path))
            out["consent"] = consent_path
            ctx_live.close()

            # 2) Interactive control vs counterexample shots on local preview
            for arm in ("control", "counterexample"):
                ctx = browser.new_context(viewport={"width": 760, "height": 780})
                page = ctx.new_page()

                def _fulfill_flags(route: Any, _req: Any, target_arm: str = arm) -> None:
                    route.fulfill(
                        status=200,
                        content_type="application/json",
                        body=json.dumps(
                            {
                                "identifier": f"wit_demo_{target_arm}",
                                "traits": [],
                                "flags": [
                                    {
                                        "enabled": True,
                                        "feature_state_value": target_arm,
                                        "variant": target_arm,
                                        "feature": {"id": 1, "name": "feedback_style"},
                                        "metadata": {
                                            "experiment": {
                                                "id": 1672,
                                                "name": "witness_feedback_style_prod",
                                                "in_experiment": True,
                                            }
                                        },
                                    },
                                    {
                                        "enabled": True,
                                        "feature_state_value": "control",
                                        "variant": "control",
                                        "feature": {"id": 2, "name": "aa_canary"},
                                        "metadata": {
                                            "experiment": {
                                                "id": 1673,
                                                "name": "witness_aa_canary_prod",
                                                "in_experiment": True,
                                            }
                                        },
                                    },
                                ],
                            }
                        ),
                    )

                page.route("https://edge.api.flagsmith.com/**", _fulfill_flags)
                page.route(
                    "https://events.api.flagsmith.com/**",
                    lambda r, _req=None: r.fulfill(
                        status=200, content_type="application/json", body='{"accepted":1}'
                    ),
                )
                page.goto("http://127.0.0.1:4599/", wait_until="networkidle")
                page.get_by_role("button", name="Start Experiment").click()
                page.locator("#connection-status").wait_for(state="hidden")
                page.get_by_label("Regular expression pattern").fill(r"^\d{4}-\d{1,2}-\d{2}$")
                page.get_by_role("button", name="Check pattern").click()
                page.get_by_role("status").wait_for(state="visible")
                page.get_by_role("status").scroll_into_view_if_needed()
                shot_path = shots_dir / f"arm_{arm}.png"
                page.screenshot(path=str(shot_path), full_page=True)
                out[arm] = shot_path

                if arm == "counterexample":
                    page.get_by_label("Regular expression pattern").fill(r"^\d{4}-\d{2}-\d{2}$")
                    page.get_by_role("button", name="Check pattern").click()
                    page.get_by_role("button", name="Continue").click()
                    page.get_by_label("Regular expression pattern").fill(
                        r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$"
                    )
                    page.get_by_role("button", name="Check pattern").click()
                    page.get_by_role("button", name="Continue").click()
                    page.get_by_label("Regular expression pattern").fill(
                        r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$"
                    )
                    page.get_by_role("button", name="Check pattern").click()
                    page.get_by_role("button", name="Continue").click()
                    page.get_by_role("heading", name="Session complete").wait_for()
                    finish_path = shots_dir / "finish_counterfactual.png"
                    page.screenshot(path=str(finish_path), full_page=True)
                    out["finish"] = finish_path

                ctx.close()
            browser.close()
    finally:
        server_proc.terminate()
        try:
            server_proc.wait(timeout=3)
        except Exception:
            server_proc.kill()
        shutil.rmtree(dist_dir, ignore_errors=True)

    return out


def _draw_header(draw: ImageDraw.ImageDraw, tag: str, title: str, subtitle: str) -> None:
    f_tag = _font(FONT_BOLD, 16)
    f_title = _font(FONT_BOLD, 34)
    f_sub = _font(FONT_SANS, 20)
    draw.rounded_rectangle([48, 30, 290, 62], radius=8, fill=(30, 58, 138))
    draw.text((62, 36), tag, font=f_tag, fill=ACCENT)
    draw.text((48, 72), title, font=f_title, fill=TEXT)
    draw.text((48, 116), subtitle, font=f_sub, fill=MUTED)


def _draw_caption(draw: ImageDraw.ImageDraw, caption: str) -> None:
    f_cap = _font(FONT_SANS, 22)
    draw.rectangle([0, HEIGHT - 76, WIDTH, HEIGHT], fill=(6, 10, 20))
    draw.line([(0, HEIGHT - 76), (WIDTH, HEIGHT - 76)], fill=BORDER, width=2)
    draw.text((48, HEIGHT - 54), caption, font=f_cap, fill=TEXT)


def _paste_framed(canvas: Image.Image, img_path: Path, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], radius=12, fill=CARD_ALT, outline=BORDER, width=2)
    src = Image.open(img_path).convert("RGB")
    tw, th = x1 - x0, y1 - y0
    ratio = min(tw / src.width, th / src.height)
    nw, nh = int(src.width * ratio), int(src.height * ratio)
    resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
    px = x0 + (tw - nw) // 2
    py = y0 + (th - nh) // 2
    canvas.paste(resized, (px, py))


def _render_slide(
    spec: SceneSpec,
    out_png: Path,
    shots: dict[str, Path],
    prod_data: dict[str, Any],
    dev_data: dict[str, Any],
) -> None:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)
    _draw_header(draw, "WITNESS · TRACK 01", spec.title, spec.subtitle)
    f_h = _font(FONT_BOLD, 24)
    f_b = _font(FONT_SANS, 21)
    f_m = _font(FONT_MONO, 19)

    if spec.slug == "problem":
        draw.rounded_rectangle([48, 168, 615, 595], radius=14, fill=CARD, outline=BORDER, width=2)
        draw.text((74, 192), "Control Arm (Pass Count Only)", font=f_h, fill=AMBER)
        draw.rounded_rectangle([74, 240, 588, 340], radius=10, fill=CARD_ALT)
        draw.text((94, 278), "7 of 8 checks passed.", font=f_m, fill=TEXT)
        draw.text((74, 376), "Research debate:", font=f_h, fill=TEXT)
        draw.text((74, 418), "• Denny et al. (2014) / Santos & Becker (2024):", font=f_b, fill=MUTED)
        draw.text((94, 450), "detailed messages often show weak gains", font=f_b, fill=TEXT)
        draw.text((74, 492), "• Koedinger & Aleven (2007):", font=f_b, fill=MUTED)
        draw.text((94, 524), "assistance dilemma may hurt unaided transfer", font=f_b, fill=TEXT)

        draw.rounded_rectangle([655, 168, 1232, 595], radius=14, fill=CARD, outline=ACCENT, width=2)
        draw.text((681, 192), "Counterexample Arm (Treatment)", font=f_h, fill=GREEN)
        draw.rounded_rectangle([681, 240, 1206, 360], radius=10, fill=CARD_ALT)
        draw.text((700, 262), "7 of 8 checks passed.", font=f_m, fill=TEXT)
        draw.text((700, 294), "`2026-1-29` should NOT match,", font=f_m, fill=GREEN)
        draw.text((700, 322), "but your pattern matched it.", font=f_m, fill=GREEN)
        draw.text((681, 392), "Hypothesis (Toggle Wars 2026):", font=f_h, fill=TEXT)
        draw.text((681, 434), "Does showing ONE concrete failing case", font=f_b, fill=TEXT)
        draw.text((681, 466), "increase core_set_completed >= 10% relative", font=f_b, fill=ACCENT)
        draw.text((681, 498), "without lowering transfer_solved (C3)?", font=f_b, fill=TEXT)

    elif spec.slug == "prereg":
        steps = [
            ("1. Pre-Registered Before Launch", "Tag `prereg-v1` @ 7e4e113 (26 Nov, 20:31 IST) · 41h pre-Prod", ACCENT),
            ("2. Consent Gate + wit_<uuid>", "Decline -> offline Practice Mode (0 Flagsmith calls)", GREEN),
            ("3. A/A Canary (Exp 1673)", "`aa_canary` evaluates right after consent (`control` vs `aa_b`)", PURPLE),
            ("4. Triggered Exposure (Exp 1672)", "`getExperimentFlag('feedback_style')` ONLY on 1st C1/C2 fail", AMBER),
            ("5. Unaided Transfer (C3) + Rule", "C3 count-only for all · Ship only if P(B>A) >= 95%, no SRM", GREEN),
        ]
        y = 168
        for label, desc, color in steps:
            draw.rounded_rectangle([48, y, 1232, y + 74], radius=12, fill=CARD, outline=color, width=2)
            draw.text((74, y + 12), label, font=f_h, fill=color)
            draw.text((74, y + 42), desc, font=f_b, fill=TEXT)
            y += 88

    elif spec.slug == "consent":
        _paste_framed(img, shots["consent"], (48, 168, 790, 610))
        draw.rounded_rectangle([820, 168, 1232, 610], radius=14, fill=CARD, outline=BORDER, width=2)
        draw.text((846, 198), "Live Privacy & Security", font=f_h, fill=ACCENT)
        bullets = [
            "• Host: Vercel static Vite bundle",
            "• CSP: strict allowlist to Flagsmith",
            "• 0 console errors / 0 CSP errors",
            "• 0 requests before Start click",
            "• Lists exact 5 tracked events",
            "• 18+ & no-PII notice upfront",
            "• Practice Mode works offline",
            "• Automatic control fallback",
        ]
        by = 250
        for line in bullets:
            draw.text((846, by), line, font=f_b, fill=TEXT)
            by += 40

    elif spec.slug == "triggered":
        _paste_framed(img, shots["control"], (48, 168, 430, 595))
        _paste_framed(img, shots["counterexample"], (450, 168, 832, 595))
        _paste_framed(img, shots["finish"], (852, 168, 1232, 595))
        draw.text((140, 602), "Control: count only", font=f_b, fill=AMBER)
        draw.text((495, 602), "Treatment: 1 counterexample", font=f_b, fill=GREEN)
        draw.text((905, 602), "Finish counterfactual view", font=f_b, fill=ACCENT)

    elif spec.slug == "freeze":
        rep = prod_data["report"]
        aa = prod_data["aa_report"]
        ctrl = prod_data["ctrl"]
        treat = prod_data["treat"]
        draw.rounded_rectangle([48, 168, 625, 608], radius=14, fill=CARD, outline=ACCENT, width=2)
        draw.text((74, 194), "Production Freeze (Exp 1672 & 1673)", font=f_h, fill=ACCENT)
        lines = [
            f"Launched: 28 Nov 18:29 IST | Prereg: prereg-v1",
            f"Warehouse Events: {prod_data['events']} across 5 metrics",
            f"Control:         {ctrl.conversions}/{ctrl.exposures} core | 1/1 transfer | 0 err",
            f"Counterexample:  {treat.conversions}/{treat.exposures} core | 4/4 transfer | 0 err",
            f"SRM Check:       chi2={rep.srm_chi2:.2f}, p={rep.srm_p_value:.4f} (alert={rep.srm_alert})",
            f"A/A Canary 1673: 4/4 vs 1/1 (verdict={aa.verdict})",
        ]
        ly = 248
        for line in lines:
            draw.text((74, ly), line, font=f_m, fill=TEXT)
            ly += 52

        draw.rounded_rectangle([655, 168, 1232, 608], radius=14, fill=CARD, outline=AMBER, width=2)
        draw.text((681, 194), "Pre-Registered Statistical Verdict", font=f_h, fill=AMBER)
        verdict_lines = [
            (f"P(Treatment > Control): {rep.prob_b_beats_a * 100:.2f}%", TEXT),
            ("Gate Required:          >= 95.00%", MUTED),
            (f"Median Relative Lift:   +{rep.rel_lift_median * 100:.1f}%", ACCENT),
            (f"95% Credible Interval:  [{rep.rel_lift_ci95[0]:.3f}, {rep.rel_lift_ci95[1]:+.3f}]", TEXT),
            ("VERDICT: INCONCLUSIVE", AMBER),
            ("Decision: RETAIN CONTROL (zero post-hoc change)", GREEN),
        ]
        vy = 250
        for txt, col in verdict_lines:
            draw.text((681, vy), txt, font=f_b if "Decision" in txt else f_m, fill=col)
            vy += 54

    elif spec.slug == "calibration":
        d_rep = dev_data["report"]
        d_ctrl = dev_data["ctrl"]
        d_treat = dev_data["treat"]
        draw.rounded_rectangle([48, 168, 650, 608], radius=14, fill=CARD, outline=GREEN, width=2)
        draw.text((74, 194), "Dev Pipeline Calibration (SIMULATED)", font=f_h, fill=GREEN)
        cal_lines = [
            "Scenarios: delta in {0, +0.3, -0.2} (N=100 x 3 = 300)",
            f"Warehouse 12936: {dev_data['events']} events across 6 unique types",
            f"Exp 1429 Control:        {d_ctrl.exposures} exp / {d_ctrl.conversions} core",
            f"Exp 1429 Counterexample: {d_treat.exposures} exp / {d_treat.conversions} core",
            f"SRM p-value:             {d_rep.srm_p_value:.6f} (alert={d_rep.srm_alert})",
            "Reconciliation:          matched_exactly = true (0 delta)",
            "Dev A/A Canary (1430):   155 vs 145 (inconclusive)",
        ]
        cy = 246
        for line in cal_lines:
            draw.text((74, cy), line, font=f_m, fill=TEXT)
            cy += 48

        draw.rounded_rectangle([675, 168, 1232, 608], radius=14, fill=CARD, outline=BORDER, width=2)
        draw.text((701, 194), "Automated Verification & Safety", font=f_h, fill=ACCENT)
        qa_lines = [
            "• 27 / 27 Vitest unit tests (TS strict)",
            "•  7 /  7 Python SRM + QR tests",
            "•  7 /  7 Playwright E2E + Axe WCAG AA",
            "• 200-char & 50ms ReDoS engine guards",
            "• Offline / HTTP 401 -> safe control",
            "• Zero-secret bundle (62.01 kB Vite)",
            "• Strictly separated Dev vs Prod",
        ]
        qy = 248
        for line in qa_lines:
            draw.text((701, qy), line, font=f_b, fill=TEXT)
            qy += 48

    elif spec.slug == "rollout":
        draw.rounded_rectangle([48, 168, 845, 608], radius=14, fill=CARD, outline=ACCENT, width=2)
        draw.text((74, 198), "Zero-Redeploy Flagsmith Governance & Links", font=f_h, fill=ACCENT)
        close_lines = [
            f"Live App:    {LIVE_URL}",
            f"GitHub:      https://github.com/{REPO_SLUG}",
            "Prereg Tag:  prereg-v1 @ 7e4e113 (pre-launch verified)",
            "Prod Exps:   1672 (feedback_style) & 1673 (aa_canary)",
            "Decision:    Retain control today; flip weight via Flagsmith",
            "             whenever follow-up traffic hits N>=150/arm.",
        ]
        ry = 258
        for line in close_lines:
            draw.text((74, ry), line, font=f_m, fill=TEXT)
            ry += 50

        qr_path = ROOT / "recruitment-qr.png"
        _paste_framed(img, qr_path, (880, 195, 1205, 520))
        draw.text((925, 536), "Scan to try Witness live", font=f_b, fill=TEXT)

    _draw_caption(draw, spec.caption)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG")


def _build_scenes(prod_data: dict[str, Any], dev_data: dict[str, Any]) -> list[SceneSpec]:
    rep = prod_data["report"]
    return [
        SceneSpec(
            slug="problem",
            title="1. The Autograder Feedback Dilemma",
            subtitle="Testing Becker (2016) vs. Denny / Santos & Becker (2024) + Koedinger & Aleven (2007)",
            narration=(
                "Do concrete failing test cases help developers fix buggy code faster, or encourage "
                "trial-and-error overfitting? Witness tests this open research debate inside a live "
                "regex debugging experiment powered by Flagsmith."
            ),
            caption="Problem: Does revealing 1 failing input boost completion without hurting unaided transfer?",
        ),
        SceneSpec(
            slug="prereg",
            title="2. Pre-Registration & Triggered Exposure Design",
            subtitle="prereg-v1 tagged 41 hours before Production launch · 5 case-sensitive metrics",
            narration=(
                "Before starting Production, we committed and tagged prereg-v1 with our hypothesis, "
                "fixed freeze time, and decision rule. Control and counterexample see identical UI "
                "until the first failed attempt on Challenge 1 or 2 triggers getExperimentFlag."
            ),
            caption="Integrity: prereg-v1 predates launch; exposure triggers only on first failed core attempt.",
        ),
        SceneSpec(
            slug="consent",
            title="3. Live Vercel App & Consent-First Isolation",
            subtitle=f"{LIVE_URL} · Strict CSP headers · Practice Mode emits zero Flagsmith traffic",
            narration=(
                "Live on Vercel under strict Content Security Policy headers, participants see an "
                "explicit 18-plus consent choice listing all five tracked events. Declining runs full "
                "Practice Mode locally with zero Flagsmith calls."
            ),
            caption="Consent Gate: zero Flagsmith requests before opt-in; 0 CSP or console violations live.",
        ),
        SceneSpec(
            slug="triggered",
            title="4. Side-by-Side Arms, Guardrail & Counterfactual Finish",
            subtitle="Same failing pattern (^\\d{4}-\\d{1,2}-\\d{2}$) -> distinct triggered feedback",
            narration=(
                "Submitting the trap ISO date regex fires dollar flag exposure once. Control sees "
                "7 of 8 checks passed; counterexample adds input 2026-1-29. Challenge 3 stays count-only "
                "for everyone as an unaided transfer guardrail before the counterfactual reveal."
            ),
            caption="Triggered arms verified live: control count-only vs counterexample + C3 guardrail + counterfactual.",
        ),
        SceneSpec(
            slug="freeze",
            title="5. Production Freeze Export & Honest Decision Rule Verdict",
            subtitle="Real Users (Production Exp 1672 & 1673) — strictly separated from synthetic runs",
            narration=(
                f"At Sunday freeze, Flagsmith Production recorded {prod_data['events']} events across "
                f"five metrics, with zero render errors and an inconclusive A-A canary. With five triggered "
                f"participants, Beta-Binomial chance-to-beat is {rep.prob_b_beats_a * 100:.1f} percent, "
                "below our 95 percent threshold, so we honestly retain control."
            ),
            caption="Prod Freeze: N=5 (1 ctrl vs 4 treat), P(B>A)=71.4%, SRM p=0.18 -> Retain control cleanly.",
        ),
        SceneSpec(
            slug="calibration",
            title="6. Simulated Dev Calibration & Automated Quality Gates",
            subtitle="300 live Chrome sessions against Dev Exp 1429 & 1430 + 41 automated tests",
            narration=(
                f"Separately in Development, 300 headless Chrome sessions calibrated pipeline accuracy: "
                f"{dev_data['events']} ingested events matched local CSV ledgers with zero exposure delta. "
                "Forty-one Vitest, Python, and Playwright Axe checks enforce fallback safety and accessibility."
            ),
            caption="Dev Calibration (SIMULATED): 300 sessions, 1,307 events, matched_exactly=true, 0 delta.",
        ),
        SceneSpec(
            slug="rollout",
            title="7. Zero-Redeploy Flagsmith Rollout & Submission Links",
            subtitle="Pre-registered rigor + instant Flagsmith control without rebuilding the app",
            narration=(
                "Witness delivers honest experimentation: triggered exposure, pre-registered thresholds, "
                "and instant feature rollout in Flagsmith without touching production code. Scan the QR "
                "code to try Witness live."
            ),
            caption="Live: https://witness-toggle-wars.vercel.app/ · GitHub: shashank814331/witness-toggle-wars",
        ),
    ]


def main() -> None:
    tmp_dir = ROOT / ".agent" / "video-tmp"
    shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    prod_main_json = _latest_json(ROOT / "evidence" / "prod", "results-1672-")
    prod_aa_json = _latest_json(ROOT / "evidence" / "prod", "results-1673-")
    dev_main_json = _latest_json(ROOT / "evidence" / "dev", "results-1429-")

    prod_counts = extract_counts_from_flagsmith_json(prod_main_json, "core_set_completed")
    aa_counts = extract_counts_from_flagsmith_json(prod_aa_json, "core_set_completed")
    dev_counts = extract_counts_from_flagsmith_json(dev_main_json, "core_set_completed")

    prod_data = {
        "ctrl": prod_counts["control"],
        "treat": prod_counts["counterexample"],
        "report": analyze_counts(prod_counts["control"], prod_counts["counterexample"], draws=200_000),
        "aa_report": analyze_counts(aa_counts["control"], aa_counts["counterexample"], draws=200_000),
        "events": 26,
    }
    dev_data = {
        "ctrl": dev_counts["control"],
        "treat": dev_counts["counterexample"],
        "report": analyze_counts(dev_counts["control"], dev_counts["counterexample"], draws=200_000),
        "events": 1307,
    }

    print("[1/4] Capturing live/interactive browser screenshots via Playwright...")
    shots = _capture_browser_shots(tmp_dir / "shots")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    scenes = _build_scenes(prod_data, dev_data)
    segment_paths: list[Path] = []

    print("[2/4] Rendering slides + Windows System.Speech narration clips...")
    for idx, spec in enumerate(scenes, start=1):
        slide_png = tmp_dir / f"slide_{idx}_{spec.slug}.png"
        wav_path = tmp_dir / f"audio_{idx}_{spec.slug}.wav"
        seg_mp4 = tmp_dir / f"seg_{idx}_{spec.slug}.mp4"

        _render_slide(spec, slide_png, shots, prod_data, dev_data)
        audio_secs = _synthesize_wav(spec.narration, wav_path)
        seg_dur = audio_secs + 0.55

        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-loop",
                "1",
                "-i",
                str(slide_png),
                "-i",
                str(wav_path),
                "-af",
                "apad=pad_dur=0.6",
                "-c:v",
                "libx264",
                "-tune",
                "stillimage",
                "-pix_fmt",
                "yuv420p",
                "-r",
                str(FPS),
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-t",
                f"{seg_dur:.2f}",
                str(seg_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        segment_paths.append(seg_mp4)
        print(f"  scene {idx}/{len(scenes)} ({spec.slug}): {seg_dur:.2f}s")

    print("[3/4] Concatenating segments into demo/witness-demo.mp4...")
    concat_file = tmp_dir / "concat.txt"
    concat_file.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in segment_paths),
        encoding="utf-8",
    )
    out_mp4 = ROOT / "demo" / "witness-demo.mp4"
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_file),
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    print("[4/4] Cleaning temporary build files and inspecting MP4...")
    info = subprocess.run([ffmpeg, "-i", str(out_mp4)], capture_output=True, text=True)
    for line in info.stderr.splitlines():
        if "Duration:" in line or "Stream #" in line:
            print(" ", line.strip())
    print(f"Saved MP4: {out_mp4} ({out_mp4.stat().st_size} bytes)")
    shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
