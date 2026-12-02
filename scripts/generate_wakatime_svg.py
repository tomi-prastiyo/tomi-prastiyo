"""Generate YuYuYu x Rose Pine themed WakaTime telemetry SVG cards.

Uses only the Python 3 standard library so it runs in GitHub Actions and local
environments without external dependencies.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
from pathlib import Path
import urllib.request


API_URL_TEMPLATE = "https://wakatime.com/api/v1/users/{username}/stats/all_time"

# Rose Pine x Sanshu Hero Club member accents
HERO_COLORS = [
    "#9ccfd8",  # Togo Mimori
    "#f6c177",  # Inubouzaki Fu
    "#7bd88f",  # Inubouzaki Itsuki
    "#c4a7e7",  # Nogi Sonoko
    "#ff7eb3",  # Yuki Yuna
    "#ebbcba",  # Sakura Rose
    "#eb6f92",  # Miyoshi Karin
    "#9ccfd8",  # Morning Glory
]

CATEGORY_COLORS = [
    "#ff7eb3",  # Coding
    "#f6c177",  # Debugging
    "#c4a7e7",  # AI Coding
    "#9ccfd8",  # Writing Docs
    "#7bd88f",  # Writing Tests
]

EDITOR_COLORS = [
    "#9ccfd8",
    "#ff7eb3",
    "#c4a7e7",
]


def esc(value: object) -> str:
    """Escape text for safe XML/SVG embedding."""
    return html.escape(str(value), quote=True)


def truncate(text: str, max_len: int) -> str:
    """Truncate text cleanly with ellipsis if it exceeds max_len."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "…"


def fetch_wakatime_stats(username: str) -> dict:
    """Fetch public all-time WakaTime stats JSON for username."""
    url = API_URL_TEMPLATE.format(username=username)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "tomi-prastiyo-profile-generator/1.0",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ValueError("Unexpected WakaTime API response: missing 'data' object")
    return data


