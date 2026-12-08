#!/usr/bin/env python3
"""
GitHub Profile Animated SVG Card Renderer
Generates all 12 card groups + footer into profile/cards/ for GitHub's SVG sandbox.
Zero JS, pure inline CSS keyframes + SMIL, subset WOFF fonts, hmtx metrics.
"""

from __future__ import annotations

import base64
import datetime as dt
import io
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as _xml_escape

from fontTools.subset import Options as SubsetOptions, Subsetter
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

# ==============================================================================
# PROFILE CONFIGURATION (customize your details here)
# ==============================================================================
PROFILE: dict[str, Any] = {
    "username": "gowtham-32112",
    "display_name": "Gowtham",
    "status_text": "Building AI & APIs",
    "roles": [
        "Full-Stack Engineer",
        "FastAPI & Cloud Builder",
        "AI / Agentic Systems Dev",
        "Problem Solver & Architect",
    ],
    "location": "Hyderabad, India",
    "college": "B.Tech Computer Science · 2022–2026",
    "learning": "Agentic AI, Distributed Systems & Multi-Cloud Networking",
    "chat_pairs": [
        ("Hey Gowtham, what are you building right now?", "Shipping SafeRoute — a full-stack civic hazard app on FastAPI & Supabase."),
        ("What stack do you reach for first?", "Python, FastAPI, PostgreSQL & Docker for backend; clean JS/TS up front."),
        ("What keeps you hooked outside work?", "Multi-cloud networking labs, system design & squeezing latency out of APIs."),
        ("How do you approach tough engineering bugs?", "Write a failing test first, trace from first principles, ship clean PRs."),
    ],
    "orbit_logos": [
        "python", "fastapi", "supabase", "javascript",
        "docker", "amazonaws", "git", "linux",
    ],
    "tech_rings": [
        {
            "title": "BACKEND & DATA",
            "color": "#FF8A3D",
            "dir": 1,
            "tools": [
                "python", "fastapi", "django", "nodejs", "express", "postgresql",
                "supabase", "redis", "graphql", "sqlite", "pytest", "pydantic",
            ],
        },
        {
            "title": "CLOUD & AI SYSTEMS",
            "color": "#8FD694",
            "dir": -1,
            "tools": [
                "amazonaws", "microsoftazure", "googlecloud", "docker", "kubernetes", "linux",
                "nginx", "terraform", "openai", "langchain", "pandas", "numpy",
            ],
        },
        {
            "title": "FRONTEND & TOOLING",
            "color": "#FFD45C",
            "dir": 1,
            "tools": [
                "javascript", "typescript", "react", "nextdotjs", "html5", "css3",
                "tailwindcss", "git", "github", "githubactions", "postman", "visualstudiocode",
            ],
        },
    ],
    "competitive": [
        {
            "slug": "leetcode",
            "title": "LeetCode",
            "handle": "@gowtham-32112",
            "stat": "320+ Solved",
            "sub": "Top 18% · DSA & Dynamic Programming",
            "progress": 0.78,
            "bg": "#FF8A3D",
            "url": "https://leetcode.com/u/gowtham-32112/",
        },
        {
            "slug": "codechef",
            "title": "CodeChef",
            "handle": "@gowtham_32112",
            "stat": "3★ · 1640",
            "sub": "Division 2 · Weekly Contests",
            "progress": 0.68,
            "bg": "#FF9EB1",
            "url": "https://www.codechef.com/users/gowtham_32112",
        },
        {
            "slug": "geeksforgeeks",
            "title": "GeeksforGeeks",
            "handle": "@gowtham32112",
            "stat": "260+ Problems",
            "sub": "Coding Score 740 · SQL & Graphs",
            "progress": 0.72,
            "bg": "#8FD694",
            "url": "https://www.geeksforgeeks.org/user/gowtham32112/",
        },
        {
            "slug": "hackerrank",
            "title": "HackerRank",
            "handle": "@gowtham_32112",
            "stat": "5★ Python & SQL",
            "sub": "Gold Badges · Problem Solving",
            "progress": 0.88,
            "bg": "#FFD45C",
            "url": "https://www.hackerrank.com/profile/gowtham_32112",
        },
    ],
    "projects": [
        {
            "name": "SafeRoute",
            "desc1": "Full-stack civic hazard-reporting platform with",
            "desc2": "analytics heatmaps, escalation workflows & 197 tests.",
            "lang": "Python",
            "tech": ["python", "fastapi", "supabase", "postgresql"],
            "bg": "#FF8A3D",
            "url": "https://github.com/gowtham-32112/SafeRoute",
        },
        {
            "name": "MultiCloud-Mesh",
            "desc1": "Reference MCNA blueprints for AWS, Azure & GCP",
            "desc2": "covering BGP routing, IPSec tunnels & FinOps rules.",
            "lang": "HCL",
            "tech": ["amazonaws", "microsoftazure", "googlecloud", "terraform"],
            "bg": "#FFD45C",
            "url": "https://github.com/gowtham-32112",
        },
        {
            "name": "AgentFlow-Lab",
            "desc1": "Modular LLM tool-calling orchestrator with webhook",
            "desc2": "triggers, structured Pydantic schemas & Docker setup.",
            "lang": "Python",
            "tech": ["python", "openai", "langchain", "docker"],
            "bg": "#8FD694",
            "url": "https://github.com/gowtham-32112",
        },
        {
            "name": "QueryForge-SQL",
            "desc1": "Interactive relational schema benchmark & SQL query",
            "desc2": "tuning suite with automated pytest plan checks.",
            "lang": "SQL",
            "tech": ["postgresql", "sqlite", "python", "pytest"],
            "bg": "#FF9EB1",
            "url": "https://github.com/gowtham-32112",
        },
    ],
    "links": [
        {"slug": "gmail", "label": "Email", "accent": "#FF8A3D", "url": "mailto:gowtham@example.com"},
        {"slug": "linkedin", "label": "LinkedIn", "accent": "#FFD45C", "url": "https://www.linkedin.com/in/gowtham-32112/"},
        {"slug": "github", "label": "GitHub", "accent": "#8FD694", "url": "https://github.com/gowtham-32112"},
        {"slug": "leetcode", "label": "LeetCode", "accent": "#FF8A3D", "url": "https://leetcode.com/u/gowtham-32112/"},
        {"slug": "codechef", "label": "CodeChef", "accent": "#FF9EB1", "url": "https://www.codechef.com/users/gowtham_32112"},
        {"slug": "geeksforgeeks", "label": "GFG", "accent": "#8FD694", "url": "https://www.geeksforgeeks.org/user/gowtham32112/"},
        {"slug": "hackerrank", "label": "HackerRank", "accent": "#FFD45C", "url": "https://www.hackerrank.com/profile/gowtham_32112"},
    ],
    "footer_text": "Thanks for stopping by — let's build something that scales.",
}

# ==============================================================================
# DESIGN TOKENS
# ==============================================================================
BG = "#0F1012"
BG_ELEV = "#17191D"
BORDER = "#26292E"
TEXT = "#F3EEE6"
MUTED = "#A29C94"
TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"
HEAT = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]
LANG_PALETTE = [TANGERINE, BUTTER, SAGE, BLUSH, "#D49B6A", "#7EB383"]

ROOT = Path(__file__).resolve().parent
CARDS_DIR = ROOT / "cards"
FONTS_DIR = ROOT / "fonts"
ICONS_PATH = ROOT / "icons.json"
STATIC = os.getenv("STATIC", "0") == "1"

FONT_SPECS = {
    "bricolage-500": (
        "Bricolage Grotesque",
        500,
        "bricolage-grotesque-latin-500-normal.woff",
        "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque/files/bricolage-grotesque-latin-500-normal.woff",
    ),
    "bricolage-700": (
        "Bricolage Grotesque",
        700,
        "bricolage-grotesque-latin-700-normal.woff",
        "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque/files/bricolage-grotesque-latin-700-normal.woff",
    ),
    "bricolage-800": (
        "Bricolage Grotesque",
        800,
        "bricolage-grotesque-latin-800-normal.woff",
        "https://cdn.jsdelivr.net/npm/@fontsource/bricolage-grotesque/files/bricolage-grotesque-latin-800-normal.woff",
    ),
    "mono-400": (
        "Fragment Mono",
        400,
        "fragment-mono-latin-400-normal.woff",
        "https://cdn.jsdelivr.net/npm/@fontsource/fragment-mono/files/fragment-mono-latin-400-normal.woff",
    ),
}


def esc(text: Any) -> str:
    return _xml_escape(str(text), {'"': "&quot;", "'": "&apos;"})


def darken_if_light(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return "#1E1F22"
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    if lum > 0.68:
        factor = 0.48
        r, g, b = int(r * factor), int(g * factor), int(b * factor)
    return f"#{r:02X}{g:02X}{b:02X}"


def fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n/1_000:.1f}k"
    return f"{n:,}"


def heat_color(count: int, max_count: int) -> str:
    if count <= 0:
        return HEAT[0]
    if max_count <= 1:
        return HEAT[3]
    ratio = count / max_count
    if ratio <= 0.16:
        return HEAT[1]
    if ratio <= 0.35:
        return HEAT[2]
    if ratio <= 0.58:
        return HEAT[3]
    if ratio <= 0.80:
        return HEAT[4]
    return HEAT[5]


# ==============================================================================
# FONT MANAGER (Auto-fetch, hmtx measurement, per-card WOFF subsetting)
# ==============================================================================
class FontManager:
    def __init__(self) -> None:
        FONTS_DIR.mkdir(parents=True, exist_ok=True)
        self.paths: dict[str, Path] = {}
        self.metrics: dict[str, tuple[int, dict[int, str], dict[str, tuple[int, int]]]] = {}
        for key, (_fam, _wt, fname, url) in FONT_SPECS.items():
            fpath = FONTS_DIR / fname
            if not fpath.exists():
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": "profile-card-renderer/1.0"})
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        fpath.write_bytes(resp.read())
                except Exception as exc:
                    print(f"[warn] could not fetch font {fname}: {exc}", file=sys.stderr)
                    continue
            self.paths[key] = fpath
            try:
                tt = TTFont(str(fpath))
                upm = tt["head"].unitsPerEm
                cmap = tt.getBestCmap() or {}
                hmtx = tt["hmtx"].metrics
                self.metrics[key] = (upm, cmap, hmtx)
                tt.close()
            except Exception as exc:
                print(f"[warn] could not parse font {fname}: {exc}", file=sys.stderr)

    def text_width(self, text: str, font_key: str, size: float) -> float:
        if font_key not in self.metrics:
            avg = 0.60 if "mono" in font_key else 0.54
            return len(text) * size * avg
        upm, cmap, hmtx = self.metrics[font_key]
        total = 0.0
        for ch in text:
            gname = cmap.get(ord(ch))
            if gname and gname in hmtx:
                total += hmtx[gname][0]
            else:
                total += upm * 0.55
        return (total / upm) * size

    def subset_css(self, used_chars: dict[str, set[str]]) -> str:
        rules: list[str] = []
        for key, chars in used_chars.items():
            if not chars or key not in self.paths:
                continue
            fam, wt, _fname, _url = FONT_SPECS[key]
            text = "".join(sorted(chars))
            try:
                tt = TTFont(str(self.paths[key]))
                opts = SubsetOptions()
                opts.flavor = "woff"
                opts.layout_features = ["kern", "liga"]
                opts.desubroutinize = True
                subsetter = Subsetter(options=opts)
                subsetter.populate(text=text)
                subsetter.subset(tt)
                buf = io.BytesIO()
                tt.save(buf)
                tt.close()
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                rules.append(
                    f"@font-face{{font-family:'{fam}';font-weight:{wt};font-style:normal;"
                    f"src:url('data:font/woff;base64,{b64}') format('woff');}}"
                )
            except Exception as exc:
                print(f"[warn] subset failed for {key}: {exc}", file=sys.stderr)
        return "\n".join(rules)


