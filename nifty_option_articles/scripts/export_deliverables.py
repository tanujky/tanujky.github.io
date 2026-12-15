"""
Multi-Format Deliverables Exporter (.docx + Self-Contained Base64 HTML Compendium)
Author: Dr. Tanuj Kumar Yadav, Ph.D. (Commerce)
Converts the 4 Markdown manuscripts into:
  1. 4 styled Microsoft Word documents (.docx) with embedded 300-DPI charts,
     shaded callout boxes, formatted tables, and page numbers.
  2. 1 self-contained offline HTML Compendium with base64-embedded PNG charts.
"""

import base64
import html
import re
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = Path(__file__).resolve().parent.parent
MANUSCRIPTS_DIR = BASE_DIR / "manuscripts"
CHARTS_DIR = BASE_DIR / "charts"
DELIVERABLES_DIR = BASE_DIR / "deliverables"
DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_lbl = p.add_run("Dr. Tanuj Kumar Yadav, Ph.D. (Commerce)  |  Page ")
    run_lbl.font.name = "Calibri"
    run_lbl.font.size = Pt(8.5)
    run_lbl.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    p._p.append(fldSimple)


def clean_inline_md(text):
    """Strip display LaTeX delimiters to readable Unicode/plain text for Word & HTML."""
    replacements = {
        r"\text{VRP}_t": "VRP_t",
        r"\text{IV}_t": "IV_t",
        r"\text{RV}_{t, t+30}": "RV_{t,t+30}",
        r"\text{gross}": "gross",
        r"\text{Net Realized Return}": "Net Realized Return",
        r"\mathbf{": "",
        r"\frac{": "(",
        r"}{": ") / (",
        r"\times": "×",
        r"\Theta": "Θ",
        r"\Gamma": "Γ",
        r"\Delta": "Δ",
        r"\sigma": "σ",
        r"\le": "≤",
        r"\ge": "≥",
        r"\approx": "≈",
        r"\(": "",
        r"\)": "",
        r"$$": "",
    }
    out = text
    for k, v in replacements.items():
        out = out.replace(k, v)
    out = re.sub(r"\$([^$]+)\$", r"\1", out)
    out = out.replace("{", "").replace("}", "").replace("\\", "")
    return out


def add_formatted_runs(p, text, base_size=10.5, base_color=RGBColor(0x1E, 0x29, 0x3B)):
    """Parse **bold**, *italic*, and `code` spans cleanly into python-docx runs."""
    text = clean_inline_md(text)
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            r.bold = True
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            r.italic = True
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Consolas"
        else:
            r = p.add_run(tok)
        if not r.font.name:
            r.font.name = "Calibri"
        r.font.size = Pt(base_size)
        r.font.color.rgb = base_color


def add_callout_box(doc, title, body_lines, border_hex="15803D", bg_hex="F0FDF4"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=140, bottom=140, left=180, right=160)

    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        f'<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    rt = p0.add_run(title)
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(11)
    rt.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    for line in body_lines:
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        add_formatted_runs(p, line, base_size=10)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def parse_md_table(lines):
    rows = []
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        # Skip separator row (---, :---, etc.)
        if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
            continue
        rows.append(cells)
    return rows


