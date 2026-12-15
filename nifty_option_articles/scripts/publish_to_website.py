"""
Website Publisher for the 4 Indian Derivatives & Option Hedging Articles
Author: Dr. Tanuj Kumar Yadav, Ph.D. (Commerce)
Copies charts & DOCX downloads into assets/articles/, publishes web-ready
Markdown manuscripts to articles/, and renders 4 native broadsheet HTML pages.
"""

import html
import shutil
from pathlib import Path
from export_deliverables import md_to_html_body

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
BASE_DIR = Path(__file__).resolve().parent.parent
CHARTS_SRC = BASE_DIR / "charts"
MANUSCRIPTS_SRC = BASE_DIR / "manuscripts"
DELIVERABLES_SRC = BASE_DIR / "deliverables"

ASSETS_CHARTS_DST = REPO_ROOT / "assets" / "articles"
ASSETS_DOCX_DST = REPO_ROOT / "assets" / "articles" / "docx"
ARTICLES_DST = REPO_ROOT / "articles"

ASSETS_CHARTS_DST.mkdir(parents=True, exist_ok=True)
ASSETS_DOCX_DST.mkdir(parents=True, exist_ok=True)
ARTICLES_DST.mkdir(parents=True, exist_ok=True)

ARTICLES_META = [
    {
        "md_name": "01_Harvesting_Indian_Variance_Risk_Premium_90Day_Spreads.md",
        "html_slug": "harvesting-indian-variance-risk-premium-90day-spreads.html",
        "kicker": "QUANTITATIVE DERIVATIVES WORKING PAPER 01 • VOLATILITY TERM STRUCTURE",
        "dateline": "INDIAN DERIVATIVES WORKING PAPER 01 • NIFTY 50 (65-UNIT LOT) • DEC 2026",
        "short_title": "Harvesting the Indian Variance Risk Premium: 90-Day Credit Spreads",
        "description": "Why hedged 90-day Nifty 50 credit spreads outlast weekly expiry noise: empirical India VIX vs realized volatility spread, Theta/Gamma curves, and worked 25,000/24,200 PE case study.",
        "accent": "var(--accent-market)",
    },
    {
        "md_name": "02_Margin_Shield_Capital_Efficiency_Defined_Risk_Spreads.md",
        "html_slug": "margin-shield-capital-efficiency-defined-risk-spreads.html",
        "kicker": "QUANTITATIVE DERIVATIVES WORKING PAPER 02 • CAPITAL EFFICIENCY & STT",
        "dateline": "INDIAN DERIVATIVES WORKING PAPER 02 • NSE/FAOP/70616 & 0.15% STT • DEC 2026",
        "short_title": "The Margin Shield: Capital Efficiency After NSE Lot-Size & STT Reset",
        "description": "Defined-risk Iron Condors vs naked short strangles on a ₹10 Lakh account after NSE's 65-unit Nifty reset and Budget 2026's 0.15% option sell STT.",
        "accent": "var(--accent-amber)",
    },
    {
        "md_name": "03_Selling_Time_Without_Losing_Sleep_Dynamic_Adjustments.md",
        "html_slug": "selling-time-without-losing-sleep-dynamic-adjustments.html",
        "kicker": "QUANTITATIVE DERIVATIVES WORKING PAPER 03 • DYNAMIC RISK MANAGEMENT",
        "dateline": "INDIAN DERIVATIVES WORKING PAPER 03 • DELTA & VIX REGIME PLAYBOOK • DEC 2026",
        "short_title": "Selling Time Without Losing Sleep: Dynamic Delta Adjustments on Nifty 50",
        "description": "3-Act stress-test managing a Nifty 26,000 Bull Put Spread through a 900-point selloff and VIX spike using Delta thresholds, Iron Condor conversion, and net-credit rolls.",
        "accent": "var(--accent-market)",
    },
    {
        "md_name": "04_Hidden_Cost_Of_Over_Automation_Positional_Psychology.md",
        "html_slug": "hidden-cost-of-over-automation-positional-psychology.html",
        "kicker": "QUANTITATIVE DERIVATIVES WORKING PAPER 04 • EXECUTION & BEHAVIORAL FINANCE",
        "dateline": "INDIAN DERIVATIVES WORKING PAPER 04 • EXPECTANCY & POSITIONAL PSYCHOLOGY • DEC 2026",
        "short_title": "The Hidden Cost of Over-Automation vs. Positional Hedged Spreads",
        "description": "100-trade expectancy simulation showing how 15% early profit-taking, slippage, and 1 failed exit order flip an intraday algo from +18% to -9%, vs +21.6% positional 90-day spreads.",
        "accent": "var(--accent-amber)",
    },
]


def build_web_article_html(meta, title, body_html, siblings):
    nav_links = [
        '<a href="../index.html#research">&larr; RESUME RESEARCH</a>',
        '<a href="systematic-credit-spreads-nifty-banknifty.html">CREDIT SPREADS PRIMER</a>',
    ]
    for s in siblings:
        if s["html_slug"] != meta["html_slug"]:
            idx_num = s["md_name"][:2]
            nav_links.append(f'<a href="{s["html_slug"]}">PAPER {idx_num}</a>')

    docx_rel = f"../assets/articles/docx/{Path(meta['md_name']).stem}.docx"
    gh_md = f"https://github.com/tanujky/tanujky.github.io/blob/main/articles/{meta['md_name']}"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)} — Dr. Tanuj Kumar Yadav</title>
  <meta name="description" content="{html.escape(meta['description'])}" />
  <meta name="author" content="Dr. Tanuj Kumar Yadav" />

  <meta property="og:type" content="article" />
  <meta property="og:url" content="https://tanujky.github.io/articles/{meta['html_slug']}" />
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(meta['description'])}" />
  <meta property="og:image" content="https://tanujky.github.io/assets/profile-photo.png" />
  <link rel="canonical" href="https://tanujky.github.io/articles/{meta['html_slug']}" />

  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%230A0A0A'/%3E%3Ctext x='50%25' y='54%25' dominant-baseline='middle' text-anchor='middle' fill='%23F4F3E6' font-family='sans-serif' font-weight='900' font-size='28'%3ETK%3C/text%3E%3C/svg%3E" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:ital,wght@0,400;0,500;0,700;1,400&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../css/styles.css" />

  <style>
    .paper-shell {{ max-width: 880px; margin: 0 auto; padding: 2.5rem 1.5rem 4rem; }}
    .paper-topbar {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 0.75rem;
      padding-bottom: 1rem; border-bottom: 1px solid var(--rule-hairline); margin-bottom: 1.8rem; font-size: 0.68rem;
    }}
    .back-link {{
      display: inline-flex; align-items: center; gap: 0.4rem; font-weight: 700;
      border: 1px solid var(--ink-black); padding: 0.34rem 0.72rem;
    }}
    .back-link:hover {{ background: var(--ink-black); color: var(--bg-paper); }}
    .paper-actions {{ display: flex; flex-wrap: wrap; gap: 0.5rem; }}
    .paper-kicker {{ font-size: 0.66rem; letter-spacing: 0.12em; font-weight: 700; color: {meta['accent']}; margin-bottom: 0.55rem; }}
    .paper-title {{
      font-family: var(--font-display); font-size: clamp(2.05rem, 4.5vw, 3.1rem); line-height: 1.04;
      letter-spacing: 0.015em; text-transform: uppercase; margin: 0 0 1rem 0;
    }}
    .citation-strip {{
      border-top: 1px solid var(--ink-black); border-bottom: 1px solid var(--ink-black);
      padding: 0.85rem 0; margin-bottom: 1.8rem; font-size: 0.76rem; line-height: 1.6;
    }}
    .paper-prose {{ font-family: var(--font-sans); font-size: 0.99rem; line-height: 1.76; color: var(--ink-charcoal); }}
    .paper-prose p {{ margin: 0 0 1.1rem 0; }}
    .paper-prose h2 {{
      font-family: var(--font-display); font-size: 1.65rem; letter-spacing: 0.02em; text-transform: uppercase;
      color: var(--ink-black); border-top: 1px solid var(--ink-black); padding-top: 1.25rem; margin: 2rem 0 0.75rem 0;
    }}
    .paper-prose h3 {{ font-family: var(--font-mono); font-size: 0.93rem; color: var(--ink-black); margin: 1.4rem 0 0.5rem 0; text-transform: uppercase; letter-spacing: 0.03em; }}
    .paper-prose h4 {{ font-family: var(--font-sans); font-size: 0.97rem; font-weight: 700; color: var(--ink-black); margin: 1.1rem 0 0.4rem 0; }}
    .paper-prose ul, .paper-prose ol {{ margin: 0.35rem 0 1.2rem 0; padding-left: 1.35rem; }}
    .paper-prose li {{ margin-bottom: 0.45rem; }}
    .article-callout {{
      border: 1.5px solid var(--ink-black); background: rgba(255,255,255,0.58);
      padding: 1.15rem 1.35rem; margin: 1.6rem 0; font-size: 0.96rem; line-height: 1.7;
    }}
    .callout-exec {{ border-left: 4px solid var(--accent-market); }}
    .callout-takeaways {{ border-left: 4px solid var(--accent-amber); background: rgba(255,251,235,0.8); }}
    .article-callout h3 {{ margin: 0 0 0.55rem 0; font-family: var(--font-mono); font-size: 0.85rem; color: var(--ink-black); }}
    .table-wrap {{ overflow-x: auto; margin: 1.4rem 0 1.8rem; border: 1.5px solid var(--ink-black); background: #fff; }}
    .data-table {{ width: 100%; border-collapse: collapse; font-family: var(--font-mono); font-size: 0.75rem; }}
    .data-table th, .data-table td {{ border-bottom: 1px solid #D4D3C6; border-right: 1px solid #E5E4D8; padding: 0.55rem 0.72rem; text-align: left; vertical-align: top; }}
    .data-table th {{ background: var(--ink-black); color: var(--bg-paper); font-weight: 700; letter-spacing: 0.05em; }}
    .chart-figure {{
      margin: 1.8rem 0; border: 1.5px solid var(--ink-black); background: #FAFAF5;
      padding: 0.75rem; box-shadow: 5px 5px 0 var(--ink-black);
    }}
    .chart-figure img {{ display: block; width: 100%; height: auto; }}
    .chart-figure figcaption {{
      color: var(--ink-charcoal); font-family: var(--font-serif); font-style: italic;
      font-size: 0.86rem; padding: 0.55rem 0.4rem 0.15rem; border-top: 1px solid #D4D3C6; margin-top: 0.6rem;
    }}
    .math-block {{
      background: rgba(255,255,255,0.7); border: 1px solid var(--ink-black);
      padding: 0.75rem 1rem; text-align: center; font-family: var(--font-mono);
      font-size: 0.88rem; font-weight: 700; margin: 1.15rem 0;
    }}
    code {{ background: rgba(10,10,10,0.06); padding: 0.1rem 0.32rem; font-family: var(--font-mono); font-size: 0.88em; }}
    @media print {{
      .paper-topbar, .paper-actions {{ display: none !important; }}
      .paper-shell {{ max-width: 100%; padding: 0; }}
      .chart-figure {{ box-shadow: none !important; break-inside: avoid; }}
      .table-wrap {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a href="../index.html" class="brand-mark">DR. TANUJ</a>
      <nav class="site-nav" aria-label="Paper navigation">
        {''.join(nav_links)}
        <button type="button" class="nav-print-btn" onclick="window.print()">PRINT PAPER</button>
      </nav>
    </div>
  </header>

  <div class="dateline-bar">
    <div class="container dateline-inner">
      <div class="dateline-left">
        <span class="pulse-dot" aria-hidden="true"></span>
        <span>{html.escape(meta['dateline'])}</span>
      </div>
    </div>
  </div>

  <main class="paper-shell">
    <div class="paper-topbar">
      <a href="../index.html#research" class="back-link">&larr; BACK TO RESUME</a>
      <div class="paper-actions">
        <a href="{docx_rel}" download class="filter-pill">DOWNLOAD (.DOCX) &darr;</a>
        <a href="{gh_md}" target="_blank" rel="noopener noreferrer" class="filter-pill">GITHUB ARCHIVE (.MD) &#8599;</a>
        <button type="button" class="filter-pill is-active" onclick="window.print()">PRINT / SAVE PDF</button>
      </div>
    </div>

    <article>
      <div class="paper-kicker">{html.escape(meta['kicker'])}</div>
      <h1 class="paper-title">{html.escape(title)}</h1>

      <div class="citation-strip">
        <div><strong>Author:</strong> Dr. Tanuj Kumar Yadav, Ph.D. (Commerce) | Independent Derivatives Researcher &amp; Options Trader</div>
        <div><strong>Market Standards:</strong> NSE December 2026 Contract Specs (NIFTY 65 &bull; BANKNIFTY 30 &bull; FINNIFTY 60 &bull; MIDCPNIFTY 120) &bull; Post-Budget 2026 0.15% STT</div>
      </div>

      <div class="paper-prose">
        {body_html}
      </div>
    </article>
  </main>
</body>
</html>
"""


def main():
    # 1. Copy 9 charts
    for png in sorted(CHARTS_SRC.glob("*.png")):
        shutil.copy2(png, ASSETS_CHARTS_DST / png.name)
    print("Copied", len(list(ASSETS_CHARTS_DST.glob("*.png"))), "charts to assets/articles/")

    # 2. Copy 4 DOCX files (skip Word ~$ lock files)
    for docx in sorted(DELIVERABLES_SRC.glob("0*.docx")):
        if docx.name.startswith("~$"):
            continue
        shutil.copy2(docx, ASSETS_DOCX_DST / docx.name)
    print("Copied", len(list(ASSETS_DOCX_DST.glob("*.docx"))), "DOCX files to assets/articles/docx/")

    # 3. Copy 4 MD files (adjust chart path for articles/ -> ../assets/articles/) and build 4 HTML pages
    for meta in ARTICLES_META:
        src_md = MANUSCRIPTS_SRC / meta["md_name"]
        md_text = src_md.read_text(encoding="utf-8")
        web_md_text = md_text.replace("](../charts/", "](../assets/articles/")
        (ARTICLES_DST / meta["md_name"]).write_text(web_md_text, encoding="utf-8")

        title = md_text.splitlines()[0][2:].strip()
        body_html = md_to_html_body(src_md, embed_base64=False, chart_web_prefix="../assets/articles")
        # Remove duplicate byline/benchmark line right at top of body since citation-strip displays it cleanly
        lines_out = body_html.splitlines()
        if lines_out and lines_out[0].startswith("<p><strong>Author:"):
            lines_out = lines_out[1:]
        html_out = build_web_article_html(meta, title, "\n".join(lines_out), ARTICLES_META)
        (ARTICLES_DST / meta["html_slug"]).write_text(html_out, encoding="utf-8")
        print("Published:", meta["html_slug"], "and", meta["md_name"])


if __name__ == "__main__":
    main()