class SVGDoc:
    """Helper that tracks exact characters used per font for minimal WOFF subsetting."""

    def __init__(self, width: int, height: int, fonts: FontManager) -> None:
        self.w = width
        self.h = height
        self.fonts = fonts
        self.used: dict[str, set[str]] = {k: set() for k in FONT_SPECS}
        self.defs: list[str] = []
        self.styles: list[str] = []
        self.body: list[str] = []

    def track(self, text: str, font_key: str) -> str:
        self.used.setdefault(font_key, set()).update(text)
        return esc(text)

    def measure(self, text: str, font_key: str, size: float) -> float:
        self.used.setdefault(font_key, set()).update(text)
        return self.fonts.text_width(text, font_key, size)

    def text_el(
        self,
        x: float,
        y: float,
        content: str,
        font_key: str = "bricolage-500",
        size: float = 14,
        fill: str = TEXT,
        anchor: str = "start",
        extra: str = "",
    ) -> str:
        fam, wt, _, _ = FONT_SPECS[font_key]
        fallback = "monospace" if "mono" in font_key else "system-ui,sans-serif"
        safe = self.track(content, font_key)
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-family="\'{fam}\',{fallback}" '
            f'font-weight="{wt}" font-size="{size}" text-anchor="{anchor}" {extra}>{safe}</text>'
        )

    def render(self) -> str:
        font_css = self.fonts.subset_css(self.used)
        rm_css = (
            "@media (prefers-reduced-motion: reduce){"
            "*,*::before,*::after{animation:none !important;transition:none !important;}}"
        )
        style_block = "\n".join(filter(None, [font_css, rm_css] + self.styles))
        defs_block = f"<defs>\n" + "\n".join(self.defs) + "\n</defs>" if self.defs else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img">\n'
            f"<style>\n{style_block}\n</style>\n"
            f"{defs_block}\n"
            f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" rx="18" '
            f'fill="{BG}" stroke="{BORDER}" stroke-width="1"/>\n'
            + "\n".join(self.body)
            + "\n</svg>\n"
        )


