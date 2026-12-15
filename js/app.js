/* ==========================================================================
   DR. TANUJ KUMAR YADAV — DYNAMIC RESUME RENDERER, SVG MORPHING & INTERACTIONS
   ========================================================================== */

(function () {
  'use strict';

  /**
   * Embedded fallback copy of data/resume-data.json so index.html works even
   * when opened directly via file:// without a local HTTP server.
   * When served over HTTP/HTTPS (GitHub Pages or local dev server),
   * data/resume-data.json takes priority.
   */
  const EMBEDDED_RESUME_DATA = {
    meta: {
      brandMark: 'DR. TANUJ',
      volume: 'VOL. MMXXVI',
      edition: 'EDITION: DEC 2026',
      mastheadLocation: 'REWARI, HARYANA'
    },
    profile: {
      name: 'DR. TANUJ KUMAR YADAV',
      shortName: 'Dr. Tanuj Kumar Yadav',
      headline:
        'Doctorate in Commerce (FinTech & Financial Markets) | Corporate Administration & Operations | Quantitative Equity & Derivatives Strategist | UGC-NET Qualified (Commerce & HRM)',
      photo: 'assets/profile-photo.webp',
      photoFallback: 'assets/profile-photo.png',
      country: 'INDIA',
      location: 'Puran Nagar, Rewari, Haryana 123401, India',
      locationBadge: 'BASED IN PURAN NAGAR, REWARI (HR), 123401',
      email: 'raotanujkumaryadav@gmail.com',
      phone: '',
      links: {
        linkedin: '',
        github: 'https://github.com/tanujky',
        pdfResume: 'Dr_Tanuj_Kumar_Yadav_Resume_2026.pdf'
      }
    },
    featuredArticle: {
      kicker: 'FEATURED LINKEDIN ARTICLE • QUANTITATIVE DERIVATIVES',
      title: 'Systematic Credit Spreads on NIFTY & BANKNIFTY: Engineering Defined-Risk Compounding in the Indian Derivatives Market',
      summary: 'Worked NIFTY 50 (65-unit lot) Bull Put Spread • SEBI Dec 2026 VWAP & Expiry Rules • 21-to-7 DTE Theta Sweet Spot • 3 Quantitative Charts & 5-Point Risk Checklist',
      pageUrl: 'articles/systematic-credit-spreads-nifty-banknifty.html',
      githubMdUrl: 'https://github.com/tanujky/tanujky.github.io/blob/main/articles/systematic-credit-spreads-nifty-banknifty.md',
      linkedinPostUrl: '',
      publishedPapers: [
        { label: 'SCOPUS PAPER (2026) →', url: 'articles/blockchain-financial-inclusion-india.html' },
        { label: 'ABDC PAPER (2025) →', url: 'articles/cryptocurrency-adoption-economic-empowerment-india.html' },
        { label: 'OPTION GREEKS MONOGRAPH →', url: 'articles/decoding-option-greeks-indian-derivatives-market.html' },
        { label: '5 DERIVATIVES PAPERS ↓', url: '#research' }
      ]
    },
    tickerItems: [
      { label: 'DEGREE', value: 'PH.D. COMMERCE (DEC 2026)', tone: 'green' },
      { label: 'QUALIFICATION', value: 'DUAL UGC-NET (COMMERCE & HRM)', tone: 'amber' },
      { label: 'INDEXING', value: 'SCOPUS (2026) & ABDC (2025)', tone: 'green' },
      { label: 'MARKETS', value: 'EQUITY & DERIVATIVES STRATEGY', tone: 'neutral' },
      { label: 'OPERATIONS', value: '70 WPM • TALLY ERP • PYTHON', tone: 'neutral' }
    ],
    about: {
      label: 'ABOUT',
      paragraphs: [
        'Doctorate in Commerce (Completed — December 2026, Alabbar School of Management, Raffles University, Neemrana) and dual UGC-NET qualifier (Commerce & Human Resource Management) bridging rigorous FinTech scholarship with disciplined corporate administration and quantitative capital markets analysis.',
        'Doctoral research investigates cryptocurrency adoption, blockchain architecture, and structural impacts on the Indian financial market — substantiated by peer-reviewed publications in Scopus (European Economic Letters, 2026) and ABDC (Advances in Consumer Research, 2025) alongside national conference presentations on MSME growth and India 2047.',
        'Combines independent Indian equity & derivatives portfolio management with high-precision operational execution — backed by an ICSSR-sponsored Research Methodology certification (Grade B+), verified 70 WPM corporate typing, Tally ERP, Python workflow automation, and multi-OS fluency.'
      ],
      highlights: [
        { k: 'THESIS', v: 'A Critical Study on Impact of Cryptocurrency on Indian Financial Market' },
        { k: 'FOCUS', v: 'FinTech & Financial Inclusion • Corporate Administration • Quantitative Markets' },
        { k: 'METHODS', v: 'ICSSR Structural Data Auditing (Grade B+) • Technical & Fundamental Analysis' }
      ]
    },
    trajectory: {
      sectionTitle: 'MARKET & ACADEMIC TRAJECTORY',
      subtitle: 'Interactive milestone curve mapping scholarly credentials & quantitative market progression (2014 – 2026)',
      milestones: [
        {
          year: '2014',
          code: 'B.COM',
          title: 'Bachelor of Commerce',
          detail: 'S.S. Jain Subodh Commerce & Art College, University of Rajasthan, Jaipur (2011–2014)',
          value: 24,
          candle: { open: 18, high: 27, low: 16, close: 24 },
          tag: 'FOUNDATION'
        },
        {
          year: '2016',
          code: 'M.COM',
          title: 'Master of Commerce',
          detail: 'Guru Jambheshwar University of Science & Technology, Hisar (2014–2016)',
          value: 38,
          candle: { open: 24, high: 41, low: 22, close: 38 },
          tag: 'POSTGRAD'
        },
        {
          year: '2019',
          code: 'NET-HRM',
          title: 'UGC-NET (HRM / IR / LW)',
          detail: 'Qualified UGC-NET in Human Resource Management, Personnel Management, IR & Labor Welfare (Dec 2019)',
          value: 52,
          candle: { open: 38, high: 55, low: 36, close: 52 },
          tag: 'NATIONAL ELIGIBILITY'
        },
        {
          year: '2020',
          code: 'NET-COM',
          title: 'UGC-NET (Commerce)',
          detail: 'Qualified second UGC-NET in Commerce (Nov 2020) — Dual National Eligibility Milestone',
          value: 64,
          candle: { open: 52, high: 68, low: 50, close: 64 },
          tag: 'DUAL UGC-NET'
        },
        {
          year: '2023',
          code: 'CONF',
          title: 'National Conferences (2022–23)',
          detail: 'Presented Cryptocurrency & Blockchain inclusion research at INDIA 2.0 (2022) & MSME Growth Conference (2023)',
          value: 74,
          candle: { open: 64, high: 77, low: 61, close: 74 },
          tag: 'SYNTHESIS'
        },
        {
          year: '2025',
          code: 'ABDC+ICSSR',
          title: 'ABDC Paper & ICSSR Course',
          detail: 'Published in Advances in Consumer Research (Mar 2025) & completed ICSSR 10-Day Research Methodology (Grade B+)',
          value: 86,
          candle: { open: 74, high: 89, low: 72, close: 86 },
          tag: 'PEER-REVIEWED'
        },
        {
          year: 'DEC 2026',
          code: 'PH.D.+SCOPUS',
          title: 'Ph.D. Completed & Scopus Paper',
          detail: 'Awarded Ph.D. in Commerce (Raffles University) & published in European Economic Letters (Scopus, Vol. 16, Issue 1)',
          value: 98,
          candle: { open: 86, high: 100, low: 84, close: 98 },
          tag: 'DOCTORATE'
        }
      ]
    },
    experience: [
      {
        role: 'DOCTORAL RESEARCHER — FINTECH, CRYPTOCURRENCY & INDIAN FINANCIAL MARKETS',
        organization: 'Alabbar School of Management, Raffles University, Neemrana',
        period: 'COMPLETED DEC 2026',
        categories: ['academic', 'finance'],
        bullets: [
          'Completed doctoral dissertation titled "A Critical Study on Impact of Cryptocurrency on Indian Financial Market", analyzing digital asset adoption, investor behavior, and financial infrastructure.',
          'Published peer-reviewed empirical and conceptual research in Scopus-indexed (European Economic Letters, 2026) and ABDC-indexed (Advances in Consumer Research, 2025) journals.',
          'Presented policy-oriented findings on blockchain financial inclusion and MSME economic transformation at national academic conferences (2022 & 2023).'
        ]
      },
      {
        role: 'INDEPENDENT PORTFOLIO MANAGER & QUANTITATIVE MARKET ANALYST',
        organization: 'Indian Stock Market — Select Client Portfolio Advisory',
        period: 'ACTIVE PURSUIT',
        categories: ['finance'],
        bullets: [
          'Manages equity and derivatives portfolios for a select group of clients using disciplined risk-reward sizing and systematic market tracking.',
          'Conducts deep technical price-action studies alongside fundamental balance-sheet and macro-economic valuation across Indian equities.',
          'Applies Python-driven data workflows and structured research logs to refine strategy consistency and market responsiveness.'
        ]
      },
      {
        role: 'CORPORATE ADMINISTRATION, OPERATIONS & MSME STRATEGY SPECIALIST',
        organization: 'Administrative Governance, Tally ERP & Macro-Economic Workflows',
        period: 'ACTIVE',
        categories: ['admin', 'finance'],
        bullets: [
          'Delivers disciplined administrative coordination, structured documentation, and rapid execution backed by a verified 70 WPM corporate typing speed.',
          'Proficient in Tally ERP financial record-keeping, advanced MS Office Suite workflows, and mind-mapped operational architectures across Windows, macOS, and Linux.',
          'Synthesizes MSME sector dynamics, regulatory updates, and technology-driven market shifts into actionable operational insights.'
        ]
      }
    ],
    researchAndProjects: [
      {
        type: 'DOCTORAL DISSERTATION • PH.D. COMMERCE',
        year: 'DEC 2026',
        title: 'A Critical Study on Impact of Cryptocurrency on Indian Financial Market',
        venue: 'Alabbar School of Management, Raffles University, Neemrana',
        description:
          'Comprehensive doctoral investigation evaluating cryptocurrency adoption dynamics, decentralized market risks, regulatory implications, and structural effects on India\'s financial ecosystem.',
        categories: ['academic', 'finance'],
        badge: 'COMPLETED DEC 2026'
      },
      {
        type: 'RESEARCH PAPER • SCOPUS INDEXED',
        year: '2026',
        title: 'Blockchain and Financial Inclusion in India: A New Era for the Unbanked',
        venue: 'European Economic Letters • Vol. 16, Issue 1 (2026), pp. 834–844 • ISSN 2323-5233',
        description:
          'Co-authored with Dr. Manoj Kumar Meet, Prof. Sanjeev Kumar, and Dr. Deepak Dixit. Empirical correlation study (2017–2024) demonstrating strong positive associations between blockchain usage (r = +0.97), awareness (r = +0.95), and India\'s Financial Inclusion Index.',
        categories: ['academic', 'finance'],
        badge: 'SCOPUS',
        pageUrl: 'articles/blockchain-financial-inclusion-india.html',
        githubMdUrl: 'https://github.com/tanujky/tanujky.github.io/blob/main/articles/blockchain-financial-inclusion-india.md'
      },
      {
        type: 'RESEARCH PAPER • ABDC INDEXED',
        year: 'MAR 2025',
        title: 'Cryptocurrency Adoption and Economic Empowerment: Transforming Financial Inclusion in India\'s Emerging Markets',
        venue: 'Advances in Consumer Research • Vol. 2, Issue 2, March 2025, pp. 1159–1171',
        description:
          'Co-authored with Dr. Manoj Kumar Meet, Dr. Deepak Dixit, and Prof. Sanjeev Kumar. Structural Equation Modeling (SEM, N = 1,500) confirming significant positive paths from cryptocurrency adoption to financial inclusion (β = 0.45), user satisfaction (β = 0.52), trust (β = 0.33), and economic empowerment (β = 0.48).',
        categories: ['academic', 'finance'],
        badge: 'ABDC',
        pageUrl: 'articles/cryptocurrency-adoption-economic-empowerment-india.html',
        githubMdUrl: 'https://github.com/tanujky/tanujky.github.io/blob/main/articles/cryptocurrency-adoption-economic-empowerment-india.md'
      },
      {
        type: 'DERIVATIVES MONOGRAPH • FIRST- & SECOND-ORDER GREEKS',
        year: 'DEC 2026',
        title: 'Decoding Option Greeks in the Indian Derivatives Market: A Comprehensive Practitioner and Empirical Guide to First- and Second-Order Sensitivities on NSE',
        venue: 'Indian Equity Derivatives Research Series • 4,356 Words • 6 Quantitative Charts (300 DPI) • Interactive BSM Lab',
        description:
          'Exhaustive practitioner and empirical guide calibrated to Nifty 50 (Spot 25,930, 65-unit lot, Tuesday expiry, r = 6.50%, q = 1.20%). Models all 8 Greeks (Δ, Θ, V, ρ, Γ, Vanna, Charm, Vomma), RBI MPC VIX crush, 90-day Bull Put Spread stress testing, and ₹10 Lakh portfolio Greek budgeting with APA 7th citations.',
        categories: ['finance', 'academic'],
        badge: 'MONOGRAPH',
        pageUrl: 'articles/decoding-option-greeks-indian-derivatives-market.html',
        githubMdUrl: 'https://github.com/tanujky/tanujky.github.io/blob/main/articles/decoding-option-greeks-indian-derivatives-market.md',
        docxUrl: 'assets/articles/docx/Decoding_Option_Greeks_Indian_Derivatives_Market.docx'
      },
      {
        type: 'DERIVATIVES WORKING PAPER 01 • NIFTY 50 (65 LOT)',
        year: 'DEC 2026',
        title: 'Harvesting the Indian Variance Risk Premium: Why Hedged 90-Day Credit Spreads Outlast Weekly Expiry Noise',
        venue: 'Indian Equity Derivatives Research Series • 2,545 Words • 3 Quantitative Figures',
        description:
          'Demonstrates the persistent +3.25 vol-point India VIX vs. realized volatility spread (2019–2026), compares 7/30/90-DTE Theta-Gamma decay, and models a worked 90-day Nifty 25,000/24,200 Bull Put Spread (₹10,725 credit/lot, 24,835 breakeven).',
        categories: ['finance', 'academic'],
        badge: 'WORKING PAPER',
        pageUrl: 'articles/harvesting-indian-variance-risk-premium-90day-spreads.html',
        githubMdUrl: 'https://github.com/tanujky/tanujky.github.io/blob/main/articles/01_Harvesting_Indian_Variance_Risk_Premium_90Day_Spreads.md',
        docxUrl: 'assets/articles/docx/01_Harvesting_Indian_Variance_Risk_Premium_90Day_Spreads.docx'
      },
      {
        type: 'DERIVATIVES WORKING PAPER 02 • CAPITAL & STT',
        year: 'DEC 2026',
        title: 'The Margin Shield: How Defined-Risk Spreads Fix Capital Efficiency After NSE\'s Lot-Size and STT Reset',
        venue: 'Indian Equity Derivatives Research Series • 2,161 Words • 2 Quantitative Figures',
        description:
          'Benchmarks a ₹10 Lakh account across Nifty (65), Bank Nifty (30), FinNifty (60), and Midcap Nifty (120) under Budget 2026\'s 0.15% option STT—showing Iron Condors cut margin 65.7%, boost ROCE from 19.6% to 28.4%, and save ₹44,557/yr over weekly churn.',
        categories: ['finance', 'academic'],
        badge: 'WORKING PAPER',
        pageUrl: 'articles/margin-shield-capital-efficiency-defined-risk-spreads.html',
        githubMdUrl: 'https://github.com/tanujky/tanujky.github.io/blob/main/articles/02_Margin_Shield_Capital_Efficiency_Defined_Risk_Spreads.md',
        docxUrl: 'assets/articles/docx/02_Margin_Shield_Capital_Efficiency_Defined_Risk_Spreads.docx'
      },
      {
        type: 'DERIVATIVES WORKING PAPER 03 • DYNAMIC HEDGING',
        year: 'DEC 2026',
        title: 'Selling Time Without Losing Sleep: Dynamic Delta Adjustments and Tail-Risk Hedging on Nifty 50',
        venue: 'Indian Equity Derivatives Research Series • 2,200+ Words • 2 Quantitative Figures',
        description:
          'Presents a 3-Act stress-test managing a Nifty 26,000 Bull Put Spread through a 900-point correction (VIX 14.2% to 21.5%) using −0.45 Δ triggers, zero-margin Iron Condor conversions, net-credit rolls, and a 4-regime VIX sizing matrix.',
        categories: ['finance', 'academic'],
        badge: 'WORKING PAPER',
        pageUrl: 'articles/selling-time-without-losing-sleep-dynamic-adjustments.html',
        githubMdUrl: 'https://github.com/tanujky/tanujky.github.io/blob/main/articles/03_Selling_Time_Without_Losing_Sleep_Dynamic_Adjustments.md',
        docxUrl: 'assets/articles/docx/03_Selling_Time_Without_Losing_Sleep_Dynamic_Adjustments.docx'
      },
      {
        type: 'DERIVATIVES WORKING PAPER 04 • BEHAVIORAL EXPECTANCY',
        year: 'DEC 2026',
        title: 'The Hidden Cost of Over-Automation: Why Slowing Down to Positional Hedged Spreads Beats Chasing Intraday Theta',
        venue: 'Indian Equity Derivatives Research Series • 2,009 Words • 2 Quantitative Figures',
        description:
          '100-trade simulation on ₹10 Lakh capital demonstrating how 15% early profit-taking, slippage, and 1 failed API exit order flip an intraday algo from +18.0% to −9.0%, whereas 12 positional 90-day hedged spreads compound at +21.6% net.',
        categories: ['finance', 'academic'],
        badge: 'WORKING PAPER',
        pageUrl: 'articles/hidden-cost-of-over-automation-positional-psychology.html',
        githubMdUrl: 'https://github.com/tanujky/tanujky.github.io/blob/main/articles/04_Hidden_Cost_Of_Over_Automation_Positional_Psychology.md',
        docxUrl: 'assets/articles/docx/04_Hidden_Cost_Of_Over_Automation_Positional_Psychology.docx'
      },
      {
        type: 'APPLIED STRATEGY & AUTOMATION',
        year: 'ONGOING',
        title: 'Quantitative Equity Screening & Multi-OS Operational Workflows',
        venue: 'Indian Capital Markets & Corporate Administration Stack',
        description:
          'Combines Python scripting, mind-mapping frameworks, Tally ERP, and technical/fundamental market analytics to streamline research and executive reporting.',
        categories: ['finance', 'admin'],
        badge: 'FINANCE & TECH'
      }
    ],
    skills: {
      containerTitle: 'CORE COMPETENCIES & TECHNICAL STACK',
      groups: [
        {
          groupTitle: 'FINANCIAL MARKETS & RESEARCH',
          items: [
            { name: 'Financial Markets & FinTech Research', category: 'finance' },
            { name: 'Cryptocurrency & Blockchain Economics', category: 'academic' },
            { name: 'Quantitative Equity & Derivatives Strategy', category: 'finance' },
            { name: 'Technical & Fundamental Stock Analysis', category: 'finance' },
            { name: 'Systematic Portfolio Management', category: 'finance' },
            { name: 'Quantitative Research & Structural Data Auditing', category: 'academic' },
            { name: 'Higher Education Instruction & Academic Writing', category: 'academic' }
          ]
        },
        {
          groupTitle: 'CORPORATE ADMINISTRATION & GOVERNANCE',
          items: [
            { name: 'Corporate Administration & Operations', category: 'admin' },
            { name: 'Human Resource Management & Industrial Relations', category: 'admin' },
            { name: 'MSME & Macro-Economic Synthesis', category: 'admin' },
            { name: 'Stakeholder Communication & Public Speaking', category: 'admin' },
            { name: 'Verified 70 WPM Corporate Typing', category: 'admin' }
          ]
        },
        {
          groupTitle: 'PROGRAMMING & MULTI-OS AUTOMATION',
          items: [
            { name: 'Python (Development Logic & Workflow Automation)', category: 'admin' },
            { name: 'Tally ERP', category: 'admin' },
            { name: 'MS Office Suite (Word, Excel, PowerPoint)', category: 'admin' },
            { name: 'Multi-Platform OS (Windows, macOS, Linux)', category: 'admin' },
            { name: 'Mind Mapping & Abstract Data Management', category: 'academic' }
          ]
        }
      ]
    },
    education: [
      {
        degree: 'PH.D. IN COMMERCE (COMPLETED — DECEMBER 2026)',
        institution: 'Alabbar School of Management, Raffles University, Neemrana',
        period: 'COMPLETED 12/2026',
        detail: 'Doctoral Thesis: "A Critical Study on Impact of Cryptocurrency on Indian Financial Market"'
      },
      {
        degree: 'UGC-NET — COMMERCE',
        institution: 'University Grants Commission — National Eligibility Test',
        period: 'QUALIFIED NOV 2020',
        detail: 'National qualification for Assistant Professor & Higher Education Scholarship in Commerce.'
      },
      {
        degree: 'UGC-NET — HRM / PERSONNEL MANAGEMENT / INDUSTRIAL RELATIONS / LABOR WELFARE',
        institution: 'University Grants Commission — National Eligibility Test',
        period: 'QUALIFIED DEC 2019',
        detail: 'National qualification in Human Resource Management, Industrial Relations & Labor Welfare.'
      },
      {
        degree: 'MASTER OF COMMERCE (M.COM)',
        institution: 'Guru Jambheshwar University, Hisar',
        period: '2014 – 2016',
        detail: 'Postgraduate specialization in Commerce, Finance & Management.'
      },
      {
        degree: 'BACHELOR OF COMMERCE (B.COM)',
        institution: 'S.S. Jain Subodh Commerce & Art College, University of Rajasthan, Jaipur',
        period: '2011 – 2014',
        detail: 'Undergraduate foundation in Accounting, Business Administration & Economics.'
      }
    ],
    certifications: [
      {
        title: 'National Conference: "India 2.0: Vision for India 2047"',
        issuer: 'Organized by Raffles University (Two-day event)',
        period: 'TWO-DAY EVENT',
        description:
          'National Conference: "India 2.0: Vision for India 2047" organized by Raffles University (Two-day event).'
      },
      {
        title: 'National Conference: "Contribution of MSMEs to the Growth of Indian Economy"',
        issuer: 'Organized by Raffles University (Two-day event)',
        period: 'TWO-DAY EVENT',
        description:
          'National Conference: "Contribution of MSMEs to the Growth of Indian Economy" organized by Raffles University (Two-day event).'
      },
      {
        title: 'Research Workshop: 10-Day Research Methodology Course',
        issuer: 'Sponsored by ICSSR • School of Management Studies, Sangam University, Bhilwara, Rajasthan',
        period: 'ICSSR SPONSORED',
        description:
          'Successfully completed a 10-Day Research Methodology Course sponsored by ICSSR, hosted by the School of Management Studies, Sangam University, Bhilwara, Rajasthan.'
      }
    ],
    beyondDesk: [
      { icon: 'chess', label: 'CHESS & STRATEGIC PLANNING' },
      { icon: 'book', label: 'LITERATURE & CORPORATE BIOGRAPHIES' },
      { icon: 'cpu', label: 'TECH & WORKFLOW AUTOMATION' },
      { icon: 'pen', label: 'CALLIGRAPHY & REALISTIC SKETCHING' },
      { icon: 'mountain', label: 'GYM & HIGH-ALTITUDE TREKKING' }
    ],
    languages: ['ENGLISH (BILINGUAL FLUENCY)', 'HINDI (BILINGUAL FLUENCY)'],
    contact: {
      heading: "LET'S\nTALK.",
      subtext:
        'Open to Corporate Administration, FinTech & Financial Markets Strategy, Quantitative Research, and University Faculty Roles.',
      web3formsAccessKey: '',
      formspreeEndpoint: ''
    }
  };

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  function showToast(message) {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('is-visible');
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => {
      toast.classList.remove('is-visible');
    }, 2800);
  }

  async function loadResumeData() {
    try {
      const response = await fetch('data/resume-data.json', { cache: 'no-store' });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return await response.json();
    } catch (_) {
      return EMBEDDED_RESUME_DATA;
    }
  }

  function renderHeaderAndTicker(data) {
    const brand = document.getElementById('brand-mark');
    if (brand && data.meta?.brandMark) brand.textContent = data.meta.brandMark;

    const dateline = document.getElementById('dateline-text');
    if (dateline && data.meta) {
      dateline.textContent = `${data.meta.mastheadLocation} • ${data.meta.volume} • ${data.meta.edition} • ${data.profile.name}`;
    }

    const track = document.getElementById('ticker-track');
    if (track && Array.isArray(data.tickerItems)) {
      track.innerHTML = '';
      // Duplicate items so infinite CSS marquee loops seamlessly
      const doubled = [...data.tickerItems, ...data.tickerItems];
      doubled.forEach((item) => {
        const span = el('span', 'ticker-item');
        span.appendChild(el('span', 'ticker-key', item.label + ':'));
        const val = el('span', `ticker-val tone-${item.tone || 'neutral'}`, item.value);
        span.appendChild(val);
        track.appendChild(span);
      });
    }
  }

  function renderHero(data) {
    const p = data.profile;
    const nameEl = document.getElementById('hero-name');
    if (nameEl) nameEl.textContent = p.name;

    const headEl = document.getElementById('hero-headline');
    if (headEl) headEl.textContent = p.headline;

    const imgEl = document.getElementById('profile-photo');
    if (imgEl && p.photoFallback) {
      imgEl.src = p.photoFallback;
    }

    const badgesWrap = document.getElementById('hero-badges');
    if (badgesWrap) {
      badgesWrap.innerHTML = '';
      badgesWrap.appendChild(el('span', 'editorial-badge accent-green', 'PH.D. COMMERCE • COMPLETED DEC 2026'));
      badgesWrap.appendChild(el('span', 'editorial-badge', `COUNTRY OF RESIDENCE: ${p.country}`));
      badgesWrap.appendChild(el('span', 'editorial-badge', p.locationBadge));
      if (p.phone && p.phone.trim()) {
        badgesWrap.appendChild(el('span', 'editorial-badge', `TEL: ${p.phone.trim()}`));
      }
    }

    const downloadBtn = document.getElementById('btn-download-pdf');
    if (downloadBtn && p.links?.pdfResume) {
      downloadBtn.href = p.links.pdfResume;
    }

    const artWrap = document.getElementById('hero-featured-article');
    const fa = data.featuredArticle;
    if (artWrap && fa) {
      artWrap.innerHTML = '';
      artWrap.appendChild(el('div', 'featured-article-kicker', fa.kicker));
      const titleLink = el('a', 'featured-article-title', fa.title);
      titleLink.href = fa.pageUrl;
      artWrap.appendChild(titleLink);
      artWrap.appendChild(el('p', 'featured-article-summary', fa.summary));

      const linksRow = el('div', 'featured-article-links');
      const readBtn = el('a', 'btn-editorial btn-solid', 'READ FULL ARTICLE →');
      readBtn.href = fa.pageUrl;
      linksRow.appendChild(readBtn);

      if (fa.githubMdUrl) {
        const ghBtn = el('a', 'btn-editorial btn-outline', 'GITHUB ARCHIVE (.MD) ↗');
        ghBtn.href = fa.githubMdUrl;
        ghBtn.target = '_blank';
        ghBtn.rel = 'noopener noreferrer';
        linksRow.appendChild(ghBtn);
      }
      if (fa.linkedinPostUrl && fa.linkedinPostUrl.trim()) {
        const liBtn = el('a', 'btn-editorial btn-outline', 'LINKEDIN POST ↗');
        liBtn.href = fa.linkedinPostUrl.trim();
        liBtn.target = '_blank';
        liBtn.rel = 'noopener noreferrer';
        linksRow.appendChild(liBtn);
      }
      if (Array.isArray(fa.publishedPapers)) {
        fa.publishedPapers.forEach((pp) => {
          const ppBtn = el('a', 'btn-editorial btn-outline', pp.label);
          ppBtn.href = pp.url;
          linksRow.appendChild(ppBtn);
        });
      }
      artWrap.appendChild(linksRow);
    }
  }

  function renderAbout(data) {
    const about = data.about;
    const heading = document.getElementById('about-heading');
    if (heading) heading.textContent = about.label || 'ABOUT';

    const paraWrap = document.getElementById('about-paragraphs');
    if (paraWrap) {
      paraWrap.innerHTML = '';
      about.paragraphs.forEach((txt) => {
        paraWrap.appendChild(el('p', '', txt));
      });
    }

    const ledgerWrap = document.getElementById('about-highlights');
    if (ledgerWrap && Array.isArray(about.highlights)) {
      ledgerWrap.innerHTML = '';
      about.highlights.forEach((row) => {
        const r = el('div', 'ledger-row');
        r.appendChild(el('div', 'ledger-k', row.k));
        r.appendChild(el('div', 'ledger-v', row.v));
        ledgerWrap.appendChild(r);
      });
    }
  }

  function renderExperience(data) {
    const wrap = document.getElementById('experience-list');
    if (!wrap) return;
    wrap.innerHTML = '';
    data.experience.forEach((item) => {
      const card = el('article', 'timeline-card reveal-item');
      const head = el('div', 'card-head');
      head.appendChild(el('h3', 'card-title', item.role));
      head.appendChild(el('span', 'card-period', item.period));
      card.appendChild(head);
      card.appendChild(el('div', 'card-org', item.organization));

      if (Array.isArray(item.bullets)) {
        const ul = el('ul', 'card-bullets');
        item.bullets.forEach((b) => ul.appendChild(el('li', '', b)));
        card.appendChild(ul);
      }
      wrap.appendChild(card);
    });
  }

  function renderResearch(data) {
    const wrap = document.getElementById('research-list');
    if (!wrap) return;
    wrap.innerHTML = '';
    data.researchAndProjects.forEach((item) => {
      const card = el('article', 'timeline-card reveal-item');
      card.dataset.categories = (item.categories || []).join(',');

      const kicker = el(
        'div',
        `card-kicker ${item.badge === 'SCOPUS' || item.badge === 'COMPLETED DEC 2026' ? 'is-scopus' : ''}`,
        item.type
      );
      card.appendChild(kicker);

      const head = el('div', 'card-head');
      head.appendChild(el('h3', 'card-title', item.title));
      head.appendChild(el('span', 'card-period', item.year));
      card.appendChild(head);

      card.appendChild(el('div', 'card-org', item.venue));
      card.appendChild(el('p', 'card-desc', item.description));

      if (item.badge) {
        card.appendChild(el('span', 'card-badge-inline', item.badge));
      }
      if (item.pageUrl || item.githubMdUrl || item.docxUrl) {
        const cardActions = el('div', 'card-links-row');
        if (item.pageUrl) {
          const readL = el('a', 'card-action-link is-primary', 'READ FULL PAPER →');
          readL.href = item.pageUrl;
          cardActions.appendChild(readL);
        }
        if (item.docxUrl) {
          const docL = el('a', 'card-action-link', 'DOWNLOAD (.DOCX) ↓');
          docL.href = item.docxUrl;
          docL.setAttribute('download', '');
          cardActions.appendChild(docL);
        }
        if (item.githubMdUrl) {
          const mdL = el('a', 'card-action-link', 'GITHUB ARCHIVE (.MD) ↗');
          mdL.href = item.githubMdUrl;
          mdL.target = '_blank';
          mdL.rel = 'noopener noreferrer';
          cardActions.appendChild(mdL);
        }
        card.appendChild(cardActions);
      }
      wrap.appendChild(card);
    });
  }

  function renderSkills(data) {
    const titleEl = document.getElementById('skills-container-title');
    if (titleEl && data.skills?.containerTitle) {
      titleEl.textContent = data.skills.containerTitle;
    }

    const wrap = document.getElementById('skills-groups');
    if (!wrap || !data.skills?.groups) return;
    wrap.innerHTML = '';

    data.skills.groups.forEach((group) => {
      const gDiv = el('div', 'skill-group');
      gDiv.appendChild(el('div', 'skill-group-title', group.groupTitle));
      const pillsWrap = el('div', 'skill-pills-wrap');
      group.items.forEach((skill) => {
        const pill = el('div', 'skill-pill');
        pill.dataset.category = skill.category || 'all';
        pill.appendChild(el('span', '', skill.name));
        pillsWrap.appendChild(pill);
      });
      gDiv.appendChild(pillsWrap);
      wrap.appendChild(gDiv);
    });
  }

  function renderEducation(data) {
    const wrap = document.getElementById('education-list');
    if (!wrap) return;
    wrap.innerHTML = '';
    data.education.forEach((ed) => {
      const card = el('article', 'timeline-card reveal-item');
      const head = el('div', 'card-head');
      head.appendChild(el('h3', 'card-title', ed.degree));
      head.appendChild(el('span', 'card-period', ed.period));
      card.appendChild(head);
      card.appendChild(el('div', 'card-org', ed.institution));
      if (ed.detail) card.appendChild(el('p', 'card-desc', ed.detail));
      wrap.appendChild(card);
    });
  }

  function renderCertifications(data) {
    const heading = document.getElementById('certifications-heading');
    if (heading) heading.textContent = `CERTIFICATIONS & WORKSHOPS (${data.certifications.length})`;

    const wrap = document.getElementById('certifications-list');
    if (!wrap) return;
    wrap.innerHTML = '';
    data.certifications.forEach((cert) => {
      const card = el('article', 'timeline-card reveal-item');
      const head = el('div', 'card-head');
      head.appendChild(el('h3', 'card-title', cert.title));
      head.appendChild(el('span', 'card-period', cert.period));
      card.appendChild(head);
      card.appendChild(el('div', 'card-org', cert.issuer));
      card.appendChild(el('p', 'card-desc', cert.description));
      wrap.appendChild(card);
    });
  }

  function renderContactAndFooter(data) {
    const c = data.contact;
    const p = data.profile;

    const headEl = document.getElementById('contact-heading');
    if (headEl && c.heading) {
      headEl.innerHTML = c.heading.replace('\n', '<br />');
    }

    const subEl = document.getElementById('contact-subtext');
    if (subEl) subEl.textContent = c.subtext;

    const emailLink = document.getElementById('contact-email-link');
    if (emailLink) {
      emailLink.href = `mailto:${p.email}`;
      emailLink.textContent = p.email;
    }

    const metaGrid = document.getElementById('contact-meta-grid');
    if (metaGrid) {
      metaGrid.innerHTML = '';
      metaGrid.appendChild(el('div', '', `COUNTRY OF RESIDENCE — ${p.country}`));
      metaGrid.appendChild(el('div', '', `LOCATION — ${p.location.toUpperCase()}`));
      if (p.phone && p.phone.trim()) {
        metaGrid.appendChild(el('div', '', `TELEPHONE — ${p.phone.trim()}`));
      }
    }

    const socialRow = document.getElementById('social-links-row');
    if (socialRow) {
      socialRow.innerHTML = '';
      if (p.links?.linkedin) {
        const a = el('a', 'social-pill', 'LINKEDIN ↗');
        a.href = p.links.linkedin;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        socialRow.appendChild(a);
      }
      if (p.links?.github) {
        const a = el('a', 'social-pill', 'GITHUB ↗');
        a.href = p.links.github;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        socialRow.appendChild(a);
      }
      if (p.links?.pdfResume) {
        const a = el('a', 'social-pill', 'DOWNLOAD PDF DOSSIER ↓');
        a.href = p.links.pdfResume;
        a.setAttribute('download', p.links.pdfResume);
        socialRow.appendChild(a);
      }
    }

    const langRow = document.getElementById('languages-row');
    if (langRow && Array.isArray(data.languages)) {
      langRow.innerHTML = '';
      data.languages.forEach((lang) => {
        langRow.appendChild(el('span', 'lang-pill', lang));
      });
    }

    const beyondWrap = document.getElementById('beyond-desk-list');
    if (beyondWrap && Array.isArray(data.beyondDesk)) {
      beyondWrap.innerHTML = '';
      data.beyondDesk.forEach((b) => {
        beyondWrap.appendChild(el('span', 'beyond-pill', b.label));
      });
    }
  }

  /* ========================================================================
     INTERACTIVE SVG TRAJECTORY CHART + SMOOTH SVG PATH MORPHING
     ======================================================================== */

  function initTrajectoryChart(data) {
    const traj = data.trajectory;
    if (!traj || !Array.isArray(traj.milestones) || traj.milestones.length === 0) return;

    const titleEl = document.getElementById('trajectory-title');
    if (titleEl) titleEl.textContent = traj.sectionTitle;
    const subEl = document.getElementById('trajectory-subtitle');
    if (subEl) subEl.textContent = traj.subtitle;

    const svgNS = 'http://www.w3.org/2000/svg';
    const gridG = document.getElementById('chart-grid');
    const candlesG = document.getElementById('chart-candles');
    const areaPath = document.getElementById('chart-area-path');
    const linePath = document.getElementById('chart-line-path');
    const nodesG = document.getElementById('chart-nodes');
    if (!gridG || !candlesG || !areaPath || !linePath || !nodesG) return;

    const W = 820;
    const H = 290;
    const padL = 54;
    const padR = 46;
    const padT = 26;
    const padB = 46;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const ms = traj.milestones;

    const toX = (i) => padL + (i / Math.max(ms.length - 1, 1)) * plotW;
    const toY = (val) => padT + plotH - (val / 100) * plotH;

    // Grid lines
    gridG.innerHTML = '';
    [25, 50, 75, 100].forEach((val) => {
      const y = toY(val);
      const line = document.createElementNS(svgNS, 'line');
      line.setAttribute('x1', padL);
      line.setAttribute('x2', W - padR);
      line.setAttribute('y1', y);
      line.setAttribute('y2', y);
      line.setAttribute('stroke', 'rgba(10,10,10,0.12)');
      line.setAttribute('stroke-dasharray', '3 4');
      gridG.appendChild(line);

      const lbl = document.createElementNS(svgNS, 'text');
      lbl.setAttribute('x', padL - 10);
      lbl.setAttribute('y', y + 3);
      lbl.setAttribute('text-anchor', 'end');
      lbl.setAttribute('font-size', '9');
      lbl.setAttribute('fill', '#66665C');
      lbl.textContent = val;
      gridG.appendChild(lbl);
    });

    // Candlesticks
    candlesG.innerHTML = '';
    ms.forEach((m, i) => {
      const x = toX(i);
      const wick = document.createElementNS(svgNS, 'line');
      wick.setAttribute('x1', x);
      wick.setAttribute('x2', x);
      wick.setAttribute('y1', toY(m.candle.high));
      wick.setAttribute('y2', toY(m.candle.low));
      wick.setAttribute('stroke', '#15803D');
      wick.setAttribute('stroke-width', '1.4');
      wick.setAttribute('opacity', '0.55');
      candlesG.appendChild(wick);

      const yTop = toY(Math.max(m.candle.open, m.candle.close));
      const yBot = toY(Math.min(m.candle.open, m.candle.close));
      const body = document.createElementNS(svgNS, 'rect');
      body.setAttribute('x', x - 6);
      body.setAttribute('y', yTop);
      body.setAttribute('width', '12');
      body.setAttribute('height', Math.max(4, yBot - yTop));
      body.setAttribute('fill', i === ms.length - 1 ? '#15803D' : 'rgba(21,128,61,0.35)');
      body.setAttribute('stroke', '#15803D');
      body.setAttribute('stroke-width', '1');
      candlesG.appendChild(body);
    });

    // Points for Academic Curve vs Quant Momentum Wave (same point count for smooth morphing!)
    const academicPts = ms.map((m, i) => ({ x: toX(i), y: toY(m.value) }));
    const quantPts = ms.map((m, i) => {
      const waveOffset = Math.sin(i * 1.15) * 9 + (i % 2 === 0 ? 4 : -5);
      const clamped = Math.max(12, Math.min(99, m.value + waveOffset));
      return { x: toX(i), y: toY(clamped) };
    });

    function buildSmoothPath(pts) {
      if (pts.length === 0) return '';
      let d = `M ${pts[0].x.toFixed(1)} ${pts[0].y.toFixed(1)}`;
      for (let i = 0; i < pts.length - 1; i++) {
        const p0 = pts[i];
        const p1 = pts[i + 1];
        const cx = ((p0.x + p1.x) / 2).toFixed(1);
        d += ` C ${cx} ${p0.y.toFixed(1)}, ${cx} ${p1.y.toFixed(1)}, ${p1.x.toFixed(1)} ${p1.y.toFixed(1)}`;
      }
      return d;
    }

    function buildAreaPath(pts) {
      const baseLine = (padT + plotH).toFixed(1);
      return `${buildSmoothPath(pts)} L ${pts[pts.length - 1].x.toFixed(1)} ${baseLine} L ${pts[0].x.toFixed(1)} ${baseLine} Z`;
    }

    let currentPts = academicPts.map((pt) => ({ ...pt }));
    linePath.setAttribute('d', buildSmoothPath(currentPts));
    areaPath.setAttribute('d', buildAreaPath(currentPts));

    // Nodes & X-axis labels
    nodesG.innerHTML = '';
    const nodeEls = [];
    ms.forEach((m, i) => {
      const g = document.createElementNS(svgNS, 'g');
      g.setAttribute('class', 'chart-node' + (i === ms.length - 1 ? ' is-selected' : ''));
      g.setAttribute('tabindex', '0');
      g.setAttribute('role', 'button');
      g.setAttribute('aria-label', `${m.year}: ${m.title}`);

      const ring = document.createElementNS(svgNS, 'circle');
      ring.setAttribute('class', 'node-ring');
      ring.setAttribute('cx', currentPts[i].x);
      ring.setAttribute('cy', currentPts[i].y);
      ring.setAttribute('r', '5.5');
      ring.setAttribute('fill', '#F4F3E6');
      ring.setAttribute('stroke', i === ms.length - 1 ? '#15803D' : '#0A0A0A');
      ring.setAttribute('stroke-width', '2');

      const yearLbl = document.createElementNS(svgNS, 'text');
      yearLbl.setAttribute('x', currentPts[i].x);
      yearLbl.setAttribute('y', H - 16);
      yearLbl.setAttribute('text-anchor', 'middle');
      yearLbl.setAttribute('font-size', '9.5');
      yearLbl.setAttribute('font-weight', i === ms.length - 1 ? '700' : '500');
      yearLbl.setAttribute('fill', i === ms.length - 1 ? '#15803D' : '#0A0A0A');
      yearLbl.textContent = m.year;

      const codeLbl = document.createElementNS(svgNS, 'text');
      codeLbl.setAttribute('x', currentPts[i].x);
      codeLbl.setAttribute('y', currentPts[i].y - 12);
      codeLbl.setAttribute('text-anchor', 'middle');
      codeLbl.setAttribute('font-size', '8.5');
      codeLbl.setAttribute('font-weight', '700');
      codeLbl.setAttribute('fill', '#1A1A1A');
      codeLbl.textContent = m.code;

      g.appendChild(ring);
      g.appendChild(yearLbl);
      g.appendChild(codeLbl);
      nodesG.appendChild(g);
      nodeEls.push({ g, ring, codeLbl, idx: i });

      const selectMilestone = () => {
        nodeEls.forEach((n) => n.g.classList.remove('is-selected'));
        g.classList.add('is-selected');
        document.getElementById('detail-year').textContent = m.year;
        document.getElementById('detail-tag').textContent = m.tag;
        document.getElementById('detail-title').textContent = m.title;
        document.getElementById('detail-desc').textContent = m.detail;
        const readout = document.getElementById('chart-active-readout');
        if (readout) readout.textContent = `${m.year} • ${m.code} • SCORE ${m.value}/100`;
      };

      g.addEventListener('mouseenter', selectMilestone);
      g.addEventListener('click', selectMilestone);
      g.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter' || ev.key === ' ') {
          ev.preventDefault();
          selectMilestone();
        }
      });
    });

    // Smooth SVG Path Morphing between Academic Curve and Quant Momentum Wave
    let morphFrame = null;
    function morphToPoints(targetPts) {
      cancelAnimationFrame(morphFrame);
      const startPts = currentPts.map((pt) => ({ ...pt }));
      const startTime = performance.now();
      const duration = 520;

      function step(now) {
        const t = Math.min(1, (now - startTime) / duration);
        const ease = 1 - Math.pow(1 - t, 3);
        currentPts = startPts.map((sp, idx) => ({
          x: sp.x + (targetPts[idx].x - sp.x) * ease,
          y: sp.y + (targetPts[idx].y - sp.y) * ease
        }));

        linePath.setAttribute('d', buildSmoothPath(currentPts));
        areaPath.setAttribute('d', buildAreaPath(currentPts));
        nodeEls.forEach((n) => {
          n.ring.setAttribute('cy', currentPts[n.idx].y);
          n.codeLbl.setAttribute('y', currentPts[n.idx].y - 12);
        });

        if (t < 1) {
          morphFrame = requestAnimationFrame(step);
        }
      }
      morphFrame = requestAnimationFrame(step);
    }

    const modeButtons = document.querySelectorAll('[data-chart-mode]');
    modeButtons.forEach((btn) => {
      btn.addEventListener('click', () => {
        modeButtons.forEach((b) => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        const mode = btn.dataset.chartMode;
        if (mode === 'market') {
          candlesG.style.opacity = '1';
          linePath.setAttribute('stroke', '#15803D');
          morphToPoints(quantPts);
        } else {
          candlesG.style.opacity = '0.7';
          linePath.setAttribute('stroke', '#0A0A0A');
          morphToPoints(academicPts);
        }
      });
    });
  }

  /* ========================================================================
     FILTERS, COPY EMAIL, PRINT, MOBILE NAV & CONTACT FORM
     ======================================================================== */

  function initFilters() {
    // Research filter
    const researchBtns = document.querySelectorAll('#research-filters [data-filter]');
    const researchCards = document.querySelectorAll('#research-list .timeline-card');
    researchBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        researchBtns.forEach((b) => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        const filter = btn.dataset.filter;
        researchCards.forEach((card) => {
          const cats = (card.dataset.categories || '').split(',');
          if (filter === 'all' || cats.includes(filter)) {
            card.classList.remove('is-hidden');
          } else {
            card.classList.add('is-hidden');
          }
        });
      });
    });

    // Skills filter
    const skillBtns = document.querySelectorAll('#skills-filters [data-skill-filter]');
    const skillPills = document.querySelectorAll('#skills-groups .skill-pill');
    skillBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        skillBtns.forEach((b) => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        const filter = btn.dataset.skillFilter;
        skillPills.forEach((pill) => {
          if (filter === 'all' || pill.dataset.category === filter) {
            pill.classList.remove('is-dimmed');
          } else {
            pill.classList.add('is-dimmed');
          }
        });
      });
    });
  }

  function revealAllForPrint() {
    document.querySelectorAll('.reveal-item, .reveal-mask').forEach((node) => {
      node.style.opacity = '1';
      node.style.transform = 'none';
      node.style.visibility = 'visible';
    });
  }

  function initInteractions(data) {
    window.addEventListener('beforeprint', revealAllForPrint);

    // Print buttons
    ['btn-print-header', 'btn-print-hero'].forEach((id) => {
      const btn = document.getElementById(id);
      if (btn) {
        btn.addEventListener('click', () => {
          revealAllForPrint();
          window.print();
        });
      }
    });

    // Copy email
    const copyBtn = document.getElementById('btn-copy-email');
    if (copyBtn) {
      copyBtn.addEventListener('click', async () => {
        const email = data.profile.email;
        try {
          await navigator.clipboard.writeText(email);
          showToast(`Copied ${email} to clipboard`);
        } catch (_) {
          showToast(`Email: ${email}`);
        }
      });
    }

    // Mobile nav toggle
    const navToggle = document.getElementById('nav-toggle');
    const siteNav = document.getElementById('site-nav');
    if (navToggle && siteNav) {
      navToggle.addEventListener('click', () => {
        const open = siteNav.classList.toggle('is-open');
        navToggle.setAttribute('aria-expanded', String(open));
      });
      siteNav.querySelectorAll('a').forEach((link) => {
        link.addEventListener('click', () => {
          siteNav.classList.remove('is-open');
          navToggle.setAttribute('aria-expanded', 'false');
        });
      });
    }

    // Contact form (Web3Forms / Formspree / Mailto fallback)
    const form = document.getElementById('contact-form');
    const statusEl = document.getElementById('form-status');
    if (form) {
      form.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const name = document.getElementById('form-name').value.trim();
        const email = document.getElementById('form-email').value.trim();
        const message = document.getElementById('form-message').value.trim();

        if (!name || !email || !message) {
          if (statusEl) {
            statusEl.style.color = '#FBBF24';
            statusEl.textContent = 'Please complete your name, email, and message.';
          }
          return;
        }

        const key = (data.contact?.web3formsAccessKey || '').trim();
        const formspree = (data.contact?.formspreeEndpoint || '').trim();

        if (key) {
          statusEl.style.color = '#A3A296';
          statusEl.textContent = 'Dispatching message...';
          try {
            const res = await fetch('https://api.web3forms.com/submit', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
              body: JSON.stringify({
                access_key: key,
                subject: `Resume Inquiry from ${name}`,
                from_name: name,
                email,
                message
              })
            });
            const json = await res.json();
            if (json.success) {
              statusEl.style.color = '#4ADE80';
              statusEl.textContent = 'Message delivered directly to Dr. Tanuj Kumar Yadav.';
              form.reset();
              return;
            }
          } catch (_) {
            // Fall through to mailto
          }
        } else if (formspree) {
          statusEl.style.color = '#A3A296';
          statusEl.textContent = 'Dispatching message...';
          try {
            const res = await fetch(formspree, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
              body: JSON.stringify({ name, email, message })
            });
            if (res.ok) {
              statusEl.style.color = '#4ADE80';
              statusEl.textContent = 'Message delivered directly to Dr. Tanuj Kumar Yadav.';
              form.reset();
              return;
            }
          } catch (_) {
            // Fall through to mailto
          }
        }

        // Clean zero-backend mailto dispatch fallback
        const subject = encodeURIComponent(`Executive Inquiry from ${name}`);
        const body = encodeURIComponent(`From: ${name} (${email})\n\n${message}`);
        window.location.href = `mailto:${data.profile.email}?subject=${subject}&body=${body}`;
        if (statusEl) {
          statusEl.style.color = '#4ADE80';
          statusEl.textContent = `Opening your email client to send directly to ${data.profile.email}.`;
        }
      });
    }
  }

  /* ========================================================================
     GSAP + SCROLL-TRIGGERED REVEALS & SVG EMBLEM MORPHING
     ======================================================================== */

  function initAnimations() {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    // SVG Divider Shape Morphing (interpolating diamond <-> candlestick crown)
    const morphShapes = document.querySelectorAll('.morph-shape');
    const shapeA = [20, 4, 36, 20, 20, 36, 4, 20];
    const shapeB = [6, 28, 16, 12, 26, 22, 34, 8];

    if (typeof window.gsap !== 'undefined') {
      const gsap = window.gsap;
      if (typeof window.ScrollTrigger !== 'undefined') {
        gsap.registerPlugin(window.ScrollTrigger);
      }

      gsap.from('.hero-copy .reveal-item, .hero-copy .reveal-mask', {
        y: 14,
        opacity: 0.15,
        duration: 0.48,
        stagger: 0.05,
        ease: 'power2.out',
        clearProps: 'transform,opacity'
      });

      gsap.from('.hero-photo-wrap', {
        y: 12,
        opacity: 0.15,
        duration: 0.5,
        ease: 'power2.out',
        clearProps: 'transform,opacity'
      });

      if (typeof window.ScrollTrigger !== 'undefined') {
        document.querySelectorAll('section:not(#hero) .reveal-mask, section:not(#hero) .reveal-item, footer .reveal-mask').forEach((node) => {
          gsap.from(node, {
            y: 16,
            opacity: 0.15,
            duration: 0.45,
            ease: 'power2.out',
            clearProps: 'transform,opacity',
            scrollTrigger: {
              trigger: node,
              start: 'top 95%',
              once: true
            }
          });
        });

        // Scroll-driven SVG emblem morphing
        morphShapes.forEach((pathEl) => {
          const state = { t: 0 };
          gsap.to(state, {
            t: 1,
            ease: 'none',
            scrollTrigger: {
              trigger: pathEl,
              start: 'top 90%',
              end: 'top 25%',
              scrub: true
            },
            onUpdate: () => {
              const pts = shapeA.map((v, idx) => (v + (shapeB[idx] - v) * state.t).toFixed(1));
              pathEl.setAttribute('d', `M${pts[0]} ${pts[1]} L${pts[2]} ${pts[3]} L${pts[4]} ${pts[5]} L${pts[6]} ${pts[7]} Z`);
            }
          });
        });
      }
    }
  }

  async function bootstrap() {
    const data = await loadResumeData();
    renderHeaderAndTicker(data);
    renderHero(data);
    renderAbout(data);
    renderExperience(data);
    renderResearch(data);
    renderSkills(data);
    renderEducation(data);
    renderCertifications(data);
    renderContactAndFooter(data);
    initTrajectoryChart(data);
    initFilters();
    initInteractions(data);
    initAnimations();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bootstrap);
  } else {
    bootstrap();
  }
})();