def render_overview_svg(data: dict, username: str, updated_utc: str) -> str:
    """Render the WakaTime All-Time Overview & Top 8 Languages SVG."""
    total_text = data.get("human_readable_total_including_other_language") or data.get(
        "human_readable_total", "0 hrs"
    )
    daily_avg = data.get(
        "human_readable_daily_average_including_other_language"
    ) or data.get("human_readable_daily_average", "0 hrs")
    days_active = int(data.get("days_minus_holidays") or 0)
    days_total = int(data.get("days_including_holidays") or 0)
    range_label = str(data.get("human_readable_range") or "ALL TIME").upper()

    all_languages = data.get("languages") or []
    lang_count = len(all_languages)
    top_langs = all_languages[:8]
    max_pct = max((float(item.get("percent") or 0) for item in top_langs), default=1.0)
    if max_pct <= 0:
        max_pct = 1.0

    lang_rows = []
    for idx, item in enumerate(top_langs):
        y = 188 + idx * 21
        name = truncate(str(item.get("name") or "Unknown"), 14)
        duration = str(item.get("text") or "0 mins")
        pct = float(item.get("percent") or 0.0)
        color = HERO_COLORS[idx % len(HERO_COLORS)]
        bar_w = max(6.0, 496.0 * (pct / max_pct))

        lang_rows.append(
            f'    <g>\n'
            f'      <text x="36" y="{y}" class="sans" font-size="12.5" font-weight="600" fill="#e0def4">{esc(name)}</text>\n'
            f'      <rect x="148" y="{y - 9}" width="496" height="10" rx="5" fill="#1f1d2e"/>\n'
            f'      <rect x="148" y="{y - 9}" width="{bar_w:.1f}" height="10" rx="5" fill="{color}"/>\n'
            f'      <text x="822" y="{y}" text-anchor="end" class="mono" font-size="11.5" fill="#908caa">{esc(duration)}</text>\n'
            f'      <text x="884" y="{y}" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="{color}">{pct:.1f}%</text>\n'
            f'    </g>'
        )

    lang_rows_svg = "\n".join(lang_rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 400" width="920" height="400" role="img" aria-label="WakaTime Coding Telemetry Overview for @{esc(username)}">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#191724"/>
      <stop offset="100%" stop-color="#1f1d2e"/>
    </linearGradient>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ebbcba" stop-opacity="0.72"/>
      <stop offset="50%" stop-color="#c4a7e7" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#9ccfd8" stop-opacity="0.65"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="2" y="2" width="916" height="396" rx="16"/>
    </clipPath>
  </defs>

  <style>
    .sans {{ font-family: 'Segoe UI', 'Hiragino Kaku Gothic ProN', 'Yu Gothic', 'Meiryo', sans-serif; }}
    .mono {{ font-family: 'Cascadia Code', 'Fira Code', 'Consolas', monospace; }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 0.65; }}
      50% {{ opacity: 1; }}
    }}
    .dot-pulse {{ animation: pulseDot 2.4s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#cardClip)">
    <rect width="920" height="400" fill="url(#bgGrad)"/>

    <!-- Top Terminal Bar -->
    <rect x="0" y="0" width="920" height="40" fill="#13111c"/>
    <line x1="0" y1="40" x2="920" y2="40" stroke="#26233a" stroke-width="1"/>
    <circle cx="24" cy="20" r="5" fill="#eb6f92"/>
    <circle cx="42" cy="20" r="5" fill="#f6c177"/>
    <circle cx="60" cy="20" r="5" fill="#7bd88f"/>
    <text x="80" y="24" class="mono" font-size="12" fill="#e0def4" letter-spacing="0.6">WAKATIME TELEMETRY // 勇者部活動記録 <tspan fill="#9ccfd8">(@{esc(username)})</tspan></text>

    <!-- Range & Sync Pills -->
    <rect x="576" y="9" width="170" height="22" rx="11" fill="#191724" stroke="#26233a" stroke-width="1"/>
    <text x="661" y="24" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="#908caa">{esc(range_label)}</text>

    <rect x="756" y="9" width="144" height="22" rx="11" fill="#26233a" stroke="#ebbcba" stroke-opacity="0.55" stroke-width="1"/>
    <circle cx="772" cy="20" r="4" fill="#ff7eb3" class="dot-pulse"/>
    <text x="784" y="24" class="mono" font-size="11" font-weight="700" fill="#ebbcba">STATUS: 満開</text>

    <!-- 3 KPI Metric Cards -->
    <g>
      <rect x="18" y="54" width="284" height="72" rx="12" fill="#13111c" stroke="#26233a" stroke-width="1.2"/>
      <rect x="18" y="54" width="4" height="72" rx="2" fill="#ff7eb3"/>
      <text x="34" y="75" class="mono" font-size="10.5" font-weight="700" fill="#ff7eb3" letter-spacing="0.8">TOTAL CODING TIME</text>
      <text x="34" y="101" class="sans" font-size="19" font-weight="800" fill="#ffffff">{esc(total_text)}</text>
      <text x="34" y="118" class="mono" font-size="10.5" fill="#908caa">Across {lang_count} tracked languages</text>

      <rect x="318" y="54" width="284" height="72" rx="12" fill="#13111c" stroke="#26233a" stroke-width="1.2"/>
      <rect x="318" y="54" width="4" height="72" rx="2" fill="#9ccfd8"/>
      <text x="334" y="75" class="mono" font-size="10.5" font-weight="700" fill="#9ccfd8" letter-spacing="0.8">DAILY AVERAGE</text>
      <text x="334" y="101" class="sans" font-size="19" font-weight="800" fill="#ffffff">{esc(daily_avg)}</text>
      <text x="334" y="118" class="mono" font-size="10.5" fill="#908caa">Per active coding day</text>

      <rect x="618" y="54" width="284" height="72" rx="12" fill="#13111c" stroke="#26233a" stroke-width="1.2"/>
      <rect x="618" y="54" width="4" height="72" rx="2" fill="#f6c177"/>
      <text x="634" y="75" class="mono" font-size="10.5" font-weight="700" fill="#f6c177" letter-spacing="0.8">ACTIVE CODING DAYS</text>
      <text x="634" y="101" class="sans" font-size="19" font-weight="800" fill="#ffffff">{days_active:,} days</text>
      <text x="634" y="118" class="mono" font-size="10.5" fill="#908caa">Out of {days_total:,} tracked days</text>
    </g>

    <!-- Top 8 Languages Panel -->
    <rect x="18" y="140" width="884" height="220" rx="12" fill="#13111c" stroke="#26233a" stroke-width="1.2"/>
    <text x="36" y="164" class="mono" font-size="11.5" font-weight="700" fill="#ebbcba" letter-spacing="0.8">使用言語トップ8 — TOP LANGUAGES</text>
    <text x="884" y="164" text-anchor="end" class="mono" font-size="11" fill="#908caa">SHARE OF TOTAL TIME</text>

{lang_rows_svg}

    <!-- Footer Bar -->
    <text x="20" y="381" class="mono" font-size="11" fill="#908caa">✦ {lang_count} languages tracked • Auto-synced via WakaTime public stats API</text>
    <text x="900" y="381" text-anchor="end" class="mono" font-size="11" fill="#908caa">Updated {esc(updated_utc)}</text>
  </g>

  <rect x="2" y="2" width="916" height="396" rx="16" fill="none" stroke="url(#borderGrad)" stroke-width="1.5"/>
</svg>
"""


def render_breakdown_svg(data: dict) -> str:
    """Render the WakaTime Categories, Editors & System Breakdown SVG."""
    top_langs = data.get("languages") or []
    main_lang = top_langs[0]["name"] if top_langs else "N/A"
    main_pct = float(top_langs[0].get("percent") or 0.0) if top_langs else 0.0

    categories = (data.get("categories") or [])[:5]
    raw_editors = data.get("editors") or []
    # Filter tiny unknown noise when real editors exist
    editors = [
        e
        for e in raw_editors
        if str(e.get("name") or "").lower() != "unknown editor" or len(raw_editors) <= 2
    ][:3]

    operating_systems = data.get("operating_systems") or []
    top_os = operating_systems[0] if operating_systems else {"name": "N/A", "percent": 0.0, "text": "0 mins"}

    days_active = int(data.get("days_minus_holidays") or 0)
    days_total = int(data.get("days_including_holidays") or 0)
    consistency = (100.0 * days_active / days_total) if days_total > 0 else 0.0

    # Stacked segmented bar for categories (x=36, width=398)
    total_cat_pct = sum(float(c.get("percent") or 0.0) for c in categories) or 100.0
    cat_segments = []
    cur_x = 36.0
    for idx, cat in enumerate(categories):
        pct = float(cat.get("percent") or 0.0)
        seg_w = 398.0 * (pct / total_cat_pct)
        if idx == len(categories) - 1:
            seg_w = max(0.0, 36.0 + 398.0 - cur_x)
        color = CATEGORY_COLORS[idx % len(CATEGORY_COLORS)]
        cat_segments.append(
            f'      <rect x="{cur_x:.1f}" y="90" width="{seg_w:.1f}" height="10" fill="{color}"/>'
        )
        cur_x += seg_w

    cat_rows = []
    for idx, cat in enumerate(categories):
        y = 124 + idx * 22
        name = truncate(str(cat.get("name") or "Other"), 18)
        duration = str(cat.get("text") or "0 mins")
        pct = float(cat.get("percent") or 0.0)
        color = CATEGORY_COLORS[idx % len(CATEGORY_COLORS)]
        cat_rows.append(
            f'    <g>\n'
            f'      <circle cx="42" cy="{y - 4}" r="4.5" fill="{color}"/>\n'
            f'      <text x="56" y="{y}" class="sans" font-size="12.5" font-weight="600" fill="#e0def4">{esc(name)}</text>\n'
            f'      <text x="378" y="{y}" text-anchor="end" class="mono" font-size="11.5" fill="#908caa">{esc(duration)}</text>\n'
            f'      <text x="434" y="{y}" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="{color}">{pct:.1f}%</text>\n'
            f'    </g>'
        )

    max_ed_pct = max((float(e.get("percent") or 0.0) for e in editors), default=1.0) or 1.0
    ed_rows = []
    for idx, ed in enumerate(editors):
        y = 104 + idx * 24
        name = truncate(str(ed.get("name") or "Unknown"), 15)
        duration = str(ed.get("text") or "0 mins")
        pct = float(ed.get("percent") or 0.0)
        color = EDITOR_COLORS[idx % len(EDITOR_COLORS)]
        bar_w = max(5.0, 110.0 * (pct / max_ed_pct))
        ed_rows.append(
            f'    <g>\n'
            f'      <text x="486" y="{y}" class="sans" font-size="12.5" font-weight="600" fill="#e0def4">{esc(name)}</text>\n'
            f'      <rect x="602" y="{y - 8}" width="110" height="8" rx="4" fill="#1f1d2e"/>\n'
            f'      <rect x="602" y="{y - 8}" width="{bar_w:.1f}" height="8" rx="4" fill="{color}"/>\n'
            f'      <text x="830" y="{y}" text-anchor="end" class="mono" font-size="11" fill="#908caa">{esc(duration)}</text>\n'
            f'      <text x="884" y="{y}" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="{color}">{pct:.1f}%</text>\n'
            f'    </g>'
        )

    os_name = str(top_os.get("name") or "N/A")
    os_pct = float(top_os.get("percent") or 0.0)
    os_dur = str(top_os.get("text") or "0 mins")

    cat_segments_svg = "\n".join(cat_segments)
    cat_rows_svg = "\n".join(cat_rows)
    ed_rows_svg = "\n".join(ed_rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 250" width="920" height="250" role="img" aria-label="WakaTime Activity Categories, Editors and Operating System">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#191724"/>
      <stop offset="100%" stop-color="#1f1d2e"/>
    </linearGradient>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ebbcba" stop-opacity="0.72"/>
      <stop offset="50%" stop-color="#c4a7e7" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#9ccfd8" stop-opacity="0.65"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="2" y="2" width="916" height="246" rx="16"/>
    </clipPath>
    <clipPath id="catBarClip">
      <rect x="36" y="90" width="398" height="10" rx="5"/>
    </clipPath>
  </defs>

  <style>
    .sans {{ font-family: 'Segoe UI', 'Hiragino Kaku Gothic ProN', 'Yu Gothic', 'Meiryo', sans-serif; }}
    .mono {{ font-family: 'Cascadia Code', 'Fira Code', 'Consolas', monospace; }}
  </style>

  <g clip-path="url(#cardClip)">
    <rect width="920" height="250" fill="url(#bgGrad)"/>

    <!-- Top Terminal Bar -->
    <rect x="0" y="0" width="920" height="40" fill="#13111c"/>
    <line x1="0" y1="40" x2="920" y2="40" stroke="#26233a" stroke-width="1"/>
    <circle cx="24" cy="20" r="5" fill="#eb6f92"/>
    <circle cx="42" cy="20" r="5" fill="#f6c177"/>
    <circle cx="60" cy="20" r="5" fill="#7bd88f"/>
    <text x="80" y="24" class="mono" font-size="12" fill="#e0def4" letter-spacing="0.6">ACTIVITY &amp; ENVIRONMENT // 活動内訳と装備環境</text>

    <rect x="668" y="9" width="232" height="22" rx="11" fill="#26233a" stroke="#9ccfd8" stroke-opacity="0.55" stroke-width="1"/>
    <text x="784" y="24" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="#9ccfd8">MAIN WEAPON: {esc(main_lang)} ({main_pct:.1f}%)</text>

    <!-- Left Panel: Activity Categories -->
    <rect x="18" y="54" width="434" height="180" rx="12" fill="#13111c" stroke="#26233a" stroke-width="1.2"/>
    <text x="36" y="76" class="mono" font-size="11.5" font-weight="700" fill="#ebbcba" letter-spacing="0.8">活動内訳 — ACTIVITY CATEGORIES</text>

    <rect x="36" y="90" width="398" height="10" rx="5" fill="#1f1d2e"/>
    <g clip-path="url(#catBarClip)">
{cat_segments_svg}
    </g>

{cat_rows_svg}

    <!-- Right Panel: Editors & OS -->
    <rect x="468" y="54" width="434" height="180" rx="12" fill="#13111c" stroke="#26233a" stroke-width="1.2"/>
    <text x="486" y="76" class="mono" font-size="11.5" font-weight="700" fill="#9ccfd8" letter-spacing="0.8">装備環境 — EDITORS &amp; SYSTEM</text>

{ed_rows_svg}

    <line x1="486" y1="173" x2="884" y2="173" stroke="#26233a" stroke-width="1"/>

    <text x="486" y="196" class="mono" font-size="11.5" fill="#908caa">▸ Operating System</text>
    <text x="884" y="196" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="#e0def4">{esc(os_name)} <tspan fill="#7bd88f">({os_pct:.2f}%)</tspan> <tspan fill="#908caa">• {esc(os_dur)}</tspan></text>

    <text x="486" y="218" class="mono" font-size="11.5" fill="#908caa">▸ Active Consistency</text>
    <text x="884" y="218" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="#f6c177">{consistency:.1f}% <tspan fill="#908caa">({days_active:,} / {days_total:,} days)</tspan></text>
  </g>

  <rect x="2" y="2" width="916" height="246" rx="16" fill="none" stroke="url(#borderGrad)" stroke-width="1.5"/>
</svg>
"""


def main() -> None:
    username = os.environ.get("WAKATIME_USERNAME", "tomipr")
    repo_root = Path(__file__).resolve().parent.parent
    assets_dir = repo_root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    data = fetch_wakatime_stats(username)
    updated_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")

    overview_path = assets_dir / "wakatime-overview.svg"
    breakdown_path = assets_dir / "wakatime-breakdown.svg"

    overview_path.write_text(
        render_overview_svg(data, username, updated_utc), encoding="utf-8"
    )
    breakdown_path.write_text(render_breakdown_svg(data), encoding="utf-8")

    print(f"Generated {overview_path}")
    print(f"Generated {breakdown_path}")


if __name__ == "__main__":
    main()