# ==============================================================================
# GITHUB GRAPHQL + ACHIEVEMENTS SCRAPER + AVATAR SAMPLER
# ==============================================================================
GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST]) {
      totalCount
    }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
            weekday
          }
        }
      }
    }
  }
}
"""


def build_sample_data(username: str) -> dict[str, Any]:
    today = dt.date.today()
    start = today - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # Sunday aligned
    weeks = []
    cur = start
    total = 0
    for w in range(53):
        days = []
        for d in range(7):
            if cur > today:
                cnt = 0
            else:
                seed = (w * 37 + d * 17 + 13) % 29
                wave = math.sin(w * 0.35 + d * 0.5)
                cnt = 0 if seed < 7 else max(1, int((seed % 11) + (wave + 1.2) * 3))
                if w == 46 and d == 3:
                    cnt = 26
                if cur >= today - dt.timedelta(days=14):
                    cnt = max(2, cnt)
            total += cnt
            days.append({"contributionCount": cnt, "date": cur.isoformat(), "weekday": d})
            cur += dt.timedelta(days=1)
        weeks.append({"contributionDays": days})
    return {
        "is_sample": True,
        "username": username,
        "created_at": "2023-06-15",
        "account_years": 3.5,
        "followers": 48,
        "stars": 142,
        "repos": 28,
        "contributed_to": 14,
        "commits": 842,
        "prs": 64,
        "issues": 51,
        "total_contributions": total,
        "weeks": weeks,
        "languages": [
            ("Python", 482000),
            ("JavaScript", 218000),
            ("TypeScript", 145000),
            ("SQL", 98000),
            ("HTML", 64000),
            ("CSS", 51000),
        ],
        "achievements": [
            {"name": "Pull Shark", "tier": "x2", "glyph": "shark"},
            {"name": "Quickdraw", "tier": "", "glyph": "bolt"},
            {"name": "YOLO", "tier": "", "glyph": "rocket"},
            {"name": "Pair Extraordinaire", "tier": "x2", "glyph": "pair"},
            {"name": "Starstruck", "tier": "", "glyph": "star"},
            {"name": "Galaxy Brain", "tier": "", "glyph": "brain"},
        ],
    }


def scrape_achievements(username: str) -> list[dict[str, str]]:
    url = f"https://github.com/{username}?tab=achievements"
    glyph_map = {
        "pull shark": "shark",
        "quickdraw": "bolt",
        "yolo": "rocket",
        "pair extraordinaire": "pair",
        "starstruck": "star",
        "galaxy brain": "brain",
        "heart on your sleeve": "heart",
        "arctic code vault": "vault",
        "public sponsor": "heart",
    }
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            html_str = resp.read().decode("utf-8", errors="ignore")
        found: list[dict[str, str]] = []
        seen: set[str] = set()
        for m in re.finditer(r'alt="Achievement:\s*([^"]+)"', html_str):
            name = m.group(1).strip()
            if name in seen:
                continue
            seen.add(name)
            snippet = html_str[m.end(): m.end() + 450]
            tier_m = re.search(r"achievement-tier-label[^>]*>\s*(x\d+)\s*<", snippet)
            tier = tier_m.group(1) if tier_m else ""
            glyph = "star"
            low = name.lower()
            for k, v in glyph_map.items():
                if k in low:
                    glyph = v
                    break
            found.append({"name": name, "tier": tier, "glyph": glyph})
        return found
    except Exception as exc:
        print(f"[warn] achievements scrape failed: {exc}", file=sys.stderr)
        return []


def fetch_github_data(username: str) -> dict[str, Any]:
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if not token:
        print("[info] GITHUB_TOKEN not set — using clearly labelled sample data.", file=sys.stderr)
        return build_sample_data(username)
    try:
        payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode()
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "profile-card-renderer/1.0",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        user = raw.get("data", {}).get("user")
        if not user:
            raise ValueError(f"GraphQL returned no user: {raw.get('errors')}")

        created = user["createdAt"][:10]
        created_dt = dt.date.fromisoformat(created)
        years = max(0.1, (dt.date.today() - created_dt).days / 365.25)

        repos_nodes = user["repositories"]["nodes"] or []
        stars = sum(r.get("stargazerCount", 0) for r in repos_nodes)
        lang_bytes: dict[str, int] = {}
        for r in repos_nodes:
            for edge in (r.get("languages", {}).get("edges") or []):
                lname = edge["node"]["name"]
                lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])
        languages = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:6]
        if not languages:
            languages = [("Python", 100)]

        cc = user["contributionsCollection"]
        cal = cc["contributionCalendar"]
        achievements = scrape_achievements(username)
        if not achievements:
            achievements = build_sample_data(username)["achievements"]

        return {
            "is_sample": False,
            "username": username,
            "created_at": created,
            "account_years": years,
            "followers": user["followers"]["totalCount"],
            "stars": stars,
            "repos": user["repositories"]["totalCount"],
            "contributed_to": user["repositoriesContributedTo"]["totalCount"],
            "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
            "prs": user["pullRequests"]["totalCount"],
            "issues": user["issues"]["totalCount"],
            "total_contributions": cal["totalContributions"],
            "weeks": cal["weeks"],
            "languages": languages,
            "achievements": achievements,
        }
    except Exception as exc:
        print(f"[warn] GitHub API failed ({exc}) — falling back to sample data.", file=sys.stderr)
        return build_sample_data(username)


def fetch_avatar(username: str) -> tuple[str, list[tuple[int, int, str]]]:
    """Returns (base64_jpeg_data_uri, ~450 circular sampled tiles (gx, gy, #RRGGBB))."""
    img: Image.Image | None = None
    url = f"https://avatars.githubusercontent.com/{username}?s=400"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "profile-card-renderer/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            img = Image.open(io.BytesIO(resp.read())).convert("RGB")
    except Exception as exc:
        print(f"[warn] avatar fetch failed ({exc}) — synthesizing geometric fallback.", file=sys.stderr)
        img = Image.new("RGB", (240, 240), (24, 26, 30))
        dr = ImageDraw.Draw(img)
        for y in range(240):
            r = int(28 + (y / 240) * 180)
            g = int(30 + (y / 240) * 90)
            b = int(34 + (1 - y / 240) * 40)
            dr.line([(0, y), (240, y)], fill=(r, g, b))
        dr.ellipse([54, 48, 186, 180], fill=(255, 138, 61))
        dr.ellipse([78, 72, 162, 156], fill=(255, 212, 92))
        dr.ellipse([98, 92, 142, 136], fill=(15, 16, 18))

    photo = img.resize((220, 220), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    photo.save(buf, format="JPEG", quality=84, optimize=True)
    b64 = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    grid = 24
    small = img.resize((grid, grid), Image.Resampling.BILINEAR)
    tiles: list[tuple[int, int, str]] = []
    center = (grid - 1) / 2.0
    rad = grid / 2.0
    for gy in range(grid):
        for gx in range(grid):
            if math.hypot(gx - center, gy - center) <= rad:
                r, g, b = small.getpixel((gx, gy))
                tiles.append((gx, gy, f"#{r:02X}{g:02X}{b:02X}"))
    return b64, tiles


def compute_streaks(weeks: list[dict[str, Any]]) -> dict[str, Any]:
    days = [d for w in weeks for d in w["contributionDays"]]
    days.sort(key=lambda x: x["date"])
    today_iso = dt.date.today().isoformat()
    active_days = [d for d in days if d["date"] <= today_iso]
    if not active_days:
        active_days = days

    longest = 0
    l_start = l_end = active_days[0]["date"]
    run = 0
    r_start = active_days[0]["date"]
    for d in active_days:
        if d["contributionCount"] > 0:
            if run == 0:
                r_start = d["date"]
            run += 1
            if run >= longest:
                longest = run
                l_start, l_end = r_start, d["date"]
        else:
            run = 0

    cur = 0
    c_end = active_days[-1]["date"]
    c_start = c_end
    idx = len(active_days) - 1
    if idx >= 0 and active_days[idx]["contributionCount"] == 0:
        idx -= 1
    if idx >= 0 and active_days[idx]["contributionCount"] > 0:
        c_end = active_days[idx]["date"]
        while idx >= 0 and active_days[idx]["contributionCount"] > 0:
            c_start = active_days[idx]["date"]
            cur += 1
            idx -= 1

    return {
        "total": sum(d["contributionCount"] for d in active_days),
        "first_date": active_days[0]["date"],
        "last_date": active_days[-1]["date"],
        "current": cur,
        "cur_start": c_start,
        "cur_end": c_end,
        "longest": longest,
        "long_start": l_start,
        "long_end": l_end,
        "all_days": active_days,
    }


def fmt_date_short(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return d.strftime("%b %d, %Y")


def icon_svg(icons: dict[str, Any], slug: str, x: float, y: float, size: float, fill: str | None = None, opacity: float = 1.0) -> str:
    ic = icons.get(slug, icons["github"])
    color = fill if fill is not None else f"#{ic['hex']}"
    sc = size / 24.0
    op = f' opacity="{opacity:.2f}"' if opacity < 0.999 else ""
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({sc:.4f})"{op}><path d="{esc(ic["path"])}" fill="{color}"/></g>'


def add_sample_pill(doc: SVGDoc, is_sample: bool) -> None:
    if not is_sample:
        return
    label = "SAMPLE DATA"
    w = doc.measure(label, "mono-400", 10) + 16
    x = doc.w - w - 18
    doc.body.append(
        f'<rect x="{x:.1f}" y="14" width="{w:.1f}" height="20" rx="10" fill="{BG_ELEV}" stroke="{TANGERINE}" stroke-width="1"/>'
    )
    doc.body.append(doc.text_el(x + w / 2, 27.5, label, "mono-400", 10, TANGERINE, "middle"))


# ==============================================================================
# CARD 1: HEADER (1280 x 410)
# ==============================================================================
def render_header(data: dict[str, Any], fonts: FontManager, icons: dict[str, Any], avatar_uri: str, tiles: list[tuple[int, int, str]]) -> str:
    doc = SVGDoc(1280, 410, fonts)
    cx, cy, r_av = 220.0, 205.0, 92.0

    doc.defs.extend([
        f'<clipPath id="avClip"><circle cx="{cx}" cy="{cy}" r="{r_av}"/></clipPath>',
        f'<linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/><stop offset="50%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="{SAGE}"/></linearGradient>',
        f'<linearGradient id="scanGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{TEXT}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{BUTTER}" stop-opacity="0.55"/>'
        f'<stop offset="100%" stop-color="{TEXT}" stop-opacity="0"/></linearGradient>',
        '<filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">'
        '<feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    ])

    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .tile { transform-box: fill-box; transform-origin: center; animation: tileCycle 14s cubic-bezier(.22,1,.36,1) infinite; }
  @keyframes tileCycle {
    0%   { transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(.2); opacity: 0; }
    16%  { transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 1; }
    28%  { transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 1; }
    35%  { opacity: 0; }
    78%  { transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 0; }
    83%  { transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 1; }
    96%  { transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(.2); opacity: 0; }
    100% { transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(.2); opacity: 0; }
  }
  .avPhoto { animation: photoCycle 14s ease-in-out infinite; }
  @keyframes photoCycle {
    0%, 22% { opacity: 0; }
    32%, 78% { opacity: 1; }
    85%, 100% { opacity: 0; }
  }
  .scanBar { animation: scanSweep 14s ease-in-out infinite; }
  @keyframes scanSweep {
    0%, 34% { transform: translateX(-140px); opacity: 0; }
    38% { opacity: 1; }
    52% { transform: translateX(220px); opacity: 1; }
    56%, 100% { transform: translateX(220px); opacity: 0; }
  }
  .spinRing { transform-origin: 220px 205px; animation: spin360 12s linear infinite; }
  @keyframes spin360 { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
  .blink { animation: blinkCur .9s steps(1) infinite; }
  @keyframes blinkCur { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
}
""")

    # 52 radial weekly contribution bars
    weeks = data["weeks"][-52:]
    wk_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    max_wk = max(wk_totals) if wk_totals else 1
    bars_svg = []
    for i, tot in enumerate(wk_totals):
        ang = (i / 52.0) * 2 * math.pi - math.pi / 2
        r0 = 116.0
        h = 5.0 + (tot / max(1, max_wk)) * 26.0
        r1 = r0 + h
        x1, y1 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)
        x2, y2 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        col = heat_color(tot, max_wk)
        bars_svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="4" stroke-linecap="round"/>'
        )
    doc.body.append("<g>" + "".join(bars_svg) + "</g>")

    # Dashed orbit track + 8 orbiting tech logos
    r_orb = 164.0
    doc.body.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r_orb}" fill="none" stroke="{BORDER}" '
        f'stroke-width="1.3" stroke-dasharray="4 6"/>'
    )
    orbit_items = []
    for idx, slug in enumerate(PROFILE["orbit_logos"][:8]):
        ang = (idx / 8.0) * 2 * math.pi
        ox = cx + r_orb * math.cos(ang)
        oy = cy + r_orb * math.sin(ang)
        counter_anim = (
            f'<animateTransform attributeName="transform" type="rotate" from="360 {ox:.1f} {oy:.1f}" '
            f'to="0 {ox:.1f} {oy:.1f}" dur="36s" repeatCount="indefinite"/>'
            if not STATIC else ""
        )
        col = darken_if_light(icons.get(slug, icons["github"])["hex"])
        orbit_items.append(
            f'<g>{counter_anim}'
            f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="14" fill="#F3EEE6" stroke="{BORDER}" stroke-width="1.5"/>'
            f'{icon_svg(icons, slug, ox - 8, oy - 8, 16, col)}'
            f'</g>'
        )
    orb_spin = (
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
        f'to="360 {cx} {cy}" dur="36s" repeatCount="indefinite"/>'
        if not STATIC else ""
    )
    doc.body.append(f"<g>{orb_spin}" + "".join(orbit_items) + "</g>")

    # Spinning gradient ring
    doc.body.append(
        f'<circle class="spinRing" cx="{cx}" cy="{cy}" r="103" fill="none" stroke="url(#ringGrad)" '
        f'stroke-width="4" stroke-dasharray="180 28 90 22" stroke-linecap="round"/>'
    )

    # Avatar backdrop + ~450 tiles + real photo + scan sweep
    doc.body.append(f'<circle cx="{cx}" cy="{cy}" r="{r_av}" fill="{BG_ELEV}"/>')
    cell = (2 * r_av) / 24.0
    x0, y0 = cx - r_av, cy - r_av
    tile_els = []
    if not STATIC:
        for i, (gx, gy, col) in enumerate(tiles):
            tx = x0 + gx * cell
            ty = y0 + gy * cell
            ang = ((gx * 73 + gy * 137 + i * 29) % 360) * math.pi / 180.0
            dist = 48 + ((gx * 19 + gy * 41) % 75)
            dx = math.cos(ang) * dist
            dy = math.sin(ang) * dist
            rot = ((i * 53) % 240) - 120
            delay = ((gx + gy) / 48.0) * 0.9
            tile_els.append(
                f'<rect class="tile" x="{tx:.1f}" y="{ty:.1f}" width="{cell+0.5:.1f}" height="{cell+0.5:.1f}" '
                f'rx="1.2" fill="{col}" style="--dx:{dx:.1f}px;--dy:{dy:.1f}px;--r:{rot}deg;animation-delay:{delay:.2f}s"/>'
            )
    doc.body.append(f'<g clip-path="url(#avClip)">')
    doc.body.append("".join(tile_els))
    doc.body.append(
        f'<image class="avPhoto" href="{avatar_uri}" x="{x0:.1f}" y="{y0:.1f}" '
        f'width="{2*r_av:.1f}" height="{2*r_av:.1f}" preserveAspectRatio="xMidYMid slice"/>'
    )
    if not STATIC:
        doc.body.append(
            f'<rect class="scanBar" x="{cx-35:.1f}" y="{y0:.1f}" width="70" height="{2*r_av:.1f}" fill="url(#scanGrad)"/>'
        )
    doc.body.append("</g>")

    # Small status bubble
    st = PROFILE["status_text"]
    st_w = doc.measure(st, "mono-400", 11) + 32
    sx, sy = cx - st_w / 2, cy + 106
    doc.body.append(
        f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{st_w:.1f}" height="26" rx="13" '
        f'fill="{BG_ELEV}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<circle cx="{sx+14:.1f}" cy="{sy+13:.1f}" r="4" fill="{SAGE}"/>'
    )
    doc.body.append(doc.text_el(sx + 24, sy + 17, st, "mono-400", 11, TEXT))

    # Right column
    rx = 445.0
    doc.body.append(doc.text_el(rx, 66, "~/github $ whoami", "mono-400", 15, TANGERINE))
    doc.body.append(doc.text_el(rx, 138, PROFILE["display_name"], "bricolage-800", 70, TEXT))

    # Monospace typewriter cycling 4 roles with tangerine block cursor
    roles = PROFILE["roles"][:4]
    role_y = 178.0
    if STATIC:
        rw = doc.measure(roles[0], "mono-400", 19)
        doc.body.append(doc.text_el(rx, role_y, roles[0], "mono-400", 19, BUTTER))
        doc.body.append(f'<rect x="{rx + rw + 5:.1f}" y="{role_y - 16:.1f}" width="10" height="20" rx="2" fill="{TANGERINE}"/>')
    else:
        seg = 4.0
        total_dur = seg * len(roles)
        for i, rtxt in enumerate(roles):
            rw = doc.measure(rtxt, "mono-400", 19)
            t0 = (i * seg) / total_dur * 100
            t1 = (i * seg + 1.1) / total_dur * 100
            t2 = (i * seg + 3.0) / total_dur * 100
            t3 = (i * seg + 3.6) / total_dur * 100
            cid = f"roleClip{i}"
            doc.defs.append(
                f'<clipPath id="{cid}"><rect x="{rx:.1f}" y="{role_y-22:.1f}" width="0" height="30">'
                f'<animate attributeName="width" dur="{total_dur:.1f}s" repeatCount="indefinite" '
                f'keyTimes="0;{t0/100:.4f};{t1/100:.4f};{t2/100:.4f};{t3/100:.4f};1" '
                f'values="0;0;{rw+2:.1f};{rw+2:.1f};0;0"/></rect></clipPath>'
            )
            doc.body.append(
                f'<g clip-path="url(#{cid})">'
                + doc.text_el(rx, role_y, rtxt, "mono-400", 19, BUTTER)
                + "</g>"
            )
        # Cursor tracking across all 4 roles
        kt = ["0"]
        vx = [f"{rx:.1f}"]
        for i, rtxt in enumerate(roles):
            rw = doc.measure(rtxt, "mono-400", 19)
            t0 = (i * seg) / total_dur
            t1 = (i * seg + 1.1) / total_dur
            t2 = (i * seg + 3.0) / total_dur
            t3 = (i * seg + 3.6) / total_dur
            kt.extend([f"{t0:.4f}", f"{t1:.4f}", f"{t2:.4f}", f"{t3:.4f}"])
            vx.extend([f"{rx:.1f}", f"{rx+rw+4:.1f}", f"{rx+rw+4:.1f}", f"{rx:.1f}"])
        kt.append("1")
        vx.append(f"{rx:.1f}")
        doc.body.append(
            f'<rect class="blink" x="{rx:.1f}" y="{role_y-16:.1f}" width="10" height="20" rx="2" fill="{TANGERINE}">'
            f'<animate attributeName="x" dur="{total_dur:.1f}s" repeatCount="indefinite" '
            f'keyTimes="{";".join(kt)}" values="{";".join(vx)}"/></rect>'
        )

    # Info lines with custom drawn icons
    info_lines = [
        ("pin", PROFILE["location"], TANGERINE),
        ("cap", PROFILE["college"], BUTTER),
        ("spark", f"Learning: {PROFILE['learning']}", SAGE),
    ]
    iy = 222.0
    for kind, val, col in info_lines:
        if kind == "pin":
            doc.body.append(
                f'<path d="M{rx+7} {iy-12}a5 5 0 0 0-5 5c0 3.7 5 8 5 8s5-4.3 5-8a5 5 0 0 0-5-5zm0 6.8a1.8 1.8 0 1 1 0-3.6 1.8 1.8 0 0 1 0 3.6z" fill="{col}"/>'
            )
        elif kind == "cap":
            doc.body.append(
                f'<path d="M{rx+7} {iy-11}l7 3.5-7 3.5-7-3.5 7-3.5zm-4.5 5v3.2c0 1.4 2 2.4 4.5 2.4s4.5-1 4.5-2.4v-3.2L{rx+7} {iy-3.8}z" fill="{col}"/>'
            )
        else:
            doc.body.append(
                f'<path d="M{rx+7} {iy-12}l1.8 4.2 4.2 1.8-4.2 1.8L{rx+7} {iy}l-1.8-4.2L{rx+1} {iy-6}l4.2-1.8z" fill="{col}"/>'
            )
        doc.body.append(doc.text_el(rx + 24, iy - 1, val, "bricolage-500", 15, MUTED))
        iy += 30.0

    # Metrics row: Followers, Stars, Repos, Yearly Contribs
    metrics = [
        ("FOLLOWERS", fmt_num(data["followers"]), TANGERINE),
        ("STARS", fmt_num(data["stars"]), BUTTER),
        ("REPOS", fmt_num(data["repos"]), SAGE),
        ("YEARLY CONTRIBS", fmt_num(data["total_contributions"]), BLUSH),
    ]
    mw, mgap = 186.0, 14.0
    for idx, (label, val, col) in enumerate(metrics):
        mx = rx + idx * (mw + mgap)
        my = 318.0
        doc.body.append(
            f'<rect x="{mx:.1f}" y="{my:.1f}" width="{mw:.1f}" height="68" rx="12" '
            f'fill="{BG_ELEV}" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="{mx+14:.1f}" y="{my+14:.1f}" width="3" height="40" rx="1.5" fill="{col}"/>'
        )
        doc.body.append(doc.text_el(mx + 26, my + 39, val, "bricolage-800", 24, TEXT))
        doc.body.append(doc.text_el(mx + 26, my + 56, label, "mono-400", 10, MUTED))

    add_sample_pill(doc, data["is_sample"])
    return doc.render()


# ==============================================================================
# CARD 2: ABOUT AS A CHAT APP (1280 x 560)
# ==============================================================================
def render_about_chat(data: dict[str, Any], fonts: FontManager, avatar_uri: str) -> str:
    doc = SVGDoc(1280, 560, fonts)
    doc.defs.append('<clipPath id="miniAv"><circle cx="48" cy="40" r="19"/></clipPath>')

    # Chat top bar
    doc.body.append(
        f'<path d="M18 1h1244a17 17 0 0 1 17 17v60H1V18A17 17 0 0 1 18 1z" fill="{BG_ELEV}"/>'
        f'<line x1="1" y1="78" x2="1279" y2="78" stroke="{BORDER}" stroke-width="1"/>'
        f'<image href="{avatar_uri}" x="29" y="21" width="38" height="38" clip-path="url(#miniAv)" preserveAspectRatio="xMidYMid slice"/>'
        f'<circle cx="62" cy="53" r="5.5" fill="{SAGE}" stroke="{BG_ELEV}" stroke-width="2"/>'
    )
    doc.body.append(doc.text_el(80, 38, PROFILE["display_name"], "bricolage-700", 18, TEXT))
    doc.body.append(doc.text_el(80, 58, "online · usually replies in a commit", "mono-400", 12, SAGE))

    # Build 8 alternating bubbles
    msgs: list[tuple[str, str]] = []
    for q, a in PROFILE["chat_pairs"][:4]:
        msgs.append(("left", q))
        msgs.append(("right", a))

    if not STATIC:
        css_parts = [
            "@media (prefers-reduced-motion: no-preference) {",
            "  .dot1{animation:bounceDot 1s ease-in-out infinite;}",
            "  .dot2{animation:bounceDot 1s ease-in-out .16s infinite;}",
            "  .dot3{animation:bounceDot 1s ease-in-out .32s infinite;}",
            "  @keyframes bounceDot{0%,80%,100%{transform:translateY(0);}40%{transform:translateY(-4px);}}",
        ]
        for i in range(len(msgs)):
            t_typ_s = i * 2.1
            t_typ_e = t_typ_s + 0.85
            p0 = (t_typ_s / 22.0) * 100
            p1 = (t_typ_e / 22.0) * 100
            p2 = (t_typ_e / 22.0) * 100 + 0.5
            css_parts.append(
                f"  .typ{i}{{animation:typShow{i} 22s linear infinite;}}"
                f"  @keyframes typShow{i}{{0%,{max(0,p0-0.2):.2f}%{{opacity:0;}}{p0:.2f}%,{p1:.2f}%{{opacity:1;}}{p2:.2f}%,100%{{opacity:0;}}}}"
                f"  .msg{i}{{animation:msgShow{i} 22s ease-out infinite;}}"
                f"  @keyframes msgShow{i}{{0%,{p1:.2f}%{{opacity:0;transform:translateY(8px);}}{min(94,p1+1.8):.2f}%,92%{{opacity:1;transform:translateY(0);}}96%,100%{{opacity:0;transform:translateY(0);}}}}"
            )
        css_parts.append("}")
        doc.styles.append("\n".join(css_parts))

    y = 100.0
    for i, (side, text) in enumerate(msgs):
        tw = doc.measure(text, "bricolage-500", 15)
        bw = min(920.0, tw + 38.0)
        bh = 42.0
        bx = 44.0 if side == "left" else 1236.0 - bw
        bg = "#1C1E22" if side == "left" else TANGERINE
        fg = TEXT if side == "left" else "#0F1012"
        stroke = BORDER if side == "left" else TANGERINE

        if not STATIC:
            tx = 44.0 if side == "left" else 1236.0 - 68.0
            dot_col = MUTED if side == "left" else "#0F1012"
            doc.body.append(
                f'<g class="typ{i}" opacity="0">'
                f'<rect x="{tx:.1f}" y="{y:.1f}" width="68" height="{bh:.1f}" rx="18" fill="{bg}" stroke="{stroke}"/>'
                f'<circle class="dot1" cx="{tx+20:.1f}" cy="{y+21:.1f}" r="3.5" fill="{dot_col}"/>'
                f'<circle class="dot2" cx="{tx+34:.1f}" cy="{y+21:.1f}" r="3.5" fill="{dot_col}"/>'
                f'<circle class="dot3" cx="{tx+48:.1f}" cy="{y+21:.1f}" r="3.5" fill="{dot_col}"/>'
                f'</g>'
            )

        doc.body.append(
            f'<g class="msg{i}">'
            f'<rect x="{bx:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="18" fill="{bg}" stroke="{stroke}"/>'
            + doc.text_el(bx + 19, y + 26.5, text, "bricolage-500", 15, fg)
            + "</g>"
        )
        y += 55.0

    return doc.render()


# ==============================================================================
# CARD 3: TECH STACK — 36 TOOLS ON 3 TILTED 3D RINGS (1280 x 470)
# ==============================================================================
def render_tech_stack(fonts: FontManager, icons: dict[str, Any]) -> str:
    doc = SVGDoc(1280, 470, fonts)

    doc.defs.extend([
        '<radialGradient id="creamBall" cx="34%" cy="28%" r="70%">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="52%" stop-color="#F2ECE2"/>'
        '<stop offset="86%" stop-color="#C8BFB0"/>'
        '<stop offset="100%" stop-color="#B7AD9E"/></radialGradient>',
        '<filter id="ballShadow" x="-35%" y="-35%" width="170%" height="170%">'
        '<feDropShadow dx="0" dy="5" stdDeviation="4" flood-color="#000000" flood-opacity="0.55"/></filter>',
    ])

    doc.body.append(doc.text_el(36, 44, "TECH STACK", "bricolage-800", 22, TEXT))
    doc.body.append(doc.text_el(196, 43, "36 tools · 3 orbital rings", "mono-400", 12, MUTED))

    centers = [(232.0, 268.0, -10.0), (640.0, 268.0, 8.0), (1048.0, 268.0, -10.0)]
    rx, ry = 158.0, 56.0
    samples = 24
    dur = 22.0

    for ridx, ring in enumerate(PROFILE["tech_rings"][:3]):
        cx, cy, tilt = centers[ridx]
        col = ring["color"]
        direction = ring["dir"]
        tools = ring["tools"][:12]

        # Ring title above ring
        doc.body.append(doc.text_el(cx, 108, ring["title"], "mono-400", 12, col, "middle"))
        doc.body.append(f'<line x1="{cx-36:.1f}" y1="118" x2="{cx+36:.1f}" y2="118" stroke="{col}" stroke-width="2" stroke-linecap="round"/>')

        # Back & front clip paths in ring-local coords (ring centered at 0,0)
        doc.defs.append(f'<clipPath id="rBack{ridx}"><rect x="-240" y="-140" width="480" height="140"/></clipPath>')
        doc.defs.append(f'<clipPath id="rFront{ridx}"><rect x="-240" y="0" width="480" height="140"/></clipPath>')

        def build_balls(layer: str) -> str:
            out = []
            for i, slug in enumerate(tools):
                base_ang = (i / len(tools)) * 2 * math.pi
                pts_t, pts_s, pts_o = [], [], []
                for s in range(samples + 1):
                    ang = base_ang + direction * (s / samples) * 2 * math.pi
                    px = rx * math.cos(ang)
                    py = ry * math.sin(ang)
                    depth = (math.sin(ang) + 1.0) / 2.0  # 0 back, 1 front
                    sc = 0.68 + depth * 0.44
                    op = 0.48 + depth * 0.52
                    pts_t.append(f"{px:.1f} {py:.1f}")
                    pts_s.append(f"{sc:.3f}")
                    pts_o.append(f"{op:.2f}")

                # Static position at index 0
                ang0 = base_ang
                px0, py0 = rx * math.cos(ang0), ry * math.sin(ang0)
                d0 = (math.sin(ang0) + 1.0) / 2.0
                if STATIC and ((layer == "back" and py0 > 0) or (layer == "front" and py0 <= 0)):
                    continue

                sc0 = 0.68 + d0 * 0.44
                op0 = 0.48 + d0 * 0.52
                ic_col = darken_if_light(icons.get(slug, icons["github"])["hex"])
                ball = (
                    '<circle cx="0" cy="0" r="19" fill="url(#creamBall)" stroke="#9B9182" stroke-width="1" filter="url(#ballShadow)"/>'
                    '<ellipse cx="-5" cy="-7" rx="6.5" ry="3.5" fill="#FFFFFF" opacity="0.72" transform="rotate(-24 -5 -7)"/>'
                    + icon_svg(icons, slug, -10, -10, 20, ic_col)
                )
                if STATIC:
                    out.append(f'<g transform="translate({px0:.1f},{py0:.1f}) scale({sc0:.3f})" opacity="{op0:.2f}">{ball}</g>')
                else:
                    out.append(
                        f'<g><animateTransform attributeName="transform" type="translate" '
                        f'values="{";".join(pts_t)}" dur="{dur}s" repeatCount="indefinite"/>'
                        f'<g><animateTransform attributeName="transform" type="scale" '
                        f'values="{";".join(pts_s)}" dur="{dur}s" repeatCount="indefinite"/>'
                        f'<g><animate attributeName="opacity" values="{";".join(pts_o)}" '
                        f'dur="{dur}s" repeatCount="indefinite"/>{ball}</g></g></g>'
                    )
            return "".join(out)

        # Ring group: back track -> back clipped balls -> center hub -> front track -> front clipped balls
        doc.body.append(f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({tilt:.1f})">')
        doc.body.append(
            f'<path d="M {-rx:.1f} 0 A {rx:.1f} {ry:.1f} 0 0 1 {rx:.1f} 0" fill="none" stroke="{BORDER}" stroke-width="2" stroke-dasharray="5 5"/>'
        )
        doc.body.append(f'<g clip-path="url(#rBack{ridx})">{build_balls("back")}</g>')
        # Center translucent hub
        doc.body.append(
            f'<ellipse cx="0" cy="0" rx="54" ry="20" fill="{BG_ELEV}" stroke="{col}" stroke-width="1.2" opacity="0.85"/>'
        )
        doc.body.append(doc.text_el(0, 4, f"{len(tools)} TOOLS", "mono-400", 11, col, "middle"))
        doc.body.append(
            f'<path d="M {rx:.1f} 0 A {rx:.1f} {ry:.1f} 0 0 1 {-rx:.1f} 0" fill="none" stroke="{col}" stroke-width="2" opacity="0.7"/>'
        )
        doc.body.append(f'<g clip-path="url(#rFront{ridx})">{build_balls("front")}</g>')
        doc.body.append("</g>")

    return doc.render()


# ==============================================================================
# CARD 4a: GITHUB STATS — ISOMETRIC 3D BARS + GOLD FLIPPING RANK COIN (630 x 340)
# ==============================================================================
def compute_rank(data: dict[str, Any]) -> str:
    score = (
        data["commits"] * 0.4
        + data["prs"] * 4
        + data["issues"] * 2
        + data["stars"] * 5
        + data["followers"] * 3
        + data["repos"] * 4
    )
    if score >= 2500:
        return "S"
    if score >= 1400:
        return "A+"
    if score >= 850:
        return "A"
    if score >= 450:
        return "A-"
    if score >= 220:
        return "B+"
    return "B"


def render_stats_card(data: dict[str, Any], fonts: FontManager) -> str:
    doc = SVGDoc(630, 340, fonts)
    doc.defs.extend([
        '<linearGradient id="goldCoin" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#FFF2B2"/><stop offset="45%" stop-color="#FFD45C"/>'
        '<stop offset="100%" stop-color="#C98A1B"/></linearGradient>',
        '<linearGradient id="goldEdge" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#9A6412"/><stop offset="100%" stop-color="#5C3A06"/></linearGradient>',
    ])

    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .coinFlip { transform-box: fill-box; transform-origin: center; animation: coinSpin 6s ease-in-out infinite; }
  @keyframes coinSpin {
    0%, 74% { transform: scaleX(1); }
    86% { transform: scaleX(0.08); }
    100% { transform: scaleX(1); }
  }
  .valPop { animation: popIn .6s ease-out both; }
  @keyframes popIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
}
""")

    doc.body.append(doc.text_el(28, 42, "GITHUB STATS", "bricolage-800", 20, TEXT))
    doc.body.append(doc.text_el(28, 60, "log-scaled isometric overview", "mono-400", 11, MUTED))

    stats = [
        ("Commits", data["commits"], TANGERINE, "#CC6420", "#FFA76A"),
        ("Stars", data["stars"], BUTTER, "#C99F2E", "#FFE48F"),
        ("PRs", data["prs"], SAGE, "#5BA361", "#B0E6B4"),
        ("Issues", data["issues"], BLUSH, "#CC6C80", "#FFC0CD"),
        ("Contrib", data["contributed_to"], "#E3A87C", "#B07A52", "#F2C7A5"),
    ]
    max_log = max(math.log10(max(1, s[1]) + 1) for s in stats) or 1.0
    base_y = 276.0
    w_iso = 22.0
    d_iso = 10.0

    # Subtle floor line
    doc.body.append(f'<line x1="28" y1="{base_y+12}" x2="432" y2="{base_y+12}" stroke="{BORDER}" stroke-width="1"/>')

    for i, (label, val, c_left, c_right, c_top) in enumerate(stats):
        bx = 64.0 + i * 78.0
        h = 24.0 + (math.log10(max(1, val) + 1) / max_log) * 145.0
        y_top = base_y - h
        # Isometric polygons
        left_pts = f"{bx-w_iso:.1f},{y_top:.1f} {bx:.1f},{y_top+d_iso:.1f} {bx:.1f},{base_y+d_iso:.1f} {bx-w_iso:.1f},{base_y:.1f}"
        right_pts = f"{bx:.1f},{y_top+d_iso:.1f} {bx+w_iso:.1f},{y_top:.1f} {bx+w_iso:.1f},{base_y:.1f} {bx:.1f},{base_y+d_iso:.1f}"
        top_pts = f"{bx:.1f},{y_top-d_iso:.1f} {bx+w_iso:.1f},{y_top:.1f} {bx:.1f},{y_top+d_iso:.1f} {bx-w_iso:.1f},{y_top:.1f}"

        left_flat = f"{bx-w_iso:.1f},{base_y:.1f} {bx:.1f},{base_y+d_iso:.1f} {bx:.1f},{base_y+d_iso:.1f} {bx-w_iso:.1f},{base_y:.1f}"
        right_flat = f"{bx:.1f},{base_y+d_iso:.1f} {bx+w_iso:.1f},{base_y:.1f} {bx+w_iso:.1f},{base_y:.1f} {bx:.1f},{base_y+d_iso:.1f}"
        top_flat = f"{bx:.1f},{base_y-d_iso:.1f} {bx+w_iso:.1f},{base_y:.1f} {bx:.1f},{base_y+d_iso:.1f} {bx-w_iso:.1f},{base_y:.1f}"

        delay = 0.12 * i
        if STATIC:
            doc.body.append(
                f'<polygon points="{left_pts}" fill="{c_left}"/>'
                f'<polygon points="{right_pts}" fill="{c_right}"/>'
                f'<polygon points="{top_pts}" fill="{c_top}"/>'
            )
        else:
            doc.body.append(
                f'<polygon points="{left_pts}" fill="{c_left}">'
                f'<animate attributeName="points" from="{left_flat}" to="{left_pts}" begin="{delay:.2f}s" dur="0.9s" fill="freeze"/></polygon>'
                f'<polygon points="{right_pts}" fill="{c_right}">'
                f'<animate attributeName="points" from="{right_flat}" to="{right_pts}" begin="{delay:.2f}s" dur="0.9s" fill="freeze"/></polygon>'
                f'<polygon points="{top_pts}" fill="{c_top}">'
                f'<animate attributeName="points" from="{top_flat}" to="{top_pts}" begin="{delay:.2f}s" dur="0.9s" fill="freeze"/></polygon>'
            )

        doc.body.append(
            doc.text_el(bx, y_top - 18, fmt_num(val), "bricolage-700", 14, TEXT, "middle",
                        f'class="valPop" style="animation-delay:{delay+0.4:.2f}s"')
        )
        doc.body.append(doc.text_el(bx, base_y + 34, label, "mono-400", 11, MUTED, "middle"))

    # Gold 3D rank coin
    rank = compute_rank(data)
    cx, cy = 534.0, 178.0
    doc.body.append(f'<ellipse cx="{cx}" cy="{cy+82}" rx="46" ry="9" fill="#000000" opacity="0.5"/>')
    doc.body.append('<g class="coinFlip">')
    doc.body.append(
        f'<circle cx="{cx+5}" cy="{cy}" r="56" fill="url(#goldEdge)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="56" fill="url(#goldCoin)" stroke="#FFF4C2" stroke-width="2"/>'
        f'<circle cx="{cx}" cy="{cy}" r="45" fill="none" stroke="#9A6412" stroke-width="1.5" stroke-dasharray="4 3"/>'
    )
    doc.body.append(doc.text_el(cx, cy + 16, rank, "bricolage-800", 44, "#2B1B04", "middle"))
    doc.body.append("</g>")
    doc.body.append(doc.text_el(cx, cy + 108, "PROFILE RANK", "mono-400", 11, BUTTER, "middle"))

    add_sample_pill(doc, data["is_sample"])
    return doc.render()


# ==============================================================================
# CARD 4b: MOST USED LANGUAGES — TILTED 3D DONUT (630 x 340)
# ==============================================================================
def render_languages_card(data: dict[str, Any], fonts: FontManager) -> str:
    doc = SVGDoc(630, 340, fonts)

    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .sliceDrop { animation: dropIn .8s cubic-bezier(.22,1,.36,1) both; }
  @keyframes dropIn { from { transform: translateY(-28px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
  .topLift { animation: liftTop 5s ease-in-out infinite; }
  @keyframes liftTop { 0%, 25%, 100% { transform: translateY(0); } 55%, 75% { transform: translateY(-10px); } }
}
""")

    doc.body.append(doc.text_el(28, 42, "MOST USED LANGUAGES", "bricolage-800", 20, TEXT))
    doc.body.append(doc.text_el(28, 60, "by repository bytes", "mono-400", 11, MUTED))

    langs = data["languages"][:6]
    total_b = sum(b for _, b in langs) or 1
    cx, cy = 185.0, 184.0
    rx, ry = 114.0, 64.0
    irx, iry = 58.0, 32.0
    depth = 22.0

    # Compute angles starting at -20 deg so top language sits prominently at front-right
    slices = []
    ang = -0.35
    for idx, (name, sz) in enumerate(langs):
        frac = sz / total_b
        sweep = max(0.08, frac * 2 * math.pi)
        col = LANG_PALETTE[idx % len(LANG_PALETTE)]
        slices.append((idx, name, frac * 100.0, ang, ang + sweep, col))
        ang += sweep

    def pt(a: float, rx_: float, ry_: float, dy: float = 0.0) -> tuple[float, float]:
        return cx + rx_ * math.cos(a), cy + ry_ * math.sin(a) + dy

    def darker(hex_c: str) -> str:
        h = hex_c.lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return f"#{int(r*0.62):02X}{int(g*0.62):02X}{int(b*0.62):02X}"

    doc.body.append(f'<ellipse cx="{cx}" cy="{cy+depth+12}" rx="{rx+6}" ry="{ry+4}" fill="#000000" opacity="0.42"/>')

    # Draw slices (back-most first using midpoint sin)
    ordered = sorted(slices, key=lambda s: math.sin((s[3] + s[4]) / 2.0))
    for idx, name, pct, a0, a1, col in ordered:
        dcol = darker(col)
        large = 1 if (a1 - a0) > math.pi else 0
        x0, y0 = pt(a0, rx, ry)
        x1, y1 = pt(a1, rx, ry)
        ix0, iy0 = pt(a0, irx, iry)
        ix1, iy1 = pt(a1, irx, iry)

        # Outer extruded wall (segment visible on front half sin > 0)
        wall_svg = ""
        steps = max(4, int((a1 - a0) / 0.18))
        for k in range(steps):
            sa = a0 + (a1 - a0) * (k / steps)
            sb = a0 + (a1 - a0) * ((k + 1) / steps)
            if math.sin((sa + sb) / 2.0) >= -0.05:
                px0, py0 = pt(sa, rx, ry)
                px1, py1 = pt(sb, rx, ry)
                wall_svg += (
                    f'<path d="M {px0:.1f} {py0:.1f} L {px1:.1f} {py1:.1f} '
                    f'L {px1:.1f} {py1+depth:.1f} L {px0:.1f} {py0+depth:.1f} Z" fill="{dcol}"/>'
                )
        # Inner wall visible on back half (sin < 0)
        for k in range(steps):
            sa = a0 + (a1 - a0) * (k / steps)
            sb = a0 + (a1 - a0) * ((k + 1) / steps)
            if math.sin((sa + sb) / 2.0) <= 0.05:
                px0, py0 = pt(sa, irx, iry)
                px1, py1 = pt(sb, irx, iry)
                wall_svg += (
                    f'<path d="M {px0:.1f} {py0:.1f} L {px1:.1f} {py1:.1f} '
                    f'L {px1:.1f} {py1+depth:.1f} L {px0:.1f} {py0+depth:.1f} Z" fill="{dcol}" opacity="0.8"/>'
                )

        top_path = (
            f"M {x0:.1f} {y0:.1f} A {rx:.1f} {ry:.1f} 0 {large} 1 {x1:.1f} {y1:.1f} "
            f"L {ix1:.1f} {iy1:.1f} A {irx:.1f} {iry:.1f} 0 {large} 0 {ix0:.1f} {iy0:.1f} Z"
        )
        cls = "topLift" if idx == 0 else "sliceDrop"
        delay = "" if idx == 0 else f' style="animation-delay:{idx*0.1:.2f}s"'
        doc.body.append(
            f'<g class="{cls}"{delay}>{wall_svg}<path d="{top_path}" fill="{col}" stroke="{BG}" stroke-width="1"/></g>'
        )

    # Legend on the right
    lx, ly = 356.0, 108.0
    for idx, name, pct, _a0, _a1, col in slices:
        doc.body.append(f'<circle cx="{lx}" cy="{ly-4}" r="5" fill="{col}"/>')
        doc.body.append(doc.text_el(lx + 14, ly, name, "bricolage-700", 14, TEXT))
        doc.body.append(doc.text_el(600, ly, f"{pct:.1f}%", "mono-400", 12, MUTED, "end"))
        bar_w = max(8.0, (pct / 100.0) * 230.0)
        doc.body.append(
            f'<rect x="{lx+14:.1f}" y="{ly+7:.1f}" width="230" height="4" rx="2" fill="{BORDER}"/>'
            f'<rect x="{lx+14:.1f}" y="{ly+7:.1f}" width="{bar_w:.1f}" height="4" rx="2" fill="{col}"/>'
        )
        ly += 36.0

    add_sample_pill(doc, data["is_sample"])
    return doc.render()


# ==============================================================================
# CARD 5: STREAK CARD (1280 x 220)
# ==============================================================================
def render_streak_card(data: dict[str, Any], streaks: dict[str, Any], fonts: FontManager) -> str:
    doc = SVGDoc(1280, 220, fonts)
    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .flame { transform-box: fill-box; transform-origin: center bottom; animation: flicker 1.6s ease-in-out infinite; }
  @keyframes flicker {
    0%, 100% { transform: scale(1, 1) rotate(-2deg); }
    50% { transform: scale(1.08, 1.14) rotate(2deg); }
  }
  .ringProg { animation: drawRing 1.6s ease-out forwards; }
  @keyframes drawRing { from { stroke-dashoffset: 314; } to { stroke-dashoffset: var(--off); } }
}
""")

    # Dividers
    doc.body.append(
        f'<line x1="426" y1="34" x2="426" y2="186" stroke="{BORDER}" stroke-width="1"/>'
        f'<line x1="854" y1="34" x2="854" y2="186" stroke="{BORDER}" stroke-width="1"/>'
    )

    # Col 1: Total Contributions
    doc.body.append(doc.text_el(213, 98, fmt_num(streaks["total"]), "bricolage-800", 48, TEXT, "middle"))
    doc.body.append(doc.text_el(213, 130, "Total Contributions", "bricolage-700", 16, BUTTER, "middle"))
    doc.body.append(
        doc.text_el(213, 156, f"{fmt_date_short(streaks['first_date'])} – Present", "mono-400", 12, MUTED, "middle")
    )

    # Col 2: Current Streak with animated flame + progress ring
    cx, cy, rad = 640.0, 96.0, 50.0
    circ = 2 * math.pi * rad
    ratio = min(1.0, streaks["current"] / max(1, streaks["longest"]))
    offset = circ * (1.0 - max(0.15, ratio))
    doc.body.append(
        f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="none" stroke="{BORDER}" stroke-width="6"/>'
        f'<circle class="ringProg" cx="{cx}" cy="{cy}" r="{rad}" fill="none" stroke="{TANGERINE}" '
        f'stroke-width="6" stroke-linecap="round" stroke-dasharray="{circ:.1f}" '
        f'stroke-dashoffset="{offset:.1f}" style="--off:{offset:.1f}" transform="rotate(-90 {cx} {cy})"/>'
    )
    # Animated flame at top of ring
    doc.body.append(
        f'<g class="flame" transform="translate({cx},{cy-rad-2})">'
        f'<circle cx="0" cy="0" r="14" fill="{BG}"/>'
        f'<path d="M0 -13 C5 -7 9 -2 8 4 C7 9 4 11 0 11 C-4 11 -7 9 -8 4 C-9 -1 -4 -6 0 -13 Z" fill="{TANGERINE}"/>'
        f'<path d="M0 -5 C3 -1 4 2 4 5 C3 8 2 9 0 9 C-2 9 -3 8 -4 5 C-4 2 -2 -1 0 -5 Z" fill="{BUTTER}"/>'
        f'</g>'
    )
    doc.body.append(doc.text_el(cx, cy + 12, str(streaks["current"]), "bricolage-800", 36, TEXT, "middle"))
    doc.body.append(doc.text_el(cx, 174, "Current Streak", "bricolage-700", 16, TANGERINE, "middle"))
    cur_rng = f"{fmt_date_short(streaks['cur_start'])} – {fmt_date_short(streaks['cur_end'])}" if streaks["current"] else "No active streak"
    doc.body.append(doc.text_el(cx, 196, cur_rng, "mono-400", 11, MUTED, "middle"))

    # Col 3: Longest Streak
    doc.body.append(doc.text_el(1067, 98, str(streaks["longest"]), "bricolage-800", 48, TEXT, "middle"))
    doc.body.append(doc.text_el(1067, 130, "Longest Streak", "bricolage-700", 16, SAGE, "middle"))
    doc.body.append(
        doc.text_el(1067, 156, f"{fmt_date_short(streaks['long_start'])} – {fmt_date_short(streaks['long_end'])}", "mono-400", 12, MUTED, "middle")
    )

    add_sample_pill(doc, data["is_sample"])
    return doc.render()


# ==============================================================================
# CARD 6: CONTRIBUTION TETRIS + GANTRY CRANE (1280 x 340)
# ==============================================================================
def render_tetris_card(data: dict[str, Any], fonts: FontManager) -> str:
    doc = SVGDoc(1280, 340, fonts)
    weeks = data["weeks"][-53:]
    all_counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    max_c = max(all_counts) if all_counts else 1

    gx0, gy0 = 76.0, 128.0
    cell, gap = 18.0, 4.0
    step = cell + gap
    grid_w = len(weeks) * step - gap
    today_iso = dt.date.today().isoformat()

    # Find busiest day
    busiest = (0, 0, 0, "")
    for wi, w in enumerate(weeks):
        for di, d in enumerate(w["contributionDays"]):
            if d["contributionCount"] > busiest[2]:
                busiest = (wi, di, d["contributionCount"], d["date"])

    doc.defs.extend([
        f'<linearGradient id="sweepGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{TEXT}" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="{BUTTER}" stop-opacity="0.45"/>'
        f'<stop offset="100%" stop-color="{TEXT}" stop-opacity="0"/></linearGradient>',
    ])

    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .tcell { transform-box: fill-box; transform-origin: center; animation: tetrisDrop 16s cubic-bezier(.22,1,.36,1) infinite; }
  @keyframes tetrisDrop {
    0% { transform: translateY(-76px); opacity: 0; }
    6% { transform: translateY(3px); opacity: 1; }
    9% { transform: translateY(0px); opacity: 1; }
    82% { transform: translateY(0px) scale(1); opacity: 1; }
    89% { transform: scale(1.22); opacity: 1; }
    94%, 100% { transform: scale(0); opacity: 0; }
  }
  .craneX { animation: craneMove 16s linear infinite; }
  @keyframes craneMove {
    0% { transform: translateX(0px); }
    56% { transform: translateX(1144px); }
    86% { transform: translateX(1144px); }
    98%, 100% { transform: translateX(0px); }
  }
  .sweepMask { animation: sweepPass 16s linear infinite; }
  @keyframes sweepPass {
    0%, 58% { transform: translateX(-160px); opacity: 0; }
    62% { opacity: 1; }
    78% { transform: translateX(1240px); opacity: 1; }
    82%, 100% { transform: translateX(1240px); opacity: 0; }
  }
  .todayPulse { transform-box: fill-box; transform-origin: center; animation: pulseRing 2s ease-in-out infinite; }
  @keyframes pulseRing { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.32); opacity: 0.4; } }
}
""")

    doc.body.append(doc.text_el(32, 42, "CONTRIBUTION TETRIS", "bricolage-800", 20, TEXT))
    doc.body.append(
        doc.text_el(268, 41, f"{fmt_num(data['total_contributions'])} contributions in the last year", "mono-400", 12, MUTED)
    )

    # Gantry crane rail above grid
    rail_y = 74.0
    doc.body.append(
        f'<rect x="{gx0-8:.1f}" y="{rail_y:.1f}" width="{grid_w+16:.1f}" height="5" rx="2.5" fill="{BORDER}"/>'
        f'<line x1="{gx0-8:.1f}" y1="{rail_y+2.5:.1f}" x2="{gx0+grid_w+8:.1f}" y2="{rail_y+2.5:.1f}" stroke="{BUTTER}" stroke-width="1" stroke-dasharray="6 6" opacity="0.5"/>'
    )
    # Crane trolley + cable + claw holding a block
    cx0 = gx0 + cell / 2
    doc.body.append(
        f'<g class="craneX" transform="translate({1144 if STATIC else 0},0)">'
        f'<rect x="{cx0-14:.1f}" y="{rail_y-8:.1f}" width="28" height="14" rx="4" fill="{BUTTER}" stroke="#0F1012" stroke-width="1.5"/>'
        f'<circle cx="{cx0-8:.1f}" cy="{rail_y+6:.1f}" r="2.5" fill="{TEXT}"/>'
        f'<circle cx="{cx0+8:.1f}" cy="{rail_y+6:.1f}" r="2.5" fill="{TEXT}"/>'
        f'<line x1="{cx0:.1f}" y1="{rail_y+6:.1f}" x2="{cx0:.1f}" y2="{rail_y+24:.1f}" stroke="{MUTED}" stroke-width="1.6"/>'
        f'<path d="M {cx0-8:.1f} {rail_y+28:.1f} L {cx0:.1f} {rail_y+22:.1f} L {cx0+8:.1f} {rail_y+28:.1f}" fill="none" stroke="{BUTTER}" stroke-width="2" stroke-linecap="round"/>'
        f'<rect x="{cx0-6:.1f}" y="{rail_y+27:.1f}" width="12" height="12" rx="2.5" fill="{TANGERINE}"/>'
        f'</g>'
    )

    # Month labels
    last_month = ""
    for wi, w in enumerate(weeks):
        if not w["contributionDays"]:
            continue
        m = dt.date.fromisoformat(w["contributionDays"][0]["date"]).strftime("%b")
        if m != last_month and wi < len(weeks) - 1:
            doc.body.append(doc.text_el(gx0 + wi * step, gy0 - 10, m, "mono-400", 11, MUTED))
            last_month = m

    # Weekday labels
    for wd, lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        doc.body.append(doc.text_el(gx0 - 12, gy0 + wd * step + 13, lbl, "mono-400", 11, MUTED, "end"))

    # Grid squares + mask geometry
    mask_rects = []
    cells_svg = []
    today_pos = None
    for wi, w in enumerate(weeks):
        col_delay = (wi / max(1, len(weeks))) * 8.6
        for di, d in enumerate(w["contributionDays"]):
            x = gx0 + wi * step
            y = gy0 + di * step
            col = heat_color(d["contributionCount"], max_c)
            mask_rects.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="4" fill="#FFFFFF"/>')
            if STATIC:
                cells_svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="4" fill="{col}"/>')
            else:
                delay = col_delay + (6 - di) * 0.04
                cells_svg.append(
                    f'<rect class="tcell" x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" '
                    f'rx="4" fill="{col}" style="animation-delay:{delay:.2f}s"/>'
                )
            if d["date"] == today_iso:
                today_pos = (x, y)

    doc.defs.append('<mask id="gridMask">' + "".join(mask_rects) + "</mask>")
    doc.body.append("<g>" + "".join(cells_svg) + "</g>")

    if not STATIC:
        doc.body.append(
            f'<g mask="url(#gridMask)">'
            f'<rect class="sweepMask" x="{gx0:.1f}" y="{gy0:.1f}" width="140" height="{7*step}" fill="url(#sweepGrad)"/>'
            f'</g>'
        )

    # Today pulsing outline
    if today_pos:
        tx, ty = today_pos
        doc.body.append(
            f'<rect class="todayPulse" x="{tx-2:.1f}" y="{ty-2:.1f}" width="{cell+4}" height="{cell+4}" '
            f'rx="5" fill="none" stroke="{BUTTER}" stroke-width="2"/>'
        )

    # Busiest day tooltip
    b_wi, b_di, b_cnt, b_date = busiest
    if b_cnt > 0:
        bx = gx0 + b_wi * step + cell / 2
        by = gy0 + b_di * step
        tip = f"Peak: {b_cnt} on {b_date[5:]}"
        tw = doc.measure(tip, "mono-400", 11) + 18
        tx = max(gx0, min(1248 - tw, bx - tw / 2))
        ty = gy0 + 7 * step + 10
        doc.body.append(
            f'<rect x="{bx-cell/2-1:.1f}" y="{by-1:.1f}" width="{cell+2}" height="{cell+2}" rx="4" fill="none" stroke="{TEXT}" stroke-width="1.5"/>'
            f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="24" rx="7" fill="{BG_ELEV}" stroke="{TANGERINE}" stroke-width="1.2"/>'
        )
        doc.body.append(doc.text_el(tx + tw / 2, ty + 15.5, tip, "mono-400", 11, TANGERINE, "middle"))

    # Less-to-More legend
    lx = 1044.0
    ly = 304.0
    doc.body.append(doc.text_el(lx - 8, ly + 12, "Less", "mono-400", 11, MUTED, "end"))
    for idx, col in enumerate(HEAT):
        doc.body.append(f'<rect x="{lx + idx*20:.1f}" y="{ly:.1f}" width="14" height="14" rx="3" fill="{col}"/>')
    doc.body.append(doc.text_el(lx + len(HEAT) * 20 + 6, ly + 12, "More", "mono-400", 11, MUTED))

    add_sample_pill(doc, data["is_sample"])
    return doc.render()


# ==============================================================================
# CARD 7: CONTRIBUTION ACTIVITY 60 DAYS — 3D EXTRUDED RIBBON (1280 x 320)
# ==============================================================================
def render_activity_ribbon(data: dict[str, Any], streaks: dict[str, Any], fonts: FontManager) -> str:
    doc = SVGDoc(1280, 320, fonts)
    days = streaks["all_days"][-60:]
    if len(days) < 2:
        days = [{"date": dt.date.today().isoformat(), "contributionCount": 1}] * 60
    max_v = max(d["contributionCount"] for d in days) or 1

    doc.defs.extend([
        f'<linearGradient id="ribbonFront" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}" stop-opacity="0.95"/>'
        f'<stop offset="100%" stop-color="{BG_ELEV}" stop-opacity="0.85"/></linearGradient>',
        '<filter id="dotGlow" x="-80%" y="-80%" width="260%" height="260%">'
        '<feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    ])

    doc.body.append(doc.text_el(32, 42, "CONTRIBUTION ACTIVITY · LAST 60 DAYS", "bricolage-800", 20, TEXT))
    doc.body.append(doc.text_el(32, 60, "3D extruded activity ridge", "mono-400", 11, MUTED))

    x_start, x_end = 74.0, 1190.0
    base_y = 266.0
    dx_iso, dy_iso = 26.0, -22.0
    max_h = 152.0

    # Isometric floor grid
    grid_svg = []
    for k in range(5):
        fy = base_y - k * 14
        grid_svg.append(
            f'<line x1="{x_start+k*8:.1f}" y1="{fy:.1f}" x2="{x_end+dx_iso+k*8:.1f}" y2="{fy:.1f}" '
            f'stroke="{BORDER}" stroke-width="1" opacity="0.6"/>'
        )
    for idx in range(0, 60, 10):
        px = x_start + (idx / 59.0) * (x_end - x_start)
        grid_svg.append(
            f'<line x1="{px:.1f}" y1="{base_y:.1f}" x2="{px+dx_iso+24:.1f}" y2="{base_y-56:.1f}" '
            f'stroke="{BORDER}" stroke-width="1" opacity="0.5"/>'
        )
        doc.body.append(doc.text_el(px, base_y + 22, days[idx]["date"][5:], "mono-400", 10, MUTED, "middle"))
    doc.body.append(doc.text_el(x_end, base_y + 22, days[-1]["date"][5:], "mono-400", 10, MUTED, "middle"))
    doc.body.append("<g>" + "".join(grid_svg) + "</g>")

    # Compute ridge points
    front_top = []
    back_top = []
    peak_i = 0
    for i, d in enumerate(days):
        px = x_start + (i / max(1, len(days) - 1)) * (x_end - x_start)
        h = 8.0 + (d["contributionCount"] / max_v) * max_h
        py = base_y - h
        front_top.append((px, py, d["contributionCount"]))
        back_top.append((px + dx_iso, py + dy_iso))
        if d["contributionCount"] >= days[peak_i]["contributionCount"]:
            peak_i = i

    def lerp_hex(c1: str, c2: str, t: float) -> str:
        t = max(0.0, min(1.0, t))
        r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
        r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
        return f"#{int(r1+(r2-r1)*t):02X}{int(g1+(g2-g1)*t):02X}{int(b1+(b2-b1)*t):02X}"

    # Roof quads shaded butter -> tangerine by height
    roof_svg = []
    for i in range(len(front_top) - 1):
        x0, y0, v0 = front_top[i]
        x1, y1, v1 = front_top[i + 1]
        bx0, by0 = back_top[i]
        bx1, by1 = back_top[i + 1]
        t = ((v0 + v1) / 2.0) / max_v
        col = lerp_hex(TANGERINE, BUTTER, t)
        roof_svg.append(
            f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {bx1:.1f},{by1:.1f} {bx0:.1f},{by0:.1f}" '
            f'fill="{col}" stroke="{col}" stroke-width="0.6"/>'
        )

    # Front face polygon
    ridge_path = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y, _ in front_top)
    front_poly = ridge_path + f" L {x_end:.1f} {base_y:.1f} L {x_start:.1f} {base_y:.1f} Z"

    if STATIC:
        doc.body.append("<g>" + "".join(roof_svg) + f'<path d="{front_poly}" fill="url(#ribbonFront)"/></g>')
    else:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .ribbonRise { transform-origin: 640px 266px; animation: riseUp 1.3s cubic-bezier(.22,1,.36,1) both; }
  @keyframes riseUp { from { transform: scaleY(0.05); opacity: 0.2; } to { transform: scaleY(1); opacity: 1; } }
}
""")
        doc.body.append(
            '<g class="ribbonRise">' + "".join(roof_svg)
            + f'<path d="{front_poly}" fill="url(#ribbonFront)"/>'
            + f'<path d="{ridge_path}" fill="none" stroke="{BUTTER}" stroke-width="2"/>'
            + "</g>"
        )
        # Dot riding the ridge via SMIL animateMotion
        doc.body.append(
            f'<circle r="5.5" fill="{BUTTER}" stroke="{BG}" stroke-width="1.5" filter="url(#dotGlow)">'
            f'<animateMotion dur="9s" repeatCount="indefinite" path="{ridge_path}"/></circle>'
        )

    # Peak tag
    px, py, pv = front_top[peak_i]
    ptxt = f"Peak {pv} ({days[peak_i]['date'][5:]})"
    pw = doc.measure(ptxt, "mono-400", 11) + 18
    tx = max(40.0, min(1240.0 - pw, px - pw / 2))
    ty = max(68.0, py - 42.0)
    doc.body.append(
        f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{ty+24:.1f}" stroke="{BUTTER}" stroke-width="1.2" stroke-dasharray="3 3"/>'
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{BUTTER}"/>'
        f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{pw:.1f}" height="24" rx="7" fill="{BG_ELEV}" stroke="{BUTTER}" stroke-width="1.2"/>'
    )
    doc.body.append(doc.text_el(tx + pw / 2, ty + 15.5, ptxt, "mono-400", 11, BUTTER, "middle"))

    add_sample_pill(doc, data["is_sample"])
    return doc.render()


# ==============================================================================
# CARD 8: TROPHY CABINET — 7 AUTO-RANKED 3D METAL TROPHIES (1280 x 320)
# ==============================================================================
def render_trophy_cabinet(data: dict[str, Any], fonts: FontManager) -> str:
    doc = SVGDoc(1280, 320, fonts)

    metals = {
        "gold": ("#FFF3BA", "#FFD45C", "#B87A14", "#FFD45C"),
        "silver": ("#FFFFFF", "#CFD4DC", "#6D7580", "#D7DCE3"),
        "bronze": ("#FFD6B8", "#D98A54", "#7D431D", "#FF8A3D"),
    }
    for name, (c1, c2, c3, _acc) in metals.items():
        if STATIC:
            doc.defs.append(
                f'<linearGradient id="m_{name}" x1="0%" y1="0%" x2="100%" y2="0%">'
                f'<stop offset="0%" stop-color="{c3}"/><stop offset="38%" stop-color="{c1}"/>'
                f'<stop offset="68%" stop-color="{c2}"/><stop offset="100%" stop-color="{c3}"/></linearGradient>'
            )
        else:
            doc.defs.append(
                f'<linearGradient id="m_{name}" x1="-100%" y1="0%" x2="100%" y2="0%" spreadMethod="reflect">'
                f'<stop offset="0%" stop-color="{c3}"/><stop offset="35%" stop-color="{c1}"/>'
                f'<stop offset="65%" stop-color="{c2}"/><stop offset="100%" stop-color="{c3}"/>'
                f'<animate attributeName="x1" values="-100%;100%" dur="4.5s" repeatCount="indefinite"/>'
                f'<animate attributeName="x2" values="100%;300%" dur="4.5s" repeatCount="indefinite"/></linearGradient>'
            )

    doc.defs.append(
        '<linearGradient id="spotGrad" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#FFD45C" stop-opacity="0.16"/>'
        '<stop offset="100%" stop-color="#FFD45C" stop-opacity="0"/></linearGradient>'
    )

    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .tFloat { animation: floatCup 3.6s ease-in-out infinite; }
  @keyframes floatCup { 0%,100% { transform: translateY(0px); } 50% { transform: translateY(-7px); } }
}
""")

    doc.body.append(doc.text_el(32, 42, "TROPHY CABINET", "bricolage-800", 20, TEXT))
    doc.body.append(doc.text_el(222, 41, "auto-ranked gold · silver · bronze", "mono-400", 12, MUTED))

    specs = [
        ("Commits", data["commits"], 250, 750, 1500),
        ("Stars", data["stars"], 25, 100, 300),
        ("PRs", data["prs"], 15, 50, 120),
        ("Repos", data["repos"], 10, 25, 50),
        ("Followers", data["followers"], 15, 50, 150),
        ("Issues", data["issues"], 15, 45, 100),
        ("Years", round(data["account_years"], 1), 1, 3, 5),
    ]

    col_w = 1216.0 / 7.0
    for idx, (label, val, t_silver, t_gold, t_max) in enumerate(specs):
        cx = 32.0 + col_w * (idx + 0.5)
        if val >= t_gold:
            metal, rank, prog = "gold", "S", min(1.0, val / t_max)
        elif val >= t_silver:
            metal, rank, prog = "silver", "A", min(1.0, val / t_gold)
        else:
            metal, rank, prog = "bronze", "B", min(1.0, val / max(1, t_silver))
        acc = metals[metal][3]

        # Spotlight cone
        doc.body.append(
            f'<polygon points="{cx-16:.1f},64 {cx+16:.1f},64 {cx+54:.1f},230 {cx-54:.1f},230" fill="url(#spotGrad)"/>'
        )
        # 3D Pedestal
        py = 216.0
        doc.body.append(
            f'<polygon points="{cx-44:.1f},{py:.1f} {cx:.1f},{py-10:.1f} {cx+44:.1f},{py:.1f} {cx:.1f},{py+10:.1f}" fill="#26292E"/>'
            f'<polygon points="{cx-44:.1f},{py:.1f} {cx:.1f},{py+10:.1f} {cx:.1f},{py+26:.1f} {cx-44:.1f},{py+16:.1f}" fill="#181A1E"/>'
            f'<polygon points="{cx:.1f},{py+10:.1f} {cx+44:.1f},{py:.1f} {cx+44:.1f},{py+16:.1f} {cx:.1f},{py+26:.1f}" fill="#111316"/>'
        )
        # Floating 3D metal trophy cup
        ty = 114.0
        delay = f' style="animation-delay:{idx*0.25:.2f}s"' if not STATIC else ""
        doc.body.append(
            f'<g class="tFloat"{delay}>'
            f'<path d="M {cx-24:.1f} {ty+6:.1f} C {cx-38:.1f} {ty+6:.1f} {cx-38:.1f} {ty+34:.1f} {cx-20:.1f} {ty+36:.1f}" '
            f'fill="none" stroke="url(#m_{metal})" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M {cx+24:.1f} {ty+6:.1f} C {cx+38:.1f} {ty+6:.1f} {cx+38:.1f} {ty+34:.1f} {cx+20:.1f} {ty+36:.1f}" '
            f'fill="none" stroke="url(#m_{metal})" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M {cx-26:.1f} {ty:.1f} L {cx+26:.1f} {ty:.1f} L {cx+20:.1f} {ty+44:.1f} '
            f'C {cx+18:.1f} {ty+56:.1f} {cx-18:.1f} {ty+56:.1f} {cx-20:.1f} {ty+44:.1f} Z" fill="url(#m_{metal})"/>'
            f'<rect x="{cx-6:.1f}" y="{ty+53:.1f}" width="12" height="18" fill="url(#m_{metal})"/>'
            f'<rect x="{cx-18:.1f}" y="{ty+70:.1f}" width="36" height="8" rx="3" fill="url(#m_{metal})"/>'
            + doc.text_el(cx, ty + 34, rank, "bricolage-800", 22, "#1C1408", "middle")
            + "</g>"
        )

        # Label, metric, progress bar
        vstr = f"{val}y" if label == "Years" else fmt_num(int(val))
        doc.body.append(doc.text_el(cx, 260, label, "bricolage-700", 13, TEXT, "middle"))
        doc.body.append(doc.text_el(cx, 276, vstr, "mono-400", 11, acc, "middle"))
        bw = 104.0
        doc.body.append(
            f'<rect x="{cx-bw/2:.1f}" y="286" width="{bw}" height="5" rx="2.5" fill="{BORDER}"/>'
            f'<rect x="{cx-bw/2:.1f}" y="286" width="{max(6.0, bw*prog):.1f}" height="5" rx="2.5" fill="{acc}"/>'
        )

    add_sample_pill(doc, data["is_sample"])
    return doc.render()


# ==============================================================================
# CARD 9: GITHUB ACHIEVEMENTS — HEXAGON BADGES (1280 x 250)
# ==============================================================================
def render_achievements_card(data: dict[str, Any], fonts: FontManager) -> str:
    doc = SVGDoc(1280, 250, fonts)

    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .hexBadge { transform-box: fill-box; transform-origin: center; animation: hexFlip 9s ease-in-out infinite; }
  @keyframes hexFlip {
    0%, 78% { transform: scaleX(1); }
    88% { transform: scaleX(0.08); }
    100% { transform: scaleX(1); }
  }
}
""")

    doc.body.append(doc.text_el(32, 42, "GITHUB ACHIEVEMENTS", "bricolage-800", 20, TEXT))
    doc.body.append(doc.text_el(268, 41, "earned badges & tiers", "mono-400", 12, MUTED))

    achs = data["achievements"][:6]
    accents = [TANGERINE, BUTTER, SAGE, BLUSH, TANGERINE, BUTTER]
    slot_w = 1216.0 / max(1, len(achs))

    def hex_points(cx: float, cy: float, r: float) -> str:
        pts = []
        for k in range(6):
            a = math.radians(60 * k - 30)
            pts.append(f"{cx + r*math.cos(a):.1f},{cy + r*math.sin(a):.1f}")
        return " ".join(pts)

    def glyph_svg(kind: str, cx: float, cy: float, col: str) -> str:
        if kind == "shark":
            return f'<path d="M{cx-18} {cy+12} C{cx-10} {cy-12} {cx+6} {cy-18} {cx+14} {cy-16} C{cx+8} {cy-4} {cx+10} {cy+6} {cx+18} {cy+12} Z" fill="{col}"/>'
        if kind == "bolt":
            return f'<polygon points="{cx+2},{cy-20} {cx-14},{cy+2} {cx-1},{cy+2} {cx-5},{cy+20} {cx+15},{cy-3} {cx+2},{cy-3}" fill="{col}"/>'
        if kind == "rocket":
            return f'<path d="M{cx} {cy-20} C{cx+10} {cy-10} {cx+10} {cy+6} {cx} {cy+16} C{cx-10} {cy+6} {cx-10} {cy-10} {cx} {cy-20} Z" fill="{col}"/><circle cx="{cx}" cy="{cy-3}" r="4" fill="{BG}"/>'
        if kind == "pair":
            return f'<circle cx="{cx-9}" cy="{cy-4}" r="7" fill="{col}"/><circle cx="{cx+9}" cy="{cy-4}" r="7" fill="{col}" opacity="0.72"/><path d="M{cx-18} {cy+14}c1-6 17-6 18 0M{cx} {cy+14}c1-6 17-6 18 0" stroke="{col}" stroke-width="3" fill="none" stroke-linecap="round"/>'
        if kind == "brain":
            return f'<circle cx="{cx-7}" cy="{cy}" r="10" fill="{col}"/><circle cx="{cx+7}" cy="{cy}" r="10" fill="{col}" opacity="0.78"/><circle cx="{cx}" cy="{cy-8}" r="7" fill="{col}"/>'
        return f'<polygon points="{cx},{cy-19} {cx+5},{cy-6} {cx+19},{cy-6} {cx+8},{cy+3} {cx+12},{cy+17} {cx},{cy+9} {cx-12},{cy+17} {cx-8},{cy+3} {cx-19},{cy-6} {cx-5},{cy-6}" fill="{col}"/>'

    for i, a in enumerate(achs):
        cx = 32.0 + slot_w * (i + 0.5)
        cy = 132.0
        col = accents[i % len(accents)]
        delay = f' style="animation-delay:{i*0.9:.1f}s"' if not STATIC else ""
        doc.body.append(
            f'<g class="hexBadge"{delay}>'
            f'<polygon points="{hex_points(cx, cy, 48)}" fill="{BG_ELEV}" stroke="{col}" stroke-width="2.5"/>'
            f'<polygon points="{hex_points(cx, cy, 40)}" fill="none" stroke="{BORDER}" stroke-width="1"/>'
            + glyph_svg(a["glyph"], cx, cy, col)
            + "</g>"
        )
        if a["tier"]:
            tw = doc.measure(a["tier"], "mono-400", 11) + 14
            doc.body.append(
                f'<rect x="{cx+18:.1f}" y="{cy+22:.1f}" width="{tw:.1f}" height="20" rx="10" fill="{col}"/>'
                + doc.text_el(cx + 18 + tw / 2, cy + 35.5, a["tier"], "mono-400", 11, "#0F1012", "middle")
            )
        doc.body.append(doc.text_el(cx, 212, a["name"], "bricolage-700", 13, TEXT, "middle"))

    add_sample_pill(doc, data["is_sample"])
    return doc.render()


# ==============================================================================
# CARD 10a–10d: COMPETITIVE PROGRAMMING — 4 SOLID-COLOR CARDS (630 x 210)
# ==============================================================================
def render_cp_card(cfg: dict[str, Any], fonts: FontManager, icons: dict[str, Any]) -> str:
    doc = SVGDoc(630, 210, fonts)
    bg = cfg["bg"]
    ink = "#0F1012"
    doc.defs.extend([
        '<clipPath id="cpClip"><rect x="0.5" y="0.5" width="629" height="209" rx="18"/></clipPath>',
        '<linearGradient id="shine" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.38"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>',
    ])

    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .shineBar { animation: shineGo 5.5s ease-in-out infinite; }
  @keyframes shineGo { 0%, 60% { transform: translateX(-220px) skewX(-20deg); } 100% { transform: translateX(840px) skewX(-20deg); } }
  .floatCard { animation: gentleFloat 4s ease-in-out infinite; }
  @keyframes gentleFloat { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
}
""")

    doc.body.append('<g clip-path="url(#cpClip)">')
    doc.body.append(f'<rect x="0.5" y="0.5" width="629" height="209" rx="18" fill="{bg}" stroke="{ink}" stroke-opacity="0.18"/>')
    # Big faded logo watermark
    doc.body.append(icon_svg(icons, cfg["slug"], 430, 24, 176, ink, opacity=0.11))
    # Content
    doc.body.append('<g class="floatCard">')
    doc.body.append(icon_svg(icons, cfg["slug"], 28, 26, 26, ink))
    doc.body.append(doc.text_el(64, 46, cfg["title"], "bricolage-800", 22, ink))
    doc.body.append(doc.text_el(600, 44, cfg["handle"], "mono-400", 12, ink, "end", 'opacity="0.72"'))
    doc.body.append(doc.text_el(28, 114, cfg["stat"], "bricolage-800", 40, ink))
    doc.body.append(doc.text_el(28, 142, cfg["sub"], "mono-400", 12, ink, extra='opacity="0.78"'))
    # Progress bar
    bw = 380.0
    doc.body.append(
        f'<rect x="28" y="166" width="{bw}" height="9" rx="4.5" fill="{ink}" opacity="0.16"/>'
        f'<rect x="28" y="166" width="{bw*cfg["progress"]:.1f}" height="9" rx="4.5" fill="{ink}" opacity="0.88"/>'
    )
    doc.body.append("</g>")
    if not STATIC:
        doc.body.append('<rect class="shineBar" x="0" y="0" width="140" height="210" fill="url(#shine)"/>')
    doc.body.append("</g>")
    return doc.render()


# ==============================================================================
# CARD 11a–11d: PINNED REPO PROJECT CARDS — 4 SOLID-COLOR CARDS (630 x 220)
# ==============================================================================
def render_project_card(proj: dict[str, Any], fonts: FontManager, icons: dict[str, Any]) -> str:
    doc = SVGDoc(630, 220, fonts)
    bg = proj["bg"]
    ink = "#0F1012"
    doc.body.append(f'<rect x="0.5" y="0.5" width="629" height="219" rx="18" fill="{bg}" stroke="{ink}" stroke-opacity="0.18"/>')

    # Repo icon + title + Public chip
    doc.body.append(
        f'<path d="M30 30h14a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H30a2 2 0 0 1-2-2V32a2 2 0 0 1 2-2zm2 4v12h10V34H32z" fill="{ink}"/>'
    )
    name_w = doc.measure(proj["name"], "bricolage-800", 24)
    doc.body.append(doc.text_el(54, 48, proj["name"], "bricolage-800", 24, ink))

    pub_w = doc.measure("Public", "mono-400", 11) + 18
    px = 54 + name_w + 14
    doc.body.append(
        f'<rect x="{px:.1f}" y="28" width="{pub_w:.1f}" height="22" rx="11" fill="none" stroke="{ink}" stroke-width="1.3" opacity="0.65"/>'
        + doc.text_el(px + pub_w / 2, 42.5, "Public", "mono-400", 11, ink, "middle")
    )

    # Two-line description
    doc.body.append(doc.text_el(28, 92, proj["desc1"], "bricolage-500", 16, ink, extra='opacity="0.9"'))
    doc.body.append(doc.text_el(28, 116, proj["desc2"], "bricolage-500", 16, ink, extra='opacity="0.9"'))

    # Bottom row: language pill + tech-logo chips
    lang_w = doc.measure(proj["lang"], "mono-400", 12) + 34
    doc.body.append(
        f'<rect x="28" y="160" width="{lang_w:.1f}" height="32" rx="16" fill="{ink}"/>'
        f'<circle cx="44" cy="176" r="4.5" fill="{bg}"/>'
        + doc.text_el(56, 180.5, proj["lang"], "mono-400", 12, TEXT)
    )

    cx = 28 + lang_w + 12
    for slug in proj["tech"]:
        tname = icons.get(slug, icons["github"])["name"]
        cw = doc.measure(tname, "mono-400", 11) + 36
        if cx + cw > 606:
            break
        doc.body.append(
            f'<rect x="{cx:.1f}" y="160" width="{cw:.1f}" height="32" rx="16" fill="{ink}" fill-opacity="0.12" stroke="{ink}" stroke-opacity="0.22"/>'
            + icon_svg(icons, slug, cx + 10, 168, 16, ink)
            + doc.text_el(cx + 31, 180, tname, "mono-400", 11, ink)
        )
        cx += cw + 8

    return doc.render()


# ==============================================================================
# CARD 12a–12g: 7 LINK BUTTONS (172 x 56) & CARD 13: FOOTER (1280 x 72)
# ==============================================================================
def render_link_button(btn: dict[str, Any], fonts: FontManager, icons: dict[str, Any]) -> str:
    doc = SVGDoc(172, 56, fonts)
    acc = btn["accent"]
    doc.defs.append(
        f'<filter id="uGlow" x="-30%" y="-80%" width="160%" height="260%">'
        f'<feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )
    if not STATIC:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .glowLine { animation: pulseLine 3s ease-in-out infinite; }
  @keyframes pulseLine { 0%,100% { opacity: 0.55; } 50% { opacity: 1; } }
}
""")
    lw = doc.measure(btn["label"], "bricolage-700", 14)
    total = 20 + 9 + lw
    sx = (172.0 - total) / 2.0
    ic_hex = icons.get(btn["slug"], icons["github"])["hex"]
    ic_fill = TEXT if ic_hex in ("181717", "111111", "000000") else f"#{ic_hex}"
    doc.body.append(icon_svg(icons, btn["slug"], sx, 16, 20, ic_fill))
    doc.body.append(doc.text_el(sx + 29, 31, btn["label"], "bricolage-700", 14, TEXT))
    doc.body.append(
        f'<rect class="glowLine" x="24" y="47" width="124" height="3" rx="1.5" fill="{acc}" filter="url(#uGlow)"/>'
    )
    return doc.render()


def render_footer(fonts: FontManager) -> str:
    doc = SVGDoc(1280, 72, fonts)
    msg = PROFILE["footer_text"]
    tw = doc.measure(msg, "mono-400", 16)
    sx = (1280.0 - tw - 14.0) / 2.0

    if STATIC:
        doc.body.append(doc.text_el(sx, 42, msg, "mono-400", 16, TEXT))
        doc.body.append(f'<rect x="{sx+tw+6:.1f}" y="27" width="9" height="18" rx="2" fill="{TANGERINE}"/>')
    else:
        doc.styles.append("""
@media (prefers-reduced-motion: no-preference) {
  .fBlink { animation: fb .85s steps(1) infinite; }
  @keyframes fb { 0%,49%{opacity:1;} 50%,100%{opacity:0;} }
}
""")
        doc.defs.append(
            f'<clipPath id="footClip"><rect x="{sx:.1f}" y="16" width="0" height="40">'
            f'<animate attributeName="width" dur="10s" repeatCount="indefinite" '
            f'keyTimes="0;0.42;0.88;0.96;1" values="0;{tw+2:.1f};{tw+2:.1f};0;0"/></rect></clipPath>'
        )
        doc.body.append(f'<g clip-path="url(#footClip)">' + doc.text_el(sx, 42, msg, "mono-400", 16, TEXT) + "</g>")
        doc.body.append(
            f'<rect class="fBlink" x="{sx:.1f}" y="27" width="9" height="18" rx="2" fill="{TANGERINE}">'
            f'<animate attributeName="x" dur="10s" repeatCount="indefinite" '
            f'keyTimes="0;0.42;0.88;0.96;1" values="{sx:.1f};{sx+tw+5:.1f};{sx+tw+5:.1f};{sx:.1f};{sx:.1f}"/></rect>'
        )
    return doc.render()


