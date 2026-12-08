#!/usr/bin/env python3
"""
Headless browser layout auditor for profile/cards/*.svg.
Checks:
  1. XML / SVG parse errors
  2. Rendered viewBox dimensions
  3. Text clipping outside card boundaries
  4. Text-on-text bounding-box overlaps
  5. Exports PNG snapshots + a full README-layout preview.html
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from playwright.sync_api import Browser, Playwright, sync_playwright

ROOT = Path(__file__).resolve().parent
CARDS_DIR = ROOT / "cards"
OUT_DIR = ROOT / "audit_shots"

AUDIT_JS = """
() => {
  const svg = document.documentElement;
  if (!svg || svg.tagName.toLowerCase() !== 'svg') {
    return { error: 'Document root is not <svg>' };
  }
  const vb = svg.viewBox.baseVal;
  const card = svg.getBoundingClientRect();
  const cw = vb && vb.width ? vb.width : card.width;
  const ch = vb && vb.height ? vb.height : card.height;

  const texts = Array.from(svg.querySelectorAll('text'));
  const boxes = [];

  for (const el of texts) {
    const cs = window.getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) {
      continue;
    }
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;

    // Skip zero-width clipped typewriter frames in animated mode
    let clippedOut = false;
    let cur = el.parentElement;
    while (cur && cur !== svg) {
      const cp = cur.getAttribute('clip-path');
      if (cp && cp.startsWith('url(#')) {
        const id = cp.slice(5, -1);
        const clipEl = svg.getElementById(id);
        const rectEl = clipEl ? clipEl.querySelector('rect') : null;
        if (rectEl && parseFloat(rectEl.getAttribute('width') || '1') < 1) {
          clippedOut = true;
          break;
        }
      }
      cur = cur.parentElement;
    }
    if (clippedOut) continue;

    boxes.push({
      text: (el.textContent || '').trim(),
      left: r.left - card.left,
      top: r.top - card.top,
      right: r.right - card.left,
      bottom: r.bottom - card.top,
      width: r.width,
      height: r.height,
    });
  }

  const overflows = [];
  const pad = 2.0;
  for (const b of boxes) {
    if (b.left < -pad || b.top < -pad || b.right > cw + pad || b.bottom > ch + pad) {
      overflows.push({
        text: b.text,
        box: [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)],
        card: [Math.round(cw), Math.round(ch)],
      });
    }
  }

  const overlaps = [];
  const inset = 2.0;
  for (let i = 0; i < boxes.length; i++) {
    for (let j = i + 1; j < boxes.length; j++) {
      const a = boxes[i];
      const b = boxes[j];
      const ox = Math.min(a.right - inset, b.right - inset) - Math.max(a.left + inset, b.left + inset);
      const oy = Math.min(a.bottom - inset, b.bottom - inset) - Math.max(a.top + inset, b.top + inset);
      if (ox > 2.0 && oy > 2.0) {
        overlaps.push({
          a: a.text,
          b: b.text,
          overlap_px: [Math.round(ox), Math.round(oy)],
        });
      }
    }
  }

  return {
    width: Math.round(cw),
    height: Math.round(ch),
    text_count: boxes.length,
    overflows,
    overlaps,
  };
}
"""


def launch_browser(p: Playwright) -> Browser:
    """Use locally installed Chrome or Edge first so no extra binary download is required."""
    for channel in ("chrome", "msedge", None):
        try:
            if channel:
                return p.chromium.launch(headless=True, channel=channel)
            return p.chromium.launch(headless=True)
        except Exception:
            continue
    raise RuntimeError(
        "Could not launch Chromium, Chrome, or Edge. Run: playwright install chromium"
    )


def write_preview_html(svg_files: list[Path]) -> Path:
    """Build a single HTML contact sheet mirroring the GitHub README card widths."""
    rows: list[str] = []
    by_name = {f.name: f for f in svg_files}

    def img_tag(name: str, width: str) -> str:
        rel = f"../cards/{name}"
        return f'<img src="{rel}" style="width:{width};border-radius:18px;" alt="{name}" />'

    full_top = ["01-header.svg", "02-about-chat.svg", "03-tech-stack.svg"]
    for n in full_top:
        if n in by_name:
            rows.append(f'<div class="row">{img_tag(n, "100%")}</div>')

    if "04a-github-stats.svg" in by_name and "04b-languages.svg" in by_name:
        rows.append(
            f'<div class="row pair">{img_tag("04a-github-stats.svg", "49%")}'
            f'{img_tag("04b-languages.svg", "49%")}</div>'
        )

    for n in ["05-streak.svg", "06-contribution-tetris.svg", "07-activity-ribbon.svg", "08-trophy-cabinet.svg", "09-achievements.svg"]:
        if n in by_name:
            rows.append(f'<div class="row">{img_tag(n, "100%")}</div>')

    cp = sorted(n for n in by_name if n.startswith("10"))
    for i in range(0, len(cp), 2):
        chunk = "".join(img_tag(n, "49%") for n in cp[i:i + 2])
        rows.append(f'<div class="row pair">{chunk}</div>')

    proj = sorted(n for n in by_name if n.startswith("11"))
    for i in range(0, len(proj), 2):
        chunk = "".join(img_tag(n, "49%") for n in proj[i:i + 2])
        rows.append(f'<div class="row pair">{chunk}</div>')

    links = sorted(n for n in by_name if n.startswith("12"))
    if links:
        chunk = "".join(img_tag(n, "13.4%") for n in links)
        rows.append(f'<div class="row links">{chunk}</div>')

    if "13-footer.svg" in by_name:
        rows.append(f'<div class="row">{img_tag("13-footer.svg", "100%")}</div>')

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>GitHub Profile Cards Preview</title>
  <style>
    body {{ background: #0d1117; margin: 0; padding: 28px 16px; font-family: system-ui, sans-serif; }}
    .wrap {{ max-width: 980px; margin: 0 auto; display: flex; flex-direction: column; gap: 14px; }}
    .row {{ display: flex; justify-content: center; gap: 1.5%; flex-wrap: nowrap; }}
    .links {{ gap: 1%; }}
    img {{ display: block; height: auto; }}
  </style>
</head>
<body>
  <div class="wrap">
    {"".join(rows)}
  </div>
</body>
</html>
"""
    preview = OUT_DIR / "preview.html"
    preview.write_text(html, encoding="utf-8")
    return preview


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit rendered SVG cards in headless Chromium.")
    parser.add_argument(
        "--render-static",
        action="store_true",
        help="Run profile/render.py with STATIC=1 before auditing, then restore animated cards.",
    )
    parser.add_argument("--no-shots", action="store_true", help="Skip saving PNG screenshots.")
    args = parser.parse_args()

    render_script = ROOT / "render.py"
    if args.render_static:
        env = os.environ.copy()
        env["STATIC"] = "1"
        subprocess.run([sys.executable, str(render_script)], env=env, check=True)

    svg_files = sorted(CARDS_DIR.glob("*.svg"))
    if not svg_files:
        print(f"[error] No SVG files found in {CARDS_DIR}. Run python profile/render.py first.")
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failures = 0

    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": 1360, "height": 800}, device_scale_factor=1)

        for svg_path in svg_files:
            # 1. Strict XML check
            try:
                ET.parse(svg_path)
            except ET.ParseError as exc:
                print(f"[FAIL] {svg_path.name}: XML parse error -> {exc}")
                failures += 1
                continue

            # 2. Load directly in browser sandbox
            page.goto(svg_path.resolve().as_uri(), wait_until="load")
            page.wait_for_timeout(150)
            result = page.evaluate(AUDIT_JS)

            if "error" in result:
                print(f"[FAIL] {svg_path.name}: {result['error']}")
                failures += 1
                continue

            w, h = result["width"], result["height"]
            overflows = result["overflows"]
            overlaps = result["overlaps"]

            if not args.no_shots:
                page.set_viewport_size({"width": max(w + 20, 240), "height": max(h + 20, 120)})
                page.locator("svg").screenshot(path=str(OUT_DIR / f"{svg_path.stem}.png"))

            status = "PASS" if (not overflows and not overlaps) else "WARN"
            if status == "WARN":
                failures += 1

            print(
                f"[{status}] {svg_path.name:28s} {w:4d}x{h:<3d} | "
                f"texts={result['text_count']:2d} | overflows={len(overflows)} | overlaps={len(overlaps)}"
            )
            for ov in overflows:
                print(f"       overflow: '{ov['text']}' box={ov['box']} card={ov['card']}")
            for ol in overlaps:
                print(f"       overlap : '{ol['a']}' <-> '{ol['b']}' ({ol['overlap_px'][0]}x{ol['overlap_px'][1]}px)")

        browser.close()

    preview = write_preview_html(svg_files)
    print(f"\nPreview sheet written to: {preview}")

    if args.render_static:
        print("Restoring animated SVG cards...")
        env = os.environ.copy()
        env.pop("STATIC", None)
        subprocess.run([sys.executable, str(render_script)], env=env, check=True)

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())