"""
Exporter & Website Publisher for:
"Decoding Option Greeks in the Indian Derivatives Market"
Author: Dr. Tanuj Kumar Yadav, Ph.D. (Commerce)

Outputs:
  1. ./option_greeks_paper/deliverables/Decoding_Option_Greeks_Indian_Derivatives_Market.docx
  2. ./option_greeks_paper/deliverables/Decoding_Option_Greeks_Indian_Derivatives_Market.html (self-contained offline)
  3. Website integration:
       - assets/articles/greeks/fig1..fig6.png
       - assets/articles/docx/Decoding_Option_Greeks_Indian_Derivatives_Market.docx
       - articles/decoding-option-greeks-indian-derivatives-market.md
       - articles/decoding-option-greeks-indian-derivatives-market.html (broadsheet reader + KaTeX + interactive table controls)
"""

import base64
import html
import re
import shutil
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
BASE_DIR = Path(__file__).resolve().parent.parent
MD_SRC = BASE_DIR / "manuscript" / "Decoding_Option_Greeks_Indian_Derivatives_Market.md"
CHARTS_SRC = BASE_DIR / "charts"
DELIVERABLES_DIR = BASE_DIR / "deliverables"
DELIVERABLES_DIR.mkdir(parents=True, exist_ok=True)

WEB_CHARTS_DST = REPO_ROOT / "assets" / "articles" / "greeks"
WEB_DOCX_DST = REPO_ROOT / "assets" / "articles" / "docx"
WEB_ARTICLES_DST = REPO_ROOT / "articles"
WEB_CHARTS_DST.mkdir(parents=True, exist_ok=True)
WEB_DOCX_DST.mkdir(parents=True, exist_ok=True)
WEB_ARTICLES_DST.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Clean LaTeX -> Unicode Math Formatter (for DOCX & Offline HTML)
# ---------------------------------------------------------------------------
def latex_to_unicode(text: str) -> str:
    """Convert inline and display LaTeX expressions cleanly to readable Unicode."""
    def convert_expr(expr: str) -> str:
        s = expr.strip()
        # Handle \frac{A}{B} iteratively from innermost braces
        for _ in range(4):
            s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1) / (\2)", s)
        s = re.sub(r"\\sqrt\{([^{}]+)\}", r"√(\1)", s)
        s = re.sub(r"\\text\{([^{}]+)\}", r"\1", s)
        s = re.sub(r"\\mathbf\{([^{}]+)\}", r"\1", s)
        repl = [
            (r"\mathcal{V}", "Vega"),
            (r"\Delta", "Δ"),
            (r"\Theta", "Θ"),
            (r"\Gamma", "Γ"),
            (r"\Sigma", "Σ"),
            (r"\sigma", "σ"),
            (r"\rho", "ρ"),
            (r"\partial", "∂"),
            (r"\times", "×"),
            (r"\cdot", "·"),
            (r"\approx", "≈"),
            (r"\propto", "∝"),
            (r"\ge", "≥"),
            (r"\le", "≤"),
            (r"\neq", "≠"),
            (r"\to", "→"),
            (r"\in", "∈"),
            (r"\pm", "±"),
            (r"\mp", "∓"),
            (r"\qquad", "   "),
            (r"\quad", "  "),
            (r"\left(", "("),
            (r"\right)", ")"),
            (r"\left[", "["),
            (r"\right]", "]"),
            (r"\ln", "ln"),
            (r"\pi", "π"),
            (r"\%", "%"),
        ]
        for k, v in repl:
            s = s.replace(k, v)
        s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
        s = re.sub(r"\^\{([^{}]+)\}", r"^\1", s)
        s = s.replace("{", "").replace("}", "")
        s = re.sub(r"\s+", " ", s).strip()
        return s

    out = re.sub(r"\$\$(.+?)\$\$", lambda m: convert_expr(m.group(1)), text, flags=re.DOTALL)
    out = re.sub(r"\$([^$\n]+?)\$", lambda m: convert_expr(m.group(1)), out)
    return out


# ---------------------------------------------------------------------------
# DOCX Helpers & Builder
# ---------------------------------------------------------------------------
def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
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
    run_lbl = p.add_run("Dr. Tanuj Kumar Yadav, Ph.D. (Commerce)  |  NSE Derivatives Monograph  |  Page ")
    run_lbl.font.name = "Calibri"
    run_lbl.font.size = Pt(8.5)
    run_lbl.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    p._p.append(fldSimple)


def add_formatted_runs(p, text, base_size=10.5, base_color=RGBColor(0x1E, 0x29, 0x3B)):
    text = latex_to_unicode(text)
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
        clean_line = re.sub(r"^- ", "• ", line)
        add_formatted_runs(p, clean_line, base_size=10)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def parse_md_table(lines):
    rows = []
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.match(r"^:?-{2,}:?$", c) for c in cells):
            continue
        rows.append(cells)
    return rows


def build_docx(md_path: Path, out_path: Path):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)
    add_page_number_footer(section)

    header = section.header
    hp = header.paragraphs[0]
    hr = hp.add_run("INDIAN EQUITY DERIVATIVES RESEARCH MONOGRAPH  •  DECEMBER 2026")
    hr.font.name = "Calibri"
    hr.font.size = Pt(8)
    hr.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s or s == "---":
            i += 1
            continue

        if s.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run(s[2:].strip())
            r.bold = True
            r.font.name = "Calibri"
            r.font.size = Pt(18)
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
            i += 1
            continue

        if s in ("## Abstract", "## Executive Summary"):
            box_title = s[3:].strip()
            box_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("## ") and lines[i].strip() != "---":
                if lines[i].strip():
                    box_lines.append(lines[i].strip())
                i += 1
            is_exec = "Executive" in box_title
            add_callout_box(
                doc,
                box_title.upper(),
                box_lines,
                border_hex="15803D" if is_exec else "1D4ED8",
                bg_hex="F0FDF4" if is_exec else "EFF6FF",
            )
            continue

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

        if s.startswith("### ") or s.startswith("#### "):
            lvl = 4 if s.startswith("#### ") else 3
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(latex_to_unicode(s[lvl + 1:].strip()))
            r.bold = True
            r.font.name = "Calibri"
            r.font.size = Pt(11.5 if lvl == 3 else 10.5)
            r.font.color.rgb = RGBColor(0x15, 0x80, 0x3D) if lvl == 3 else RGBColor(0x1E, 0x29, 0x3B)
            i += 1
            continue

        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if img_match:
            cap, rel = img_match.groups()
            img_path = (md_path.parent / rel).resolve()
            if img_path.exists():
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(6)
                p_img.paragraph_format.space_after = Pt(2)
                p_img.add_run().add_picture(str(img_path), width=Inches(6.5))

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
                        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
                        if r_idx == 0:
                            set_cell_shading(cell, "0F172A")
                            cp = cell.paragraphs[0]
                            cp.paragraph_format.space_after = Pt(0)
                            cr = cp.add_run(latex_to_unicode(val.replace("**", "")))
                            cr.bold = True
                            cr.font.name = "Calibri"
                            cr.font.size = Pt(8.5)
                            cr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                        else:
                            if r_idx % 2 == 0:
                                set_cell_shading(cell, "F8FAFC")
                            cp = cell.paragraphs[0]
                            cp.paragraph_format.space_after = Pt(0)
                            add_formatted_runs(cp, val.replace("<br>", "\n"), base_size=8.2)
                sp = doc.add_paragraph()
                sp.paragraph_format.space_after = Pt(4)
            continue

        if s.startswith("$$") and s.endswith("$$"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(latex_to_unicode(s))
            r.bold = True
            r.font.name = "Consolas"
            r.font.size = Pt(9.8)
            r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
            i += 1
            continue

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

        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.18
        add_formatted_runs(p, s, base_size=10.5)
        i += 1

    doc.save(out_path)
    print(f"Exported DOCX -> {out_path}")


# ---------------------------------------------------------------------------
# HTML Converter (Supports both Offline Unicode & Web KaTeX modes)
# ---------------------------------------------------------------------------
def md_inline_to_html(text: str, keep_latex: bool = False) -> str:
    if not keep_latex:
        text = latex_to_unicode(text)
        escaped = html.escape(text)
    else:
        # Preserve $...$ spans verbatim for KaTeX auto-render while escaping surrounding text
        parts = re.split(r"(\$[^$\n]+?\$)", text)
        escaped_parts = []
        for idx, part in enumerate(parts):
            if idx % 2 == 1:
                escaped_parts.append(html.escape(part))
            else:
                escaped_parts.append(html.escape(part))
        escaped = "".join(escaped_parts)

    escaped = escaped.replace("&lt;br&gt;", "<br />")
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    return escaped


def md_to_html_body(md_path: Path, embed_base64=True, keep_latex=False, chart_web_prefix="../assets/articles/greeks"):
    lines = md_path.read_text(encoding="utf-8").splitlines()
    out = []
    i = 0
    in_ul = False
    in_ol = False
    table_idx = 0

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
            i += 1
            continue

        # Skip metadata header lines right under H1 in web/standalone view (rendered in citation strip)
        if i <= 6 and (s.startswith("**Author:**") or s.startswith("**Market Benchmark:**") or s.startswith("**Pricing Parameters:**")):
            i += 1
            continue

        if s in ("## Abstract", "## Executive Summary"):
            close_lists()
            title = s[3:].strip()
            cls = "callout-exec" if "Executive" in title else "callout-abstract"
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
                    out.append(f"<li>{md_inline_to_html(bs[2:], keep_latex=keep_latex)}</li>")
                else:
                    if in_box_ul:
                        out.append("</ul>")
                        in_box_ul = False
                    out.append(f"<p>{md_inline_to_html(bs, keep_latex=keep_latex)}</p>")
                i += 1
            if in_box_ul:
                out.append("</ul>")
            out.append("</section>")
            continue

        if s.startswith("## "):
            close_lists()
            sec_title = s[3:].strip()
            sec_id = re.sub(r"[^a-z0-9]+", "-", sec_title.lower()).strip("-")
            out.append(f'<h2 id="{sec_id}">{md_inline_to_html(sec_title, keep_latex=keep_latex)}</h2>')
            i += 1
            continue

        if s.startswith("### "):
            close_lists()
            out.append(f"<h3>{md_inline_to_html(s[4:], keep_latex=keep_latex)}</h3>")
            i += 1
            continue

        if s.startswith("#### "):
            close_lists()
            out.append(f"<h4>{md_inline_to_html(s[5:], keep_latex=keep_latex)}</h4>")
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
                table_idx += 1
                is_master = (table_idx == 3)
                tbl_cls = "data-table interactive-table" if is_master else "data-table"
                if is_master and not embed_base64:
                    out.append(
                        '<div class="table-controls" id="master-greek-controls">'
                        '<span class="ctrl-label">INTERACTIVE GREEK FILTER:</span>'
                        '<button type="button" class="filter-pill is-active" data-greek-group="all">ALL 8 GREEKS</button>'
                        '<button type="button" class="filter-pill" data-greek-group="first">FIRST-ORDER (Δ, Θ, V, ρ)</button>'
                        '<button type="button" class="filter-pill" data-greek-group="second">SECOND-ORDER (Γ, VANNA, CHARM, VOMMA)</button>'
                        '<input type="search" id="greek-search-input" class="greek-search" placeholder="Search Greek or NSE trap..." aria-label="Search Master Reference Table" />'
                        '</div>'
                    )
                out.append(f'<div class="table-wrap"><table class="{tbl_cls}" data-table-index="{table_idx}">')
                out.append("<thead><tr>")
                for hcell in rows[0]:
                    out.append(f"<th>{md_inline_to_html(hcell.replace('**', ''), keep_latex=keep_latex)}</th>")
                out.append("</tr></thead><tbody>")
                for r_i, row in enumerate(rows[1:]):
                    row_attr = ""
                    if is_master:
                        grp = "first" if r_i < 4 else "second"
                        row_attr = f' data-greek-group="{grp}"'
                    out.append(f"<tr{row_attr}>")
                    for ccell in row:
                        out.append(f"<td>{md_inline_to_html(ccell, keep_latex=keep_latex)}</td>")
                    out.append("</tr>")
                out.append("</tbody></table></div>")
            continue

        if s.startswith("$$") and s.endswith("$$"):
            close_lists()
            if keep_latex:
                out.append(f'<div class="math-block">{html.escape(s)}</div>')
            else:
                out.append(f'<div class="math-block">{html.escape(latex_to_unicode(s))}</div>')
            i += 1
            continue

        if s.startswith("- "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{md_inline_to_html(s[2:], keep_latex=keep_latex)}</li>")
            i += 1
            continue

        ol_m = re.match(r"^\d+\. (.+)$", s)
        if ol_m:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{md_inline_to_html(ol_m.group(1), keep_latex=keep_latex)}</li>")
            i += 1
            continue

        close_lists()
        out.append(f"<p>{md_inline_to_html(s, keep_latex=keep_latex)}</p>")
        i += 1

    close_lists()
    return "\n".join(out)


def build_standalone_offline_html(md_path: Path, out_path: Path):
    body = md_to_html_body(md_path, embed_base64=True, keep_latex=False)
    doc_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Decoding Option Greeks in the Indian Derivatives Market — Dr. Tanuj Kumar Yadav</title>
  <style>
    body {{ font-family: 'Segoe UI', Roboto, Arial, sans-serif; color: #1E293B; background: #F8FAFC; margin: 0; line-height: 1.72; }}
    .wrap {{ max-width: 940px; margin: 2rem auto; background: #FFFFFF; padding: 2.5rem 3rem; border: 1px solid #CBD5E1; }}
    .kicker {{ font-size: 0.75rem; font-weight: 700; letter-spacing: 0.1em; color: #15803D; text-transform: uppercase; }}
    h1 {{ font-size: 1.95rem; color: #0F172A; line-height: 1.2; margin: 0.5rem 0 0.75rem; }}
    .meta {{ font-size: 0.85rem; color: #475569; border-top: 2px solid #0F172A; border-bottom: 1px solid #CBD5E1; padding: 0.7rem 0; margin-bottom: 1.5rem; }}
    h2 {{ font-size: 1.35rem; color: #0F172A; border-top: 1px solid #CBD5E1; padding-top: 1.1rem; margin-top: 2rem; }}
    h3 {{ font-size: 1.05rem; color: #15803D; margin-top: 1.35rem; }}
    .article-callout {{ border: 1px solid #CBD5E1; padding: 1.1rem 1.35rem; margin: 1.4rem 0; background: #F8FAFC; }}
    .callout-abstract {{ border-left: 5px solid #1D4ED8; background: #EFF6FF; }}
    .callout-exec {{ border-left: 5px solid #15803D; background: #F0FDF4; }}
    .article-callout h3 {{ margin-top: 0; color: #0F172A; }}
    .table-wrap {{ overflow-x: auto; margin: 1.4rem 0; border: 1px solid #0F172A; }}
    .data-table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
    .data-table th {{ background: #0F172A; color: #FFFFFF; padding: 0.55rem 0.65rem; text-align: left; }}
    .data-table td {{ padding: 0.5rem 0.65rem; border-bottom: 1px solid #E2E8F0; border-right: 1px solid #E2E8F0; vertical-align: top; }}
    .data-table tr:nth-child(even) td {{ background: #F8FAFC; }}
    .chart-figure {{ margin: 1.6rem 0; border: 1px solid #0F172A; padding: 0.7rem; background: #FFFFFF; }}
    .chart-figure img {{ width: 100%; height: auto; display: block; }}
    .chart-figure figcaption {{ font-size: 0.85rem; font-style: italic; color: #475569; margin-top: 0.5rem; padding-top: 0.4rem; border-top: 1px solid #E2E8F0; }}
    .math-block {{ background: #F1F5F9; border: 1px solid #CBD5E1; padding: 0.7rem 1rem; text-align: center; font-family: Consolas, monospace; font-weight: 700; margin: 1rem 0; }}
    @media print {{ .wrap {{ border: none; margin: 0; padding: 0; }} .chart-figure, .table-wrap {{ break-inside: avoid; }} }}
  </style>
</head>
<body>
  <main class="wrap">
    <div class="kicker">INDIAN EQUITY DERIVATIVES RESEARCH MONOGRAPH • DECEMBER 2026</div>
    <h1>Decoding Option Greeks in the Indian Derivatives Market: A Comprehensive Practitioner and Empirical Guide to First- and Second-Order Sensitivities on NSE</h1>
    <div class="meta"><strong>Author:</strong> Dr. Tanuj Kumar Yadav, Ph.D. (Commerce) | Independent Derivatives Researcher &amp; Options Trader<br />
    <strong>Market Reference:</strong> NIFTY 50 Spot 25,930 (Dec 14 Close: 25,931.50) &bull; India VIX 14.97% &bull; NIFTY Lot = 65 &bull; BANKNIFTY Lot = 30 &bull; Tuesday Expiry &bull; r = 6.50%, q = 1.20%</div>
    {body}
  </main>
</body>
</html>"""
    out_path.write_text(doc_html, encoding="utf-8")
    print(f"Exported Standalone Offline HTML -> {out_path}")


def build_website_article_html(md_path: Path, out_path: Path):
    body = md_to_html_body(md_path, embed_base64=False, keep_latex=True, chart_web_prefix="../assets/articles/greeks")
    title = "Decoding Option Greeks in the Indian Derivatives Market: A Comprehensive Practitioner and Empirical Guide to First- and Second-Order Sensitivities on NSE"
    desc = "Full-length empirical and practitioner monograph on first- and second-order Option Greeks on NSE (65-unit Nifty lot, Tuesday expiry, India VIX crush, Vanna stress testing, 6 charts at 300 DPI, and APA 7th citations)."

    # Interactive BSM Greek Calculator + Master Table Filter Widget injected seamlessly
    interactive_bsm_widget = """
    <section class="article-callout interactive-bsm-box" aria-label="Interactive NSE Nifty BSM Greek Calculator">
      <div class="bsm-head">
        <div>
          <div class="paper-kicker" style="margin-bottom:0.2rem;">INTERACTIVE QUANTITATIVE LAB &bull; REAL-TIME BSM ENGINE</div>
          <h3 style="margin:0;">NSE NIFTY 50 LIVE GREEK EXPLORER (65-UNIT LOT)</h3>
        </div>
        <div class="bsm-lot-toggle" role="group" aria-label="Position Unit Multiplier">
          <button type="button" class="filter-pill is-active" data-qty="1">1 UNIT</button>
          <button type="button" class="filter-pill" data-qty="65">1 LOT (65 QTY)</button>
          <button type="button" class="filter-pill" data-qty="260">4 LOTS (260 QTY)</button>
        </div>
      </div>
      <div class="bsm-inputs">
        <label>SPOT (S) <input type="number" id="bsm-s" value="25930" step="50" /></label>
        <label>STRIKE (K) <input type="number" id="bsm-k" value="25000" step="50" /></label>
        <label>DTE (DAYS) <input type="number" id="bsm-dte" value="30" min="1" max="365" /></label>
        <label>INDIA VIX (%) <input type="number" id="bsm-iv" value="15.0" step="0.5" min="5" max="85" /></label>
        <label>TYPE
          <select id="bsm-type">
            <option value="put" selected>PUT (PE)</option>
            <option value="call">CALL (CE)</option>
          </select>
        </label>
      </div>
      <div class="table-wrap" style="margin:0.9rem 0 0.2rem;">
        <table class="data-table" id="live-bsm-table">
          <thead>
            <tr>
              <th>Premium (₹)</th><th>Delta (Δ)</th><th>Gamma (Γ)</th><th>Theta (Θ/day)</th>
              <th>Vega (V/1% IV)</th><th>Rho (ρ/1% r)</th><th>Vanna (/1% IV)</th><th>Charm (/day)</th><th>Vomma (/1% IV)</th>
            </tr>
          </thead>
          <tbody>
            <tr id="live-bsm-row">
              <td>—</td><td>—</td><td>—</td><td>—</td><td>—</td><td>—</td><td>—</td><td>—</td><td>—</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p style="font-size:0.78rem; color:var(--ink-charcoal); margin:0.5rem 0 0;">Calibrated to r = 6.50%, q = 1.20% (Dec 2026 NSE baseline). Toggle 1 Unit / 1 Lot (65) / 4 Lots (260) to inspect exact rupee P&amp;L sensitivities.</p>
    </section>
    """

    # Place interactive widget right before Section 5 (Practical Strategy Lab)
    body_with_widget = body.replace(
        '<h2 id="5-practical-strategy-lab-three-worked-indian-market-case-studies">',
        interactive_bsm_widget + '\n<h2 id="5-practical-strategy-lab-three-worked-indian-market-case-studies">'
    )

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)} — Dr. Tanuj Kumar Yadav</title>
  <meta name="description" content="{html.escape(desc)}" />
  <meta name="author" content="Dr. Tanuj Kumar Yadav" />

  <meta property="og:type" content="article" />
  <meta property="og:url" content="https://tanujky.github.io/articles/decoding-option-greeks-indian-derivatives-market.html" />
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(desc)}" />
  <meta property="og:image" content="https://tanujky.github.io/assets/articles/greeks/fig1_delta_gamma_strike_profiles.png" />
  <link rel="canonical" href="https://tanujky.github.io/articles/decoding-option-greeks-indian-derivatives-market.html" />

  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%230A0A0A'/%3E%3Ctext x='50%25' y='54%25' dominant-baseline='middle' text-anchor='middle' fill='%23F4F3E6' font-family='sans-serif' font-weight='900' font-size='28'%3ETK%3C/text%3E%3C/svg%3E" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:ital,wght@0,400;0,500;0,700;1,400&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" />
  <link rel="stylesheet" href="../css/styles.css" />

  <style>
    .paper-shell {{ max-width: 920px; margin: 0 auto; padding: 2.5rem 1.5rem 4rem; }}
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
    .paper-kicker {{ font-size: 0.66rem; letter-spacing: 0.12em; font-weight: 700; color: var(--accent-market); margin-bottom: 0.55rem; }}
    .paper-title {{
      font-family: var(--font-display); font-size: clamp(2.0rem, 4.4vw, 3.05rem); line-height: 1.05;
      letter-spacing: 0.015em; text-transform: uppercase; margin: 0 0 1rem 0;
    }}
    .citation-strip {{
      border-top: 1px solid var(--ink-black); border-bottom: 1px solid var(--ink-black);
      padding: 0.85rem 0; margin-bottom: 1.6rem; font-size: 0.76rem; line-height: 1.6;
    }}
    .toc-strip {{
      border: 1px solid var(--ink-black); background: rgba(255,255,255,0.62);
      padding: 0.85rem 1.1rem; margin-bottom: 1.6rem; font-family: var(--font-mono); font-size: 0.72rem;
    }}
    .toc-strip strong {{ display: block; margin-bottom: 0.4rem; letter-spacing: 0.08em; }}
    .toc-links {{ display: flex; flex-wrap: wrap; gap: 0.45rem 1rem; }}
    .toc-links a {{ text-decoration: underline; text-underline-offset: 3px; }}
    .paper-prose {{ font-family: var(--font-sans); font-size: 0.99rem; line-height: 1.78; color: var(--ink-charcoal); }}
    .paper-prose p {{ margin: 0 0 1.1rem 0; }}
    .paper-prose h2 {{
      font-family: var(--font-display); font-size: 1.65rem; letter-spacing: 0.02em; text-transform: uppercase;
      color: var(--ink-black); border-top: 1px solid var(--ink-black); padding-top: 1.25rem; margin: 2.1rem 0 0.8rem 0;
    }}
    .paper-prose h3 {{ font-family: var(--font-mono); font-size: 0.93rem; color: var(--ink-black); margin: 1.4rem 0 0.5rem 0; text-transform: uppercase; letter-spacing: 0.03em; }}
    .paper-prose h4 {{ font-family: var(--font-sans); font-size: 0.97rem; font-weight: 700; color: var(--ink-black); margin: 1.1rem 0 0.4rem 0; }}
    .paper-prose ul, .paper-prose ol {{ margin: 0.35rem 0 1.2rem 0; padding-left: 1.35rem; }}
    .paper-prose li {{ margin-bottom: 0.45rem; }}
    .article-callout {{
      border: 1.5px solid var(--ink-black); background: rgba(255,255,255,0.68);
      padding: 1.15rem 1.35rem; margin: 1.5rem 0; font-size: 0.95rem; line-height: 1.7;
    }}
    .callout-abstract {{ border-left: 4px solid #1D4ED8; background: rgba(239, 246, 255, 0.72); }}
    .callout-exec {{ border-left: 4px solid var(--accent-market); background: rgba(240, 253, 244, 0.75); }}
    .interactive-bsm-box {{ border-left: 4px solid var(--accent-amber); background: rgba(255, 251, 235, 0.85); }}
    .article-callout h3 {{ margin: 0 0 0.55rem 0; font-family: var(--font-mono); font-size: 0.86rem; color: var(--ink-black); }}
    .table-wrap {{ overflow-x: auto; margin: 1.2rem 0 1.7rem; border: 1.5px solid var(--ink-black); background: #fff; }}
    .data-table {{ width: 100%; border-collapse: collapse; font-family: var(--font-mono); font-size: 0.74rem; }}
    .data-table th, .data-table td {{ border-bottom: 1px solid #D4D3C6; border-right: 1px solid #E5E4D8; padding: 0.52rem 0.68rem; text-align: left; vertical-align: top; }}
    .data-table th {{ background: var(--ink-black); color: var(--bg-paper); font-weight: 700; letter-spacing: 0.04em; }}
    .data-table tbody tr:hover td {{ background: #F5F5EB; }}
    .table-controls {{
      display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem;
      margin: 1.1rem 0 0.5rem; font-family: var(--font-mono); font-size: 0.7rem;
    }}
    .ctrl-label {{ font-weight: 700; margin-right: 0.25rem; }}
    .greek-search {{
      margin-left: auto; border: 1px solid var(--ink-black); background: #fff;
      padding: 0.32rem 0.6rem; font-family: var(--font-mono); font-size: 0.72rem; min-width: 200px;
    }}
    .bsm-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 0.75rem; margin-bottom: 0.85rem; }}
    .bsm-lot-toggle {{ display: flex; flex-wrap: wrap; gap: 0.35rem; }}
    .bsm-inputs {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 0.65rem; }}
    .bsm-inputs label {{ display: flex; flex-direction: column; gap: 0.25rem; font-family: var(--font-mono); font-size: 0.68rem; font-weight: 700; }}
    .bsm-inputs input, .bsm-inputs select {{
      border: 1px solid var(--ink-black); background: #fff; padding: 0.4rem 0.55rem;
      font-family: var(--font-mono); font-size: 0.8rem; font-weight: 600;
    }}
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
      background: rgba(255,255,255,0.75); border: 1px solid var(--ink-black);
      padding: 0.78rem 1rem; text-align: center; font-family: var(--font-mono);
      font-size: 0.92rem; margin: 1.15rem 0; overflow-x: auto;
    }}
    code {{ background: rgba(10,10,10,0.06); padding: 0.1rem 0.32rem; font-family: var(--font-mono); font-size: 0.88em; }}
    @media print {{
      .paper-topbar, .paper-actions, .table-controls, .interactive-bsm-box, .toc-strip {{ display: none !important; }}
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
        <a href="../index.html#research">&larr; RESUME RESEARCH</a>
        <a href="systematic-credit-spreads-nifty-banknifty.html">CREDIT SPREADS</a>
        <a href="harvesting-indian-variance-risk-premium-90day-spreads.html">PAPER 01</a>
        <a href="margin-shield-capital-efficiency-defined-risk-spreads.html">PAPER 02</a>
        <a href="selling-time-without-losing-sleep-dynamic-adjustments.html">PAPER 03</a>
        <a href="hidden-cost-of-over-automation-positional-psychology.html">PAPER 04</a>
        <button type="button" class="nav-print-btn" onclick="window.print()">PRINT PAPER</button>
      </nav>
    </div>
  </header>

  <div class="dateline-bar">
    <div class="container dateline-inner">
      <div class="dateline-left">
        <span class="pulse-dot" aria-hidden="true"></span>
        <span>MONOGRAPH &bull; OPTION GREEKS ON NSE (65-UNIT NIFTY LOT &bull; TUESDAY EXPIRY) &bull; DEC 2026</span>
      </div>
    </div>
  </div>

  <main class="paper-shell">
    <div class="paper-topbar">
      <a href="../index.html#research" class="back-link">&larr; BACK TO RESUME</a>
      <div class="paper-actions">
        <a href="../assets/articles/docx/Decoding_Option_Greeks_Indian_Derivatives_Market.docx" download class="filter-pill">DOWNLOAD (.DOCX) &darr;</a>
        <a href="https://github.com/tanujky/tanujky.github.io/blob/main/articles/decoding-option-greeks-indian-derivatives-market.md" target="_blank" rel="noopener noreferrer" class="filter-pill">GITHUB ARCHIVE (.MD) &#8599;</a>
        <button type="button" class="filter-pill is-active" onclick="window.print()">PRINT / SAVE PDF</button>
      </div>
    </div>

    <article>
      <div class="paper-kicker">QUANTITATIVE DERIVATIVES MONOGRAPH &bull; FIRST- &amp; SECOND-ORDER SENSITIVITIES</div>
      <h1 class="paper-title">{html.escape(title)}</h1>
      <div class="citation-strip">
        <strong>AUTHOR:</strong> Dr. Tanuj Kumar Yadav, Ph.D. (Commerce) &bull; Independent Derivatives Researcher &amp; Options Trader<br />
        <strong>MARKET BENCHMARK (DEC 2026):</strong> NIFTY 50 Spot 25,930 (Dec 14 Close: 25,931.50) &bull; India VIX 14.97% &bull; NIFTY Lot = 65 &bull; BANKNIFTY Lot = 30 &bull; r = 6.50%, q = 1.20%
      </div>

      <nav class="toc-strip" aria-label="Article Sections">
        <strong>MONOGRAPH CONTENTS</strong>
        <div class="toc-links">
          <a href="#1-mathematical-microstructure-foundations-black-scholes-merton-on-nse">1. BSM &amp; NSE Microstructure</a>
          <a href="#2-first-order-greeks-intuition-formulas-worked-nifty-examples-65-lot-size">2. First-Order Greeks</a>
          <a href="#3-second-order-higher-order-greeks-the-hidden-risk-multipliers">3. Second-Order Greeks</a>
          <a href="#4-comprehensive-master-reference-table-all-8-greeks">4. Master Reference Table</a>
          <a href="#5-practical-strategy-lab-three-worked-indian-market-case-studies">5. Strategy Lab (3 Scenarios)</a>
          <a href="#6-conclusion">6. Conclusion</a>
          <a href="#references">7. APA References</a>
        </div>
      </nav>

      <div class="paper-prose">
        {body_with_widget}
      </div>
    </article>
  </main>

  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
    onload="renderMathInElement(document.body, {{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'$',right:'$',display:false}}]}});"></script>

  <script>
  (function() {{
    // 1. Interactive Master Greek Reference Table Filter & Search
    const ctrl = document.getElementById('master-greek-controls');
    const masterTbl = document.querySelector('table[data-table-index="3"]');
    if (ctrl && masterTbl) {{
      let activeGroup = 'all';
      const rows = Array.from(masterTbl.querySelectorAll('tbody tr'));
      const searchEl = document.getElementById('greek-search-input');

      function applyFilter() {{
        const q = (searchEl ? searchEl.value : '').trim().toLowerCase();
        rows.forEach((tr) => {{
          const grpOk = activeGroup === 'all' || tr.dataset.greekGroup === activeGroup;
          const txtOk = !q || tr.textContent.toLowerCase().includes(q);
          tr.style.display = (grpOk && txtOk) ? '' : 'none';
        }});
      }}

      ctrl.querySelectorAll('button[data-greek-group]').forEach((btn) => {{
        btn.addEventListener('click', () => {{
          ctrl.querySelectorAll('button[data-greek-group]').forEach(b => b.classList.remove('is-active'));
          btn.classList.add('is-active');
          activeGroup = btn.dataset.greekGroup;
          applyFilter();
        }});
      }});
      if (searchEl) searchEl.addEventListener('input', applyFilter);
    }}

    // 2. Interactive Live NSE NIFTY BSM Greek Calculator
    function normPdf(x) {{ return Math.exp(-0.5 * x * x) / Math.sqrt(2 * Math.PI); }}
    function normCdf(x) {{
      const a1=0.254829592, a2=-0.284496736, a3=1.421413741, a4=-1.453152027, a5=1.061405429, p=0.3275911;
      const sign = x < 0 ? -1 : 1;
      const ax = Math.abs(x) / Math.sqrt(2);
      const t = 1 / (1 + p * ax);
      const y = 1 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * Math.exp(-ax * ax);
      return 0.5 * (1 + sign * y);
    }}

    let qtyMult = 1;
    const inputs = ['bsm-s','bsm-k','bsm-dte','bsm-iv','bsm-type'].map(id => document.getElementById(id));
    function recalcBsm() {{
      const S = parseFloat(document.getElementById('bsm-s').value) || 25930;
      const K = parseFloat(document.getElementById('bsm-k').value) || 25000;
      const dte = Math.max(1, parseFloat(document.getElementById('bsm-dte').value) || 30);
      const sig = Math.max(0.01, (parseFloat(document.getElementById('bsm-iv').value) || 15) / 100);
      const otype = document.getElementById('bsm-type').value;
      const r = 0.065, q = 0.012, T = dte / 365;
      const sqT = Math.sqrt(T);
      const d1 = (Math.log(S / K) + (r - q + 0.5 * sig * sig) * T) / (sig * sqT);
      const d2 = d1 - sig * sqT;
      const dq = Math.exp(-q * T), dr = Math.exp(-r * T), pdf = normPdf(d1);

      let price, delta, thetaAnn, rhoRaw, charmAnn;
      if (otype === 'call') {{
        price = S * dq * normCdf(d1) - K * dr * normCdf(d2);
        delta = dq * normCdf(d1);
        thetaAnn = -(S * dq * pdf * sig) / (2 * sqT) - r * K * dr * normCdf(d2) + q * S * dq * normCdf(d1);
        rhoRaw = K * T * dr * normCdf(d2);
        charmAnn = q * dq * normCdf(d1) - dq * pdf * ((2 * (r - q) * T - d2 * sig * sqT) / (2 * T * sig * sqT));
      }} else {{
        price = K * dr * normCdf(-d2) - S * dq * normCdf(-d1);
        delta = dq * (normCdf(d1) - 1);
        thetaAnn = -(S * dq * pdf * sig) / (2 * sqT) + r * K * dr * normCdf(-d2) - q * S * dq * normCdf(-d1);
        rhoRaw = -K * T * dr * normCdf(-d2);
        charmAnn = -q * dq * normCdf(-d1) - dq * pdf * ((2 * (r - q) * T - d2 * sig * sqT) / (2 * T * sig * sqT));
      }}
      const gamma = (dq * pdf) / (S * sig * sqT);
      const vega1 = S * dq * pdf * sqT * 0.01;
      const vanna1 = -dq * pdf * (d2 / sig) * 0.01;
      const vomma1 = (S * dq * pdf * sqT) * (d1 * d2 / sig) * 0.0001;

      const row = document.getElementById('live-bsm-row');
      if (!row) return;
      const fmt = (v, d=2) => (v * qtyMult).toLocaleString('en-IN', {{ minimumFractionDigits: d, maximumFractionDigits: d }});
      row.innerHTML = [
        '₹' + fmt(price, 2),
        (delta * qtyMult).toFixed(qtyMult === 1 ? 3 : 2),
        (gamma * qtyMult).toFixed(qtyMult === 1 ? 6 : 4),
        '₹' + fmt(thetaAnn / 365, 2),
        '₹' + fmt(vega1, 2),
        '₹' + fmt(rhoRaw * 0.01, 2),
        (vanna1 * qtyMult).toFixed(4),
        ((charmAnn / 365) * qtyMult).toFixed(4),
        '₹' + fmt(vomma1, 2)
      ].map(x => `<td>${{x}}</td>`).join('');
    }}

    document.querySelectorAll('.bsm-lot-toggle button').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.bsm-lot-toggle button').forEach(b => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        qtyMult = parseInt(btn.dataset.qty, 10) || 1;
        recalcBsm();
      }});
    }});
    inputs.forEach(el => {{ if (el) el.addEventListener('input', recalcBsm); }});
    recalcBsm();
  }})();
  </script>
</body>
</html>"""
    out_path.write_text(page_html, encoding="utf-8")
    print(f"Exported Website Broadsheet HTML -> {out_path}")


def main():
    # 1. Deliverables inside ./option_greeks_paper/deliverables/
    docx_out = DELIVERABLES_DIR / "Decoding_Option_Greeks_Indian_Derivatives_Market.docx"
    html_out = DELIVERABLES_DIR / "Decoding_Option_Greeks_Indian_Derivatives_Market.html"
    build_docx(MD_SRC, docx_out)
    build_standalone_offline_html(MD_SRC, html_out)

    # 2. Copy charts, DOCX, and rewritten Markdown to website
    for png in CHARTS_SRC.glob("*.png"):
        shutil.copy2(png, WEB_CHARTS_DST / png.name)
    shutil.copy2(docx_out, WEB_DOCX_DST / docx_out.name)

    md_web_text = MD_SRC.read_text(encoding="utf-8").replace("../charts/", "../assets/articles/greeks/")
    web_md_out = WEB_ARTICLES_DST / "decoding-option-greeks-indian-derivatives-market.md"
    web_md_out.write_text(md_web_text, encoding="utf-8")

    # 3. Build website article HTML
    web_html_out = WEB_ARTICLES_DST / "decoding-option-greeks-indian-derivatives-market.html"
    build_website_article_html(MD_SRC, web_html_out)
    print("All deliverables and website assets published successfully.")


if __name__ == "__main__":
    main()
