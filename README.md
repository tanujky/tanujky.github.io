# Dr. Tanuj Kumar Yadav — Executive Broadsheet Resume & Dossier

An interactive, animated, editorial newspaper-style personal resume website for **Dr. Tanuj Kumar Yadav** (*Ph.D. in Commerce — Completed December 2026 | FinTech & Financial Markets | Corporate Administration & Operations | Quantitative Equity & Derivatives Strategist | Dual UGC-NET Qualified*).

- **Live Website:** https://tanujky.github.io/
- **GitHub Repository:** https://github.com/tanujky/tanujky.github.io
- **Downloadable PDF Dossier:** `Dr_Tanuj_Kumar_Yadav_Resume_2026.pdf`

---

## Key Features

- **Financial Broadsheet / Quantitative Terminal Aesthetic:** Archival newsprint cream (`#F4F3E6`) paired with pitch-black ink blocks (`#0A0A0A`), hairline editorial rules, condensed display headlines (`Anton`), serif accents (`Newsreader`), and tabular monospace telemetry (`JetBrains Mono`).
- **Live-Style Editorial Masthead & Ticker:** Top dateline banner with animated market-style candlestick glyph and scrolling credential ticker.
- **Interactive SVG Trajectory Visualization:** Smoothly morphs between an **Equity / Academic Milestone Curve** (2014 B.Com → 2016 M.Com → 2019/2020 Dual UGC-NET → 2022–23 National Conferences → 2025 ABDC & ICSSR → Dec 2026 Ph.D. & Scopus) and a **Quant Momentum Wave**, with clickable milestone nodes.
- **Filterable Research & Skills:** Filter publications, projects, and technical competencies by *All*, *Academic & Research*, *Finance & Markets*, or *Admin & Tech*.
- **Single-Source-of-Truth JSON Architecture:** Edit `data/resume-data.json` to update every heading, bullet, publication, or contact link cleanly without touching HTML structure. Includes embedded fallback data in `js/app.js` so `index.html` also renders locally via `file://`.
- **Print-Ready A4 View & Downloadable PDF:** Includes a `@media print` stylesheet (`PRINT A4 VIEW`) and a clean 2-page downloadable PDF (`Dr_Tanuj_Kumar_Yadav_Resume_2026.pdf`).
- **Privacy-First Configuration:** Phone number is omitted across public pages, metadata, JSON, and PDF by default (`"phone": ""`).

---

## Tech Stack

- **Markup & SEO:** Semantic HTML5, OpenGraph / Twitter meta tags, JSON-LD `Person` schema
- **Styling:** Modular CSS3 with custom properties, CSS Grid/Flexbox, and `@media print` A4 rules
- **Interactivity & Motion:** Vanilla ES6+ JavaScript, GSAP 3 + ScrollTrigger, custom `requestAnimationFrame` SVG path morphing
- **Hosting:** GitHub Pages (`main` branch, root directory)

---

## Folder Structure

```text
.
├── index.html                              # Semantic HTML5 shell & SEO metadata
├── css/
│   └── styles.css                          # Broadsheet palette, grid, dark sections & print CSS
├── js/
│   └── app.js                              # Dynamic JSON renderer, SVG morphing & GSAP reveals
├── data/
│   └── resume-data.json                    # Single source of truth for all resume content
├── assets/
│   ├── profile-photo.webp                  # Optimized portrait photo (WebP)
│   └── profile-photo.png                   # Fallback portrait photo (PNG)
├── articles/
│   ├── systematic-credit-spreads-nifty-banknifty.html                # LinkedIn derivatives article + 3 SVG charts
│   ├── systematic-credit-spreads-nifty-banknifty.md                  # Markdown archive saved in GitHub
│   ├── blockchain-financial-inclusion-india.html                     # Scopus 2026 paper reader + tables/chart
│   ├── blockchain-financial-inclusion-india.md                       # Scopus 2026 Markdown archive
│   ├── cryptocurrency-adoption-economic-empowerment-india.html       # ABDC 2025 paper reader + SEM diagram
│   └── cryptocurrency-adoption-economic-empowerment-india.md         # ABDC 2025 Markdown archive
├── Dr_Tanuj_Kumar_Yadav_Resume_2026.pdf    # Downloadable privacy-safe 2-page PDF resume
├── README.md                               # Project documentation
└── UPDATE_GUIDE.md                         # Step-by-step maintenance & publishing manual
```

---

## Local Preview Instructions

### Option 1: Local HTTP Server (Recommended — loads live `data/resume-data.json`)
Run from the project folder in PowerShell or Terminal:

```powershell
python -m http.server 8000
```

Then open **http://localhost:8000** in any browser.

### Option 2: Direct File Open
Double-click `index.html` to open it directly (`file:///...`). Embedded fallback data in `js/app.js` ensures the page renders immediately even without a local server.