def build_docx(md_path: Path, out_path: Path):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    add_page_number_footer(section)

    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hr = hp.add_run("INDIAN EQUITY DERIVATIVES RESEARCH SERIES  •  DECEMBER 2026")
    hr.font.name = "Calibri"
    hr.font.size = Pt(8)
    hr.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        s = ln.strip()

        if not s or s == "---":
            i += 1
            continue

        # H1 Title
        if s.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(s[2:].strip())
            r.bold = True
            r.font.name = "Calibri"
            r.font.size = Pt(18)
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
            i += 1
            continue

        # Callout sections: Executive Summary or Key Takeaways
        if s in ("## Executive Summary", "## Key Takeaways for Indian Option Writers"):
            box_title = s[3:].strip()
            box_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("## ") and lines[i].strip() != "---":
                if lines[i].strip():
                    box_lines.append(lines[i].strip())
                i += 1
            is_takeaway = "Takeaways" in box_title
            add_callout_box(
                doc,
                box_title.upper(),
                box_lines,
                border_hex="B45309" if is_takeaway else "15803D",
                bg_hex="FFFBEB" if is_takeaway else "F0FDF4",
            )
            continue

        # H2
        if s.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(s[3:].strip())
            r.bold = True
            r.font.name = "Calibri"
            r.font.size = Pt(13.5)
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
            i += 1
            continue

        # H3 / H4
        if s.startswith("### ") or s.startswith("#### "):
            lvl = 4 if s.startswith("#### ") else 3
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(s[lvl + 1:].strip())
            r.bold = True
            r.font.name = "Calibri"
            r.font.size = Pt(11.5 if lvl == 3 else 10.5)
            r.font.color.rgb = RGBColor(0x15, 0x80, 0x3D) if lvl == 3 else RGBColor(0x1E, 0x29, 0x3B)
            i += 1
            continue

        # Image ![Caption](../charts/figX.png)
        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if img_match:
            cap, rel = img_match.groups()
            img_path = (md_path.parent / rel).resolve()
            if img_path.exists():
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(6)
                p_img.paragraph_format.space_after = Pt(2)
                p_img.add_run().add_picture(str(img_path), width=Inches(6.4))

                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_after = Pt(8)
                rc = p_cap.add_run(cap)
                rc.italic = True
                rc.font.name = "Calibri"
                rc.font.size = Pt(9)
                rc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
            i += 1
            continue

        # Markdown Table
        if s.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            rows = parse_md_table(tbl_lines)
            if rows:
                t = doc.add_table(rows=len(rows), cols=len(rows[0]))
                t.alignment = WD_TABLE_ALIGNMENT.CENTER
                t.style = "Table Grid"
                for r_idx, row in enumerate(rows):
                    for c_idx, val in enumerate(row):
                        cell = t.cell(r_idx, c_idx)
                        set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
                        if r_idx == 0:
                            set_cell_shading(cell, "0F172A")
                            cp = cell.paragraphs[0]
                            cp.paragraph_format.space_after = Pt(0)
                            cr = cp.add_run(clean_inline_md(val.replace("**", "")))
                            cr.bold = True
                            cr.font.name = "Calibri"
                            cr.font.size = Pt(9)
                            cr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                        else:
                            if r_idx % 2 == 0:
                                set_cell_shading(cell, "F8FAFC")
                            cp = cell.paragraphs[0]
                            cp.paragraph_format.space_after = Pt(0)
                            add_formatted_runs(cp, val.replace("<br>", "\n"), base_size=9)
                sp = doc.add_paragraph()
                sp.paragraph_format.space_after = Pt(4)
            continue

        # Display math $$...$$
        if s.startswith("$$") and s.endswith("$$"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(clean_inline_md(s))
            r.bold = True
            r.font.name = "Consolas"
            r.font.size = Pt(10)
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
            i += 1
            continue

        # Bullets / Numbered Lists
        if re.match(r"^(- |\d+\. )", s):
            is_num = bool(re.match(r"^\d+\. ", s))
            p = doc.add_paragraph(style="List Number" if is_num else "List Bullet")
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            body = re.sub(r"^(- |\d+\. )", "", s)
            add_formatted_runs(p, body, base_size=10.5)
            i += 1
            continue

        # Regular paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.18
        add_formatted_runs(p, s, base_size=10.5)
        i += 1

    doc.save(out_path)


def md_inline_to_html(text):
    text = clean_inline_md(text)
    escaped = html.escape(text)
    escaped = escaped.replace("&lt;br&gt;", "<br />")
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    return escaped


def md_to_html_body(md_path: Path, embed_base64=True, chart_web_prefix="../assets/articles"):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    out = []
    i = 0
    in_ul = False
    in_ol = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        s = lines[i].strip()
        if not s or s == "---":
            close_lists()
            i += 1
            continue

        if s.startswith("# "):
            close_lists()
            # Title handled at article header level for compendium/web
            i += 1
            continue

        if s in ("## Executive Summary", "## Key Takeaways for Indian Option Writers"):
            close_lists()
            title = s[3:].strip()
            cls = "callout-takeaways" if "Takeaways" in title else "callout-exec"
            out.append(f'<section class="article-callout {cls}"><h3>{html.escape(title)}</h3>')
            i += 1
            in_box_ul = False
            while i < len(lines) and not lines[i].strip().startswith("## ") and lines[i].strip() != "---":
                bs = lines[i].strip()
                if not bs:
                    if in_box_ul:
                        out.append("</ul>")
                        in_box_ul = False
                elif bs.startswith("- "):
                    if not in_box_ul:
                        out.append("<ul>")
                        in_box_ul = True
                    out.append(f"<li>{md_inline_to_html(bs[2:])}</li>")
                else:
                    if in_box_ul:
                        out.append("</ul>")
                        in_box_ul = False
                    out.append(f"<p>{md_inline_to_html(bs)}</p>")
                i += 1
            if in_box_ul:
                out.append("</ul>")
            out.append("</section>")
            continue

        if s.startswith("## "):
            close_lists()
            out.append(f"<h2>{md_inline_to_html(s[3:])}</h2>")
            i += 1
            continue

        if s.startswith("### "):
            close_lists()
            out.append(f"<h3>{md_inline_to_html(s[4:])}</h3>")
            i += 1
            continue

        if s.startswith("#### "):
            close_lists()
            out.append(f"<h4>{md_inline_to_html(s[5:])}</h4>")
            i += 1
            continue

        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if img_match:
            close_lists()
            cap, rel = img_match.groups()
            img_path = (md_path.parent / rel).resolve()
            if embed_base64 and img_path.exists():
                b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
                src = f"data:image/png;base64,{b64}"
            else:
                src = f"{chart_web_prefix}/{img_path.name}"
            out.append(
                f'<figure class="chart-figure">'
                f'<img src="{src}" alt="{html.escape(cap)}" loading="lazy" />'
                f'<figcaption>{html.escape(cap)}</figcaption>'
                f'</figure>'
            )
            i += 1
            continue

        if s.startswith("|"):
            close_lists()
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            rows = parse_md_table(tbl_lines)
            if rows:
                out.append('<div class="table-wrap"><table class="data-table"><thead><tr>')
                for hcell in rows[0]:
                    out.append(f"<th>{md_inline_to_html(hcell)}</th>")
                out.append("</tr></thead><tbody>")
                for row in rows[1:]:
                    out.append("<tr>")
                    for cell in row:
                        out.append(f"<td>{md_inline_to_html(cell)}</td>")
                    out.append("</tr>")
                out.append("</tbody></table></div>")
            continue

        if s.startswith("$$") and s.endswith("$$"):
            close_lists()
            out.append(f'<div class="math-block">{md_inline_to_html(s)}</div>')
            i += 1
            continue

        if s.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{md_inline_to_html(s[2:])}</li>")
            i += 1
            continue

        if re.match(r"^\d+\. ", s):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            item = re.sub(r"^\d+\. ", "", s)
            out.append(f"<li>{md_inline_to_html(item)}</li>")
            i += 1
            continue

        close_lists()
        out.append(f"<p>{md_inline_to_html(s)}</p>")
        i += 1

    close_lists()
    return "\n".join(out)


def build_compendium_html(md_files):
    sections = []
    toc = []
    for idx, md_path in enumerate(md_files, 1):
        first_line = md_path.read_text(encoding="utf-8").splitlines()[0]
        title = first_line[2:].strip()
        anchor = f"article-{idx}"
        toc.append(f'<li><a href="#{anchor}">Article {idx}: {html.escape(title)}</a></li>')
        body = md_to_html_body(md_path, embed_base64=True)
        sections.append(
            f'<article id="{anchor}" class="compendium-article">'
            f'<div class="paper-badge">WORKING PAPER 0{idx} • DECEMBER 2026</div>'
            f'<h1>{html.escape(title)}</h1>'
            f'{body}'
            f'</article>'
        )

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Indian Equity Derivatives &amp; Option Hedging Compendium — Dr. Tanuj Kumar Yadav</title>
  <style>
    :root {{
      --paper: #F4F3E6; --ink: #0A0A0A; --charcoal: #1E293B; --green: #15803D; --amber: #B45309;
    }}
    body {{ margin: 0; font-family: 'Segoe UI', Inter, system-ui, sans-serif; background: var(--paper); color: var(--ink); line-height: 1.72; }}
    .wrap {{ max-width: 920px; margin: 0 auto; padding: 2.5rem 1.5rem 4rem; }}
    .cover {{ border: 2px solid var(--ink); background: #fff; padding: 2rem; margin-bottom: 2.5rem; box-shadow: 6px 6px 0 var(--ink); }}
    .cover-kicker {{ font-family: monospace; font-size: 0.78rem; letter-spacing: 0.1em; color: var(--green); font-weight: 700; }}
    .cover h1 {{ font-size: 2.1rem; line-height: 1.12; margin: 0.5rem 0 0.8rem; text-transform: uppercase; }}
    .toc ol {{ padding-left: 1.25rem; }}
    .toc a {{ color: var(--ink); font-weight: 600; text-decoration: underline; }}
    .compendium-article {{ background: #fff; border: 1.5px solid var(--ink); padding: 2rem; margin-bottom: 3rem; }}
    .paper-badge {{ font-family: monospace; font-size: 0.75rem; font-weight: 700; color: var(--amber); letter-spacing: 0.08em; }}
    .compendium-article h1 {{ font-size: 1.75rem; line-height: 1.15; margin: 0.4rem 0 1.25rem; border-bottom: 2px solid var(--ink); padding-bottom: 0.75rem; }}
    .compendium-article h2 {{ font-size: 1.28rem; margin-top: 1.8rem; border-top: 1px solid #CBD5E1; padding-top: 1rem; }}
    .compendium-article h3 {{ font-size: 1.04rem; color: var(--green); margin-top: 1.3rem; }}
    .article-callout {{ border: 1.5px solid var(--ink); padding: 1.1rem 1.3rem; margin: 1.3rem 0; }}
    .callout-exec {{ border-left: 5px solid var(--green); background: #F0FDF4; }}
    .callout-takeaways {{ border-left: 5px solid var(--amber); background: #FFFBEB; }}
    .article-callout h3 {{ margin: 0 0 0.5rem; color: var(--ink); font-size: 0.96rem; letter-spacing: 0.06em; }}
    .table-wrap {{ overflow-x: auto; margin: 1.2rem 0 1.5rem; border: 1.5px solid var(--ink); }}
    .data-table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
    .data-table th {{ background: var(--ink); color: #fff; text-align: left; padding: 0.55rem 0.75rem; }}
    .data-table td {{ border-top: 1px solid #CBD5E1; padding: 0.5rem 0.75rem; vertical-align: top; }}
    .chart-figure {{ margin: 1.6rem 0; border: 1.5px solid var(--ink); background: #FAFAF5; padding: 0.75rem; }}
    .chart-figure img {{ width: 100%; height: auto; display: block; }}
    .chart-figure figcaption {{ font-size: 0.86rem; font-style: italic; color: #475569; margin-top: 0.5rem; }}
    .math-block {{ background: #F8FAFC; border: 1px solid #CBD5E1; padding: 0.75rem; text-align: center; font-family: monospace; font-weight: 700; margin: 1rem 0; }}
    code {{ background: #F1F5F9; padding: 0.12rem 0.35rem; font-size: 0.88em; }}
    @media print {{ .compendium-article {{ page-break-after: always; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="cover">
      <div class="cover-kicker">EXECUTIVE RESEARCH COMPENDIUM • NSE DECEMBER 2026 STANDARDS</div>
      <h1>Indian Equity Derivatives, Option Writing &amp; Defined-Risk Hedging</h1>
      <p><strong>Author:</strong> Dr. Tanuj Kumar Yadav, Ph.D. (Commerce) | Independent Derivatives Researcher &amp; Options Trader</p>
      <div class="toc">
        <strong>Included Working Papers (Offline Self-Contained Edition with Embedded 300-DPI Figures):</strong>
        <ol>{''.join(toc)}</ol>
      </div>
    </header>
    {''.join(sections)}
  </div>
</body>
</html>"""
    out_html = DELIVERABLES_DIR / "All_4_Options_Articles_Compendium.html"
    out_html.write_text(full_html, encoding="utf-8")
    return out_html


def main():
    md_files = sorted(MANUSCRIPTS_DIR.glob("0*.md"))
    for md in md_files:
        docx_out = DELIVERABLES_DIR / f"{md.stem}.docx"
        build_docx(md, docx_out)
        print("Exported DOCX:", docx_out.name, docx_out.stat().st_size, "bytes")
    comp = build_compendium_html(md_files)
    print("Exported Compendium HTML:", comp.name, comp.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