# ==============================================================================
# MAIN PIPELINE
# ==============================================================================
def write_card(name: str, svg: str) -> None:
    out = CARDS_DIR / name
    out.write_text(svg, encoding="utf-8")
    print(f"  wrote {out.relative_to(ROOT.parent)} ({len(svg)//1024} KB)")


def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    icons = json.loads(ICONS_PATH.read_text(encoding="utf-8"))
    fonts = FontManager()
    data = fetch_github_data(PROFILE["username"])
    streaks = compute_streaks(data["weeks"])
    avatar_uri, tiles = fetch_avatar(PROFILE["username"])

    mode = "STATIC=1" if STATIC else "ANIMATED"
    print(f"Rendering GitHub profile cards [{mode}] for @{PROFILE['username']}...")

    write_card("01-header.svg", render_header(data, fonts, icons, avatar_uri, tiles))
    write_card("02-about-chat.svg", render_about_chat(data, fonts, avatar_uri))
    write_card("03-tech-stack.svg", render_tech_stack(fonts, icons))
    write_card("04a-github-stats.svg", render_stats_card(data, fonts))
    write_card("04b-languages.svg", render_languages_card(data, fonts))
    write_card("05-streak.svg", render_streak_card(data, streaks, fonts))
    write_card("06-contribution-tetris.svg", render_tetris_card(data, fonts))
    write_card("07-activity-ribbon.svg", render_activity_ribbon(data, streaks, fonts))
    write_card("08-trophy-cabinet.svg", render_trophy_cabinet(data, fonts))
    write_card("09-achievements.svg", render_achievements_card(data, fonts))

    for idx, cp in enumerate(PROFILE["competitive"][:4]):
        write_card(f"10{chr(97+idx)}-{cp['slug']}.svg", render_cp_card(cp, fonts, icons))

    for idx, proj in enumerate(PROFILE["projects"][:4]):
        write_card(f"11{chr(97+idx)}-project-{idx+1}.svg", render_project_card(proj, fonts, icons))

    for idx, btn in enumerate(PROFILE["links"][:7]):
        write_card(f"12{chr(97+idx)}-link-{btn['slug']}.svg", render_link_button(btn, fonts, icons))

    write_card("13-footer.svg", render_footer(fonts))
    print("Done.")


if __name__ == "__main__":
    main()