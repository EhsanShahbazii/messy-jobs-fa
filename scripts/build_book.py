#!/usr/bin/env python3
"""
Assembles the complete Persian HTML edition of
'Messy Jobs: The Work That AI Cannot Reach' (شغل‌های به‌هم‌ریخته)
with exact book design, Lahzeh font, SVG figures, clickable TOC,
202 bidirectional endnotes, front/back covers, and print-ready CSS.
"""
import html
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FA_DIR = ROOT / "chapters"
ENDNOTES_PATH = ROOT / "data" / "endnotes.json"
OUT_HTML = ROOT / "docs" / "index.html"

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

def to_fa_digits(n):
    return str(n).translate(PERSIAN_DIGITS)

# Exact Persian SVG recreation of Figure on p.16 ("Autonomy threshold")
AUTONOMY_SVG = """
<figure class="book-figure" aria-label="نمودار آستانه خودمختاری">
  <div class="fig-title">آستانه خودمختاری</div>
  <svg viewBox="0 0 680 245" width="100%" direction="ltr" xmlns="http://www.w3.org/2000/svg" role="img" style="direction:ltr; font-family:'Lahzeh',sans-serif;">
    <defs>
      <marker id="arrowUp" viewBox="0 0 10 10" refX="5" refY="1" markerWidth="8" markerHeight="8" orient="auto">
        <path d="M1,9 L5,1 L9,9 Z" fill="#1c1c1c"/>
      </marker>
      <marker id="arrowRight" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">
        <path d="M1,1 L9,5 L1,9 Z" fill="#1c1c1c"/>
      </marker>
    </defs>

    <!-- Upper region: AI operates autonomously -->
    <rect x="115" y="20" width="490" height="162" fill="#a6a6a6"/>
    <!-- Lower region: Human assisted by AI -->
    <path d="M115,182 C215,115 385,48 605,40 L605,182 Z" fill="#d3d3d3"/>
    <!-- Dividing curve -->
    <path d="M115,182 C215,115 385,48 605,40" fill="none" stroke="#2f2f2f" stroke-width="3.6"/>

    <!-- Y-axis ticks -->
    <g stroke="#222" stroke-width="1.2">
      <line x1="115" y1="20" x2="122" y2="20"/>
      <line x1="115" y1="47" x2="122" y2="47"/>
      <line x1="115" y1="74" x2="122" y2="74"/>
      <line x1="115" y1="101" x2="122" y2="101"/>
      <line x1="115" y1="128" x2="122" y2="128"/>
      <line x1="115" y1="155" x2="122" y2="155"/>
    </g>

    <!-- Axes -->
    <line x1="115" y1="182" x2="115" y2="6" stroke="#1c1c1c" stroke-width="2" marker-end="url(#arrowUp)"/>
    <line x1="115" y1="182" x2="622" y2="182" stroke="#1c1c1c" stroke-width="2" marker-end="url(#arrowRight)"/>

    <!-- Y-axis labels -->
    <text x="103" y="25" text-anchor="end" font-size="11.5" font-weight="500" fill="#222">بالا</text>
    <text x="103" y="185" text-anchor="end" font-size="11.5" font-weight="500" fill="#222">پایین</text>
    <text transform="translate(52,102) rotate(-90)" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1a1a1a">توانایی هوش مصنوعی</text>

    <!-- X-axis labels -->
    <text x="148" y="203" text-anchor="middle" font-size="11" font-weight="500" fill="#222">شغل‌های تک‌وظیفه‌ای</text>
    <text x="360" y="203" text-anchor="middle" font-size="11" font-weight="500" fill="#222">بسته‌های وظایف</text>
    <text x="568" y="203" text-anchor="middle" font-size="11" font-weight="500" fill="#222">شبکه روابط</text>
    <text x="360" y="232" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1a1a1a">میزان به‌هم‌ریختگی</text>

    <!-- Region labels -->
    <text x="235" y="66" text-anchor="middle" font-size="13.5" font-weight="700" fill="#181818">هوش مصنوعی به‌صورت</text>
    <text x="235" y="86" text-anchor="middle" font-size="13.5" font-weight="700" fill="#181818">خودمختار عمل می‌کند</text>

    <text x="488" y="138" text-anchor="middle" font-size="13.5" font-weight="700" fill="#181818">انسان با کمک</text>
    <text x="488" y="158" text-anchor="middle" font-size="13.5" font-weight="700" fill="#181818">هوش مصنوعی</text>
  </svg>
</figure>
"""

def render_isbn_barcode_svg(isbn="9798995221906"):
    """Crisp visual barcode SVG for back cover (EAN-13 aesthetic)."""
    # Deterministic bar pattern representing ISBN-13
    pattern = "101"
    for i, ch in enumerate(isbn):
        d = int(ch)
        bits = f"{(d * 7 + i * 3 + 5) % 127:07b}"
        if i == 6:
            pattern += "01010"
        pattern += bits
    pattern += "101"
    bars = []
    x = 8
    bw = 1.65
    for idx, b in enumerate(pattern):
        if b == "1":
            is_guard = idx < 3 or idx >= len(pattern) - 3 or (45 <= idx <= 49)
            h = 56 if is_guard else 48
            bars.append(f'<rect x="{x:.2f}" y="14" width="{bw:.2f}" height="{h}" fill="#1a1a1a"/>')
        x += bw
    total_w = x + 8
    formatted = f"979-8-99522-190-6"
    return f'''<svg viewBox="0 0 {total_w:.1f} 80" width="150" height="72" direction="ltr" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="ISBN {formatted}" style="direction:ltr;">
      <rect width="100%" height="100%" fill="#ffffff"/>
      <text x="{total_w/2:.1f}" y="10" text-anchor="middle" font-family="Georgia,serif" font-size="8.2" fill="#1a1a1a">ISBN {formatted}</text>
      {''.join(bars)}
      <text x="{total_w/2:.1f}" y="76" text-anchor="middle" font-family="monospace" font-size="8.6" letter-spacing="1.4" fill="#1a1a1a">9 798995 221906</text>
    </svg>'''

def format_inline(text, ref_counts):
    """Convert inline markdown (**bold**, [^N], <span class="en">...</span>‌suffix) safely."""
    # Preserve existing <span class="en...">...</span> tags using placeholders
    spans = []
    def stash_span(m):
        idx = len(spans)
        full = m.group(0)
        # Escape bare '&' inside stashed English spans (e.g., Allen & Overy)
        full = re.sub(r'&(?!(?:amp|lt|gt|quot|apos|#x[0-9a-fA-F]+|#\d+);)', '&amp;', full)
        spans.append(full)
        return f"\x00SPAN{idx}\x00"

    # First protect <span class="en...">...</span> glued with ZWNJ + Persian suffix so suffix never wraps alone!
    text = re.sub(
        r'(<span class="en(?: italic)?">[^<]+</span>)\u200c(هایش|هایم|هایت|هایی|ها|های|ای|اش|ام|ات|تر|ترین|مان|تان|شان)(?![آ-ی\u200c])',
        '<span class="en-join">\\1\u200c\\2</span>',
        text,
    )
    # Stash nested en-join FIRST (matching inner <span>...</span> explicitly so regex never stops early!)
    text = re.sub(
        r'<span class="en-join"><span class="en(?: italic)?">[^<]+</span>[^<]+</span>',
        stash_span,
        text,
    )
    text = re.sub(r'<span class="en(?: italic)?">[^<]+</span>', stash_span, text)

    # Escape raw HTML outside stashed spans
    text = html.escape(text, quote=False)

    # Footnote markers [^N] -> clickable bidirectional superscript with Persian digits
    def repl_fn(m):
        num = m.group(1)
        ref_counts.append(int(num))
        fa_num = to_fa_digits(num)
        return f'<sup class="fn"><a id="ref-{num}" href="#fn-{num}" data-fn="{num}" title="مشاهده پانوشت {fa_num}">{fa_num}</a></sup>'
    text = re.sub(r'\[\^(\d+)\]', repl_fn, text)

    # Bold **...** (Persian-safe emphasis; NO italic on Persian!)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)

    # Safety: if any stray *...* wraps pure ASCII, convert to italic English span; if Persian, convert to subtle <strong> (never faux italic!)
    def repl_star(m):
        inner = m.group(1)
        if re.search(r'[\u0600-\u06FF]', inner):
            return f'<strong>{inner}</strong>'
        return f'<span class="en italic">{inner}</span>'
    text = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', repl_star, text)

    # Restore stashed HTML spans
    for i, sp in enumerate(spans):
        text = text.replace(f"\x00SPAN{i}\x00", sp)

    return text

def parse_chapter_md(path: Path, ref_counts):
    raw = path.read_text(encoding="utf-8").strip()
    meta = {}
    blocks = []
    lines = raw.splitlines()
    buf = []

    def flush_buf():
        nonlocal buf
        if not buf:
            return
        para = " ".join(x.strip() for x in buf if x.strip()).strip()
        buf = []
        if not para:
            return
        if para.startswith(">"):
            # blockquote
            qtext = " ".join(re.sub(r'^>\s?', '', l).strip() for l in para.split(" > "))
            blocks.append(("blockquote", qtext))
        else:
            blocks.append(("p", para))

    in_quote = False
    q_lines = []
    for line in lines:
        s = line.strip()
        # HTML comment markers (with or without colon payload)
        if re.match(r'^<!--.*?-->$', s):
            if in_quote:
                blocks.append(("blockquote", "\n".join(q_lines)))
                q_lines, in_quote = [], False
            flush_buf()
            m_meta = re.match(r'^<!--\s*([A-Z_]+):\s*(.*?)\s*-->$', s)
            if m_meta:
                k, v = m_meta.group(1), m_meta.group(2)
                if k == "FIGURE":
                    blocks.append(("figure", v))
                else:
                    meta[k] = v
            continue
        if not s:
            if in_quote:
                blocks.append(("blockquote", "\n".join(q_lines)))
                q_lines, in_quote = [], False
            flush_buf()
            continue
        if s.startswith(">"):
            flush_buf()
            in_quote = True
            q_lines.append(re.sub(r'^>\s?', '', s))
            continue
        elif in_quote:
            blocks.append(("blockquote", "\n".join(q_lines)))
            q_lines, in_quote = [], False
        if s.startswith("#### "):
            flush_buf()
            blocks.append(("h4", s[5:].strip()))
        elif s.startswith("### "):
            flush_buf()
            blocks.append(("h3", s[4:].strip()))
        elif s.startswith("## "):
            flush_buf()
            blocks.append(("h2", s[3:].strip()))
        elif s.startswith("# "):
            flush_buf()
            blocks.append(("h1", s[2:].strip()))
        elif re.match(r'^[-*•]\s+', s):
            flush_buf()
            blocks.append(("li", re.sub(r'^[-*•]\s+', '', s)))
        else:
            buf.append(s)

    if in_quote:
        blocks.append(("blockquote", "\n".join(q_lines)))
    flush_buf()

    return meta, blocks

def render_blocks_html(blocks, ref_counts):
    out = []
    in_list = False
    for kind, content in blocks:
        if kind == "li":
            if not in_list:
                out.append('<ul class="book-list">')
                in_list = True
            out.append(f'<li>{format_inline(content, ref_counts)}</li>')
            continue
        elif in_list:
            out.append('</ul>')
            in_list = False

        if kind == "h1":
            out.append(f'<h1 class="sec-h1">{format_inline(content, ref_counts)}</h1>')
        elif kind == "h2":
            out.append(f'<h2 class="sec-h2">{format_inline(content, ref_counts)}</h2>')
        elif kind == "h3":
            out.append(f'<h3 class="sec-h3">{format_inline(content, ref_counts)}</h3>')
        elif kind == "h4":
            out.append(f'<h4 class="sec-h4">{format_inline(content, ref_counts)}</h4>')
        elif kind == "p":
            out.append(f'<p>{format_inline(content, ref_counts)}</p>')
        elif kind == "blockquote":
            parts = content.split("\n")
            q_html = []
            for pt in parts:
                if pt.startswith("—"):
                    q_html.append(f'<div class="praise-author">{format_inline(pt, ref_counts)}</div>')
                else:
                    q_html.append(f'<p class="praise-body">{format_inline(pt, ref_counts)}</p>')
            out.append(f'<blockquote class="book-quote">{"".join(q_html)}</blockquote>')
        elif kind == "figure":
            if content == "autonomy_threshold":
                out.append(AUTONOMY_SVG)
    if in_list:
        out.append('</ul>')
    return "\n".join(out)

def linkify_endnote_text(text):
    # Clean stray space inside URLs like `JonesTonetti_ Automation.pdf`
    text = re.sub(r'(https?://\S+)_\s+([A-Za-z0-9._-]+)', r'\1_\2', text)
    esc = html.escape(text, quote=False)
    def repl_url(m):
        url = m.group(0)
        trailing = ""
        while url and url[-1] in ".,;:)":
            trailing = url[-1] + trailing
            url = url[:-1]
        return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{url}</a>{trailing}'
    esc = re.sub(r'https?://[^\s<]+', repl_url, esc)
    return esc

BOOK_SECTIONS = [
    ("sec-praise", "00-frontmatter/praise.md", "praise", "تحسین‌ها از کتاب"),
    ("sec-preface", "00-frontmatter/preface.md", "preface", "پیشگفتار"),
    ("sec-ch01", "01-cheap-cognition.md", "chapter", "فصل ۱: شناخت ارزان"),
    ("sec-part1", "part-01-messy-jobs-spectrum.md", "part", "بخش اول: طیف شغل‌های به‌هم‌ریخته"),
    ("sec-ch02", "02-tier-one-disappearing-jobs.md", "chapter", "فصل ۲: سطح یک — شغل‌های تک‌وظیفه‌ای روبه‌زوال"),
    ("sec-ch03", "03-tier-two-what-holds-jobs-together.md", "chapter", "فصل ۳: سطح دو — چه چیزی شغل‌ها را کنار هم نگه می‌دارد؟"),
    ("sec-ch04", "04-one-person-company.md", "chapter", "فصل ۴: شرکت تک‌نفره"),
    ("sec-ch05", "05-rise-of-middle-class.md", "chapter", "فصل ۵: ظهور طبقه متوسط"),
    ("sec-part2", "part-02-tier-three-nexus-of-relations.md", "part", "بخش دوم: سطح سه — شبکه روابط"),
    ("sec-ch06", "06-authority-as-relationship-management.md", "chapter", "فصل ۶: اقتدار به‌مثابه مدیریت روابط"),
    ("sec-ch07", "07-orchestrating-relationships.md", "chapter", "فصل ۷: هماهنگ‌سازی روابط"),
    ("sec-ch08", "08-humanness-premium.md", "chapter", "فصل ۸: پاداش انسان‌بودن"),
    ("sec-part3", "part-03-organizing-human-ai-bundle.md", "part", "بخش سوم: سازمان‌دهی بسته انسان و هوش مصنوعی"),
    ("sec-ch09", "09-compressed-signals.md", "chapter", "فصل ۹: سیگنال‌های فشرده"),
    ("sec-ch10", "10-workslop.md", "chapter", "فصل ۱۰: پدیده Workslop"),
    ("sec-ch11", "11-mediocrity-trap.md", "chapter", "فصل ۱۱: دام میان‌مایگی"),
    ("sec-ch12", "12-career-ladder-is-broken.md", "chapter", "فصل ۱۲: نردبان پیشرفت شغلی شکسته است"),
    ("sec-ch13", "13-economy-of-messy-jobs.md", "chapter", "فصل ۱۳: اقتصاد شغل‌های به‌هم‌ریخته"),
    ("sec-ack", "99-backmatter/acknowledgements.md", "back", "قدردانی"),
    ("sec-authors", "99-backmatter/about-the-authors.md", "back", "درباره نویسندگان"),
]

def main():
    missing = [fn for _, fn, _, _ in BOOK_SECTIONS if not (FA_DIR / fn).exists()]
    if missing:
        raise SystemExit(f"Missing translated files: {missing}")

    endnotes = json.loads(ENDNOTES_PATH.read_text(encoding="utf-8"))
    ref_counts = []

    sections_html = []
    toc_entries = []

    # Static front-matter & covers handled directly in template, dynamic sections rendered here
    for sec_id, fn, kind, toc_label in BOOK_SECTIONS:
        meta, blocks = parse_chapter_md(FA_DIR / fn, ref_counts)
        if kind == "praise":
            # Split praise blocks onto balanced flowable container
            inner = render_blocks_html(blocks, ref_counts)
            sections_html.append(f'<section class="flow-section praise-section" id="{sec_id}" data-title="{html.escape(toc_label)}" data-kind="front">\n{inner}\n</section>')
        elif kind == "preface":
            inner = render_blocks_html(blocks, ref_counts)
            sections_html.append(f'<section class="flow-section" id="{sec_id}" data-title="پیشگفتار" data-kind="front">\n{inner}\n</section>')
            toc_entries.append(("front", sec_id, "پیشگفتار", ""))
        elif kind == "part":
            part_num = html.escape(meta.get("PART_NUM", ""))
            # Remove h1 from normal flow and render as dedicated centered part opener page
            title = ""
            rest = []
            for b in blocks:
                if b[0] == "h1" and not title:
                    title = b[1]
                else:
                    rest.append(b)
            rest_html = render_blocks_html(rest, ref_counts)
            sections_html.append(f'''<section class="fixed-page part-page" id="{sec_id}" data-title="{part_num}: {html.escape(title)}" data-kind="part">
  <div class="part-inner">
    <div class="part-kicker">{part_num}</div>
    <h1 class="part-title">{format_inline(title, ref_counts)}</h1>
    {f'<div class="part-intro">{rest_html}</div>' if rest_html else ''}
  </div>
</section>''')
            toc_entries.append(("part", sec_id, f"{part_num}: {title}", ""))
        elif kind == "chapter":
            ch_num = html.escape(meta.get("CHAPTER_NUM", ""))
            ch_title = ""
            ch_sub = ""
            rest = []
            for b in blocks:
                if b[0] == "h1" and not ch_title:
                    ch_title = b[1]
                elif b[0] == "h2" and not ch_sub and not rest:
                    ch_sub = b[1]
                else:
                    rest.append(b)
            header_html = f'''<div class="chapter-header">
  <div class="chapter-kicker">فصل {ch_num}</div>
  <h1 class="chapter-title">{format_inline(ch_title, ref_counts)}</h1>
  {f'<div class="chapter-subtitle">{format_inline(ch_sub, ref_counts)}</div>' if ch_sub else ''}
</div>'''
            body_html = render_blocks_html(rest, ref_counts)
            plain_title = re.sub(r'<[^>]+>', '', ch_title)
            sections_html.append(f'''<section class="flow-section chapter-section" id="{sec_id}" data-title="فصل {ch_num}: {html.escape(plain_title)}" data-kind="chapter">
{header_html}
{body_html}
</section>''')
            toc_entries.append(("chapter", sec_id, ch_title, ch_num))
        elif kind == "back":
            inner = render_blocks_html(blocks, ref_counts)
            sections_html.append(f'<section class="flow-section back-section" id="{sec_id}" data-title="{html.escape(toc_label)}" data-kind="back">\n{inner}\n</section>')
            toc_entries.append(("back", sec_id, toc_label, ""))

    # Validate endnote references 1..202
    ref_set = set(ref_counts)
    expected = set(range(1, 203))
    missing_refs = sorted(expected - ref_set)
    extra_refs = sorted(ref_set - expected)
    print(f"Footnote refs found: {len(ref_counts)} total, {len(ref_set)} unique.")
    if missing_refs:
        print(f"  WARNING missing footnote refs: {missing_refs}")
    if extra_refs:
        print(f"  WARNING extra footnote refs: {extra_refs}")

    # Render Endnotes section (LTR scholarly English references, crisp rule at end)
    en_items = []
    for i in range(1, 203):
        note = endnotes[str(i)]
        fa_i = to_fa_digits(i)
        en_items.append(
            f'<div class="endnote-item" id="fn-{i}">'
            f'<a class="endnote-num" href="#ref-{i}" title="بازگشت به متن">[{i}]</a> '
            f'<span class="endnote-body">{linkify_endnote_text(note)}</span>'
            f'</div>'
        )
    sections_html.append(f'''<section class="flow-section endnotes-section" id="sec-endnotes" data-title="پانوشت‌ها و منابع" data-kind="endnotes">
  <h1 class="sec-h1">پانوشت‌ها و منابع</h1>
  <div class="endnotes-intro">تمامی ۲۰۲ منبع و یادداشت نسخه اصلی کتاب برای ارجاع دقیق، با حفظ لینک‌ها و عناوین اصلی انگلیسی آورده شده‌اند. روی شماره هر پانوشت کلیک کنید تا به همان بخش متن برگردید.</div>
  <div class="endnotes-list" dir="ltr">
    {"".join(en_items)}
  </div>
  <div class="endnotes-end-rule"><img src="assets/page_169_img_1.jpeg" alt="" aria-hidden="true"></div>
</section>''')
    toc_entries.append(("back", "sec-endnotes", "پانوشت‌ها و منابع", ""))

    # Build static TOC markup (printed TOC lists numbered pages cleanly from Preface=1; drawer includes covers & front matter!)
    toc_html_items = []
    drawer_items = [
        '<button class="drawer-link" data-target="page-cover">جلد کتاب</button>',
        '<button class="drawer-link" data-target="sec-praise">تحسین‌ها از کتاب</button>',
        '<button class="drawer-link" data-target="sec-toc">فهرست مطالب</button>',
    ]
    for kind, sid, label, ch_num in toc_entries:
        if kind == "part":
            toc_html_items.append(f'<div class="toc-row toc-part" data-target="{sid}"><span class="toc-label">{label}</span><span class="toc-dots"></span><span class="toc-page">—</span></div>')
            drawer_items.append(f'<button class="drawer-link drawer-part" data-target="{sid}">{label}</button>')
        elif kind == "chapter":
            toc_html_items.append(f'<div class="toc-row toc-chapter" data-target="{sid}"><span class="toc-num">فصل {ch_num}</span><span class="toc-label">{label}</span><span class="toc-dots"></span><span class="toc-page">—</span></div>')
            plain = re.sub(r'<[^>]+>', '', label)
            drawer_items.append(f'<button class="drawer-link drawer-ch" data-target="{sid}">فصل {ch_num}: {plain}</button>')
        else:
            toc_html_items.append(f'<div class="toc-row toc-front" data-target="{sid}"><span class="toc-label">{label}</span><span class="toc-dots"></span><span class="toc-page">—</span></div>')
            drawer_items.append(f'<button class="drawer-link" data-target="{sid}">{label}</button>')
    drawer_items.append('<button class="drawer-link" data-target="page-back-cover">پشت جلد</button>')

    barcode_svg = render_isbn_barcode_svg("9798995221906")

    # Note: assemble complete standalone HTML!
    doc_html = f'''<!DOCTYPE html>
<html lang="fa" dir="rtl" data-theme="paper" data-mode="book">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>شغل‌های به‌هم‌ریخته — کارهایی که هوش مصنوعی به آن‌ها نمی‌رسد</title>
<style>
  /* === EMBEDDED LOCAL LAHZEH FONT === */
  @font-face {{
    font-family: 'Lahzeh';
    src: url('assets/fonts/Lahzeh-Medium.ttf') format('truetype');
    font-weight: 400 500;
    font-style: normal;
    font-display: block;
  }}
  @font-face {{
    font-family: 'Lahzeh';
    src: url('assets/fonts/Lahzeh-Bold.ttf') format('truetype');
    font-weight: 600 800;
    font-style: normal;
    font-display: block;
  }}

  :root {{
    --desk-bg: #e5e1d8;
    --page-bg: #fffefa;
    --cover-bg: #fbfbf3;
    --ink: #1e1d1b;
    --ink-muted: #5a5751;
    --rule: #dcd7cc;
    --accent: #1b4d3e;
    --link: #1c4e80;
    --toolbar-bg: rgba(255, 254, 250, 0.94);
    --shadow: 0 14px 40px rgba(32, 28, 22, 0.13), 0 2px 6px rgba(32, 28, 22, 0.06);
    --page-w: 680px;
    --page-h: 880px;
    --pad-top: 64px;
    --pad-bottom: 66px;
    --pad-side: 70px;
    --body-size: 13px;
    --body-lh: 1.92;
  }}

  html[data-theme="white"] {{
    --desk-bg: #ececec;
    --page-bg: #ffffff;
    --cover-bg: #fdfdf9;
  }}

  html[data-theme="dark"] {{
    --desk-bg: #121211;
    --page-bg: #1c1b19;
    --cover-bg: #1e1d1a;
    --ink: #e8e3da;
    --ink-muted: #a69f93;
    --rule: #34312c;
    --accent: #6ec4a7;
    --link: #7fb2e5;
    --toolbar-bg: rgba(28, 27, 25, 0.94);
    --shadow: 0 14px 40px rgba(0, 0, 0, 0.45);
  }}

  * {{ box-sizing: border-box; }}

  html, body {{
    margin: 0;
    padding: 0;
    background: var(--desk-bg);
    color: var(--ink);
    font-family: 'Lahzeh', 'Vazirmatn', system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
    font-feature-settings: "kern" 1, "liga" 1, "calt" 1;
  }}

  /* === FLOATING READER TOOLBAR (hidden in print) === */
  .toolbar {{
    position: fixed;
    top: 14px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 1000;
    display: flex;
    align-items: center;
    gap: 6px;
    background: var(--toolbar-bg);
    backdrop-filter: blur(10px);
    border: 1px solid var(--rule);
    border-radius: 999px;
    padding: 5px 10px;
    box-shadow: 0 6px 22px rgba(0,0,0,0.09);
    font-size: 12px;
    color: var(--ink);
  }}
  .toolbar button {{
    appearance: none;
    border: 1px solid transparent;
    background: transparent;
    color: var(--ink);
    font-family: 'Lahzeh', sans-serif;
    font-size: 11.5px;
    font-weight: 500;
    padding: 4px 10px;
    border-radius: 999px;
    cursor: pointer;
    white-space: nowrap;
    transition: background .15s ease, border-color .15s ease;
  }}
  .toolbar button:hover {{ background: rgba(128,128,128,0.12); }}
  .toolbar button.active {{ border-color: var(--rule); background: rgba(128,128,128,0.14); font-weight: 700; }}
  .toolbar .tb-sep {{ width: 1px; height: 16px; background: var(--rule); margin: 0 2px; }}
  .toolbar .tb-pos {{ font-size: 11px; color: var(--ink-muted); padding: 0 6px; white-space: nowrap; }}

  /* === SLIDE-OUT TOC DRAWER === */
  .drawer-backdrop {{
    position: fixed; inset: 0; background: rgba(0,0,0,0.3);
    z-index: 1100; opacity: 0; pointer-events: none; transition: opacity .2s ease;
  }}
  .drawer-backdrop.open {{ opacity: 1; pointer-events: auto; }}
  .drawer {{
    position: fixed; top: 0; right: 0; bottom: 0; width: 320px; max-width: 88vw;
    background: var(--page-bg); color: var(--ink);
    z-index: 1200; transform: translateX(100%); transition: transform .22s ease;
    box-shadow: -8px 0 32px rgba(0,0,0,0.18);
    display: flex; flex-direction: column;
  }}
  .drawer.open {{ transform: translateX(0); }}
  .drawer-head {{
    display: flex; align-items: center; justify-content: space-between;
    padding: 16px 20px; border-bottom: 1px solid var(--rule);
  }}
  .drawer-head strong {{ font-size: 15px; font-weight: 700; }}
  .drawer-close {{
    border: none; background: transparent; color: var(--ink);
    font-size: 20px; cursor: pointer; line-height: 1; padding: 2px 6px;
  }}
  .drawer-body {{ overflow-y: auto; padding: 12px 10px 28px; }}
  .drawer-link {{
    display: block; width: 100%; text-align: right;
    border: none; background: transparent; color: var(--ink);
    font-family: 'Lahzeh', sans-serif; font-size: 12.5px; line-height: 1.65;
    padding: 7px 12px; border-radius: 8px; cursor: pointer;
  }}
  .drawer-link:hover {{ background: rgba(128,128,128,0.12); }}
  .drawer-part {{ font-weight: 700; color: var(--accent); margin-top: 10px; }}
  .drawer-ch {{ padding-right: 22px; }}

  /* === BOOK WRAPPER === */
  .book-stage {{
    padding: 68px 20px 60px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 28px;
  }}

  /* === PRINTED PAGE SHEET === */
  .book-page {{
    width: var(--page-w);
    height: var(--page-h);
    background: var(--page-bg);
    box-shadow: var(--shadow);
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    padding: var(--pad-top) var(--pad-side) var(--pad-bottom);
  }}

  .book-page.is-cover {{
    background: var(--cover-bg);
    padding: 58px 56px 52px;
    justify-content: space-between;
    align-items: center;
    text-align: center;
  }}

  .page-header {{
    position: absolute;
    top: 28px;
    left: var(--pad-side);
    right: var(--pad-side);
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 9.8px;
    color: var(--ink-muted);
    letter-spacing: 0;
    pointer-events: none;
    border-bottom: 0.5px solid var(--rule);
    padding-bottom: 6px;
  }}
  .page-header .ph-book {{ font-weight: 500; }}
  .page-header .ph-ch {{ font-weight: 500; }}

  .page-body {{
    flex: 1 1 auto;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}

  .page-footer {{
    position: absolute;
    bottom: 26px;
    left: var(--pad-side);
    right: var(--pad-side);
    text-align: center;
    font-size: 11px;
    color: var(--ink-muted);
    pointer-events: none;
  }}

  /* === FRONT COVER (EXACT REPLICA OF ORIGINAL) === */
  .cover-authors {{
    font-size: 21px;
    font-weight: 700;
    color: #161614;
    letter-spacing: 0;
    line-height: 1.4;
    margin-top: 6px;
  }}
  html[data-theme="dark"] .cover-authors,
  html[data-theme="dark"] .cover-title,
  html[data-theme="dark"] .cover-subtitle {{ color: var(--ink); }}

  .cover-title {{
    font-size: 74px;
    font-weight: 700;
    line-height: 1.18;
    color: #111110;
    margin: 22px 0 8px;
  }}
  .cover-art-wrap {{
    flex: 1 1 auto;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    padding: 8px 0;
  }}
  .cover-art {{
    width: 96%;
    max-width: 530px;
    height: auto;
    display: block;
    mix-blend-mode: multiply;
  }}
  html[data-theme="dark"] .cover-art {{
    mix-blend-mode: normal;
    border-radius: 14px;
    filter: brightness(0.95);
    background: #fbfbf3;
    padding: 12px;
  }}
  .cover-subtitle {{
    font-size: 21.5px;
    font-weight: 700;
    color: #171715;
    line-height: 1.4;
    margin-bottom: 6px;
  }}
  .cover-translator {{
    font-size: 13.5px;
    font-weight: 500;
    color: #3a3834;
    line-height: 1.5;
    margin-top: 8px;
  }}
  html[data-theme="dark"] .cover-translator {{ color: var(--ink-muted); }}
  .tp-translator {{
    font-size: 14px;
    font-weight: 500;
    line-height: 1.8;
    color: var(--ink-muted);
    margin-top: 56px;
  }}
  .tp-translator strong {{ color: var(--ink); font-weight: 700; }}

  /* === FRONT MATTER SPECIAL PAGES === */
  .title-page-inner {{
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    padding-top: 56px;
    text-align: center;
  }}
  .tp-title {{
    font-size: 40px;
    font-weight: 700;
    line-height: 1.28;
    margin: 0 0 112px;
  }}
  .tp-subtitle {{
    font-size: 21px;
    font-weight: 500;
    line-height: 1.5;
    margin: 0 0 118px;
    color: var(--ink);
  }}
  .tp-authors {{
    font-size: 22px;
    font-weight: 500;
    line-height: 1.65;
  }}

  .logo-page-inner {{
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    padding-top: 50px;
  }}
  .publisher-logo {{
    width: 118px;
    height: auto;
    mix-blend-mode: multiply;
  }}
  html[data-theme="dark"] .publisher-logo {{
    filter: invert(0.9);
    mix-blend-mode: screen;
  }}

  .copyright-inner {{
    padding-top: 24px;
    font-size: 11.5px;
    line-height: 1.95;
    color: var(--ink);
    text-align: right;
  }}
  .copyright-inner .cr-title {{
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 6px;
  }}
  .copyright-inner .cr-block {{
    margin-bottom: 18px;
  }}

  .dedication-inner {{
    height: 100%;
    display: flex;
    align-items: flex-start;
    justify-content: center;
    padding-top: 54px;
    text-align: center;
    font-size: 15.5px;
    line-height: 2;
  }}

  /* === PART OPENER PAGE === */
  .part-inner {{
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
    padding-top: 64px;
    text-align: center;
  }}
  .part-kicker {{
    font-size: 22px;
    font-weight: 500;
    color: var(--ink);
    margin-bottom: 28px;
    letter-spacing: 0.01em;
  }}
  .part-title {{
    font-size: 31px;
    font-weight: 700;
    line-height: 1.38;
    margin: 0 0 64px;
  }}
  .part-intro {{
    text-align: justify;
    font-size: 13.5px;
    line-height: 1.98;
    max-width: 100%;
  }}
  .part-intro p {{ margin: 0; }}

  /* === TABLE OF CONTENTS PAGE === */
  .toc-heading {{
    font-size: 27px;
    font-weight: 700;
    text-align: center;
    margin: 8px 0 32px;
  }}
  .toc-list {{
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .toc-row {{
    display: flex;
    align-items: baseline;
    gap: 8px;
    font-size: 12.2px;
    line-height: 1.78;
    cursor: pointer;
    padding: 1px 4px;
    border-radius: 4px;
  }}
  .toc-row:hover {{ background: rgba(128,128,128,0.08); }}
  .toc-part {{
    font-weight: 700;
    font-size: 12.6px;
    margin-top: 10px;
    color: var(--accent);
  }}
  .toc-chapter {{ padding-right: 16px; }}
  .toc-num {{ font-size: 11px; color: var(--ink-muted); white-space: nowrap; flex: 0 0 auto; }}
  .toc-label {{ flex: 0 1 auto; }}
  .toc-dots {{
    flex: 1 1 auto;
    border-bottom: 1px dotted var(--rule);
    transform: translateY(-3px);
    min-width: 16px;
  }}
  .toc-page {{
    flex: 0 0 auto;
    font-size: 11.5px;
    color: var(--ink-muted);
    min-width: 24px;
    text-align: left;
  }}

  /* === TYPOGRAPHY INSIDE BOOK PAGES === */
  .chapter-header {{
    text-align: center;
    margin-top: 4px;
    margin-bottom: 42px;
  }}
  .chapter-kicker {{
    font-size: 14px;
    font-weight: 500;
    color: var(--ink-muted);
    letter-spacing: 0.04em;
    margin-bottom: 14px;
  }}
  .chapter-title {{
    font-size: 29px;
    font-weight: 700;
    line-height: 1.32;
    margin: 0 0 12px;
  }}
  .chapter-subtitle {{
    font-size: 19px;
    font-weight: 500;
    line-height: 1.45;
    color: var(--ink);
    margin-top: 22px;
  }}

  .sec-h1 {{
    font-size: 27px;
    font-weight: 700;
    text-align: center;
    margin: 6px 0 36px;
    line-height: 1.32;
  }}
  .sec-h3 {{
    font-size: 18px;
    font-weight: 700;
    text-align: center;
    margin: 26px 0 14px;
    line-height: 1.42;
    color: var(--ink);
  }}
  .sec-h4 {{
    font-size: 13.8px;
    font-weight: 700;
    text-align: right;
    margin: 18px 0 9px;
    line-height: 1.5;
    color: var(--accent);
  }}

  .book-page p, .flow-section p {{
    font-size: var(--body-size);
    font-weight: 500;
    line-height: var(--body-lh);
    margin: 0 0 0.72em;
    text-align: justify;
    text-justify: inter-word;
    text-indent: 0;
    overflow-wrap: break-word;
    word-wrap: break-word;
  }}

  /* Keep praise quotes crisp and airy */
  .book-quote {{
    margin: 0 0 18px;
    padding: 0;
    border: none;
  }}
  .book-quote p.praise-body {{
    font-size: 12.1px;
    line-height: 1.88;
    margin: 0 0 5px;
    text-align: justify;
  }}
  .book-quote .praise-author {{
    font-size: 11.4px;
    line-height: 1.7;
    text-align: left;
    color: var(--ink-muted);
    margin-bottom: 4px;
  }}
  .book-quote .praise-author strong {{ color: var(--ink); font-weight: 700; }}

  .book-list {{
    margin: 4px 0 12px;
    padding: 0 22px 0 0;
  }}
  .book-list li {{
    font-size: var(--body-size);
    font-weight: 500;
    line-height: var(--body-lh);
    margin-bottom: 6px;
    text-align: justify;
  }}

  /* Inline English & BiDi Safety */
  .en {{
    font-family: Georgia, 'Times New Roman', serif;
    direction: ltr;
    unicode-bidi: isolate;
    font-size: 0.88em;
    font-weight: 400;
    padding-inline: 0.08em;
    letter-spacing: 0.005em;
  }}
  .en.italic {{ font-style: italic; }}
  .en-join {{ white-space: nowrap; }}

  strong {{ font-weight: 700; }}

  /* Superscript endnote anchors */
  sup.fn {{
    font-size: 0.68em;
    vertical-align: super;
    line-height: 0;
    margin-inline: 1px 0;
    unicode-bidi: isolate;
  }}
  sup.fn a {{
    color: var(--link);
    text-decoration: none;
    font-weight: 700;
  }}
  sup.fn a:hover {{ text-decoration: underline; }}

  /* === FIGURES === */
  .book-figure {{
    margin: 18px 0 20px;
    padding: 12px 10px 8px;
    text-align: center;
    break-inside: avoid;
  }}
  .book-figure .fig-title {{
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 6px;
    color: var(--ink);
  }}
  html[data-theme="dark"] .book-figure svg rect[fill="#a6a6a6"] {{ fill: #6c6c6c; }}
  html[data-theme="dark"] .book-figure svg path[fill="#d3d3d3"] {{ fill: #9b9b9b; }}

  /* === ENDNOTES === */
  .endnotes-intro {{
    font-size: 11.8px;
    line-height: 1.82;
    color: var(--ink-muted);
    text-align: justify;
    margin-bottom: 18px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--rule);
  }}
  .endnote-item {{
    font-family: Georgia, 'Times New Roman', serif;
    font-size: 10.1px;
    line-height: 1.56;
    text-align: left;
    direction: ltr;
    margin-bottom: 9px;
    padding-left: 30px;
    text-indent: -30px;
    overflow-wrap: anywhere;
    word-break: break-word;
    color: var(--ink);
    border-radius: 4px;
    transition: background 0.6s ease;
  }}
  .endnote-num {{
    color: var(--link);
    text-decoration: none;
    font-weight: 700;
    margin-right: 4px;
  }}
  .endnote-body a {{
    color: var(--link);
    text-decoration: none;
  }}
  .endnote-body a:hover {{ text-decoration: underline; }}
  .endnote-item.highlight, .fn-highlight {{
    background: rgba(255, 224, 102, 0.45) !important;
  }}
  .endnotes-end-rule {{
    margin-top: 22px;
    text-align: center;
  }}
  .endnotes-end-rule img {{
    width: 100%;
    height: 2px;
    object-fit: cover;
    display: block;
    opacity: 0.7;
  }}

  /* === BACK COVER === */
  .back-cover-inner {{
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    text-align: right;
    padding: 8px 6px 0;
  }}
  .bc-kicker {{
    font-size: 12.5px;
    font-weight: 700;
    color: var(--accent);
    border-bottom: 1.5px solid var(--rule);
    padding-bottom: 8px;
    margin-bottom: 16px;
    text-align: center;
  }}
  .bc-headline {{
    font-size: 26px;
    font-weight: 700;
    line-height: 1.35;
    text-align: center;
    margin: 0 0 18px;
    color: var(--ink);
  }}
  .bc-blurb p {{
    font-size: 12.8px;
    line-height: 1.92;
    margin: 0 0 9px;
    text-align: justify;
  }}
  .bc-quotes {{
    margin-top: 14px;
    padding-top: 13px;
    border-top: 1px solid var(--rule);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .bc-quote {{
    font-size: 12px;
    line-height: 1.85;
    text-align: justify;
  }}
  .bc-quote-by {{
    font-size: 11px;
    color: var(--ink-muted);
    margin-top: 3px;
    text-align: left;
  }}
  .bc-bottom {{
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    padding-top: 14px;
    border-top: 1px solid var(--rule);
    gap: 16px;
    margin-top: 10px;
  }}
  .bc-brand {{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
    text-align: right;
  }}
  .bc-logo {{ width: 68px; height: auto; mix-blend-mode: multiply; }}
  html[data-theme="dark"] .bc-logo {{ filter: invert(0.9); mix-blend-mode: screen; }}
  .bc-meta {{ font-size: 10.5px; color: var(--ink-muted); line-height: 1.65; }}
  .bc-barcode {{ border: 1px solid #d7d2c8; padding: 4px; background: #fff; border-radius: 3px; }}

  /* === CONTINUOUS WEB MODE === */
  html[data-mode="scroll"] .book-stage {{
    padding: 72px 16px 60px;
    gap: 20px;
  }}
  html[data-mode="scroll"] .book-page {{
    height: auto !important;
    min-height: 360px;
    width: min(720px, 100%);
    overflow: visible;
  }}
  html[data-mode="scroll"] .book-page.is-cover {{
    min-height: min(880px, 130vw);
  }}
  html[data-mode="scroll"] .page-header,
  html[data-mode="scroll"] .page-footer {{
    display: none;
  }}

  /* Raw hidden source container used during pagination */
  #source-content {{ display: none; }}

  /* === RESPONSIVE SCALING FOR NARROW VIEWPORTS === */
  @media (max-width: 720px) {{
    html[data-mode="book"] .book-page {{
      width: 100%;
      height: auto;
      min-height: 520px;
      padding: 48px 24px 52px;
    }}
    .cover-title {{ font-size: 52px; }}
    .toolbar {{
      width: calc(100% - 16px);
      overflow-x: auto;
      justify-content: flex-start;
      padding: 5px 8px;
    }}
  }}

  /* === PRINT / PDF OUTPUT === */
  @page {{
    size: 8.5in 11in;
    margin: 0;
  }}
  @media print {{
    html, body {{
      background: #fffefa !important;
      margin: 0 !important;
      padding: 0 !important;
    }}
    .toolbar, .drawer, .drawer-backdrop {{ display: none !important; }}
    .book-stage {{
      display: block !important;
      padding: 0 !important;
      margin: 0 !important;
      gap: 0 !important;
    }}
    .book-page {{
      width: 680px !important;
      height: 880px !important;
      zoom: 1.2;
      box-shadow: none !important;
      margin: 0 !important;
      page-break-after: always;
      break-after: page;
      padding: var(--pad-top) var(--pad-side) var(--pad-bottom) !important;
    }}
    .book-page.is-cover {{
      padding: 58px 56px 52px !important;
    }}
    .book-page:last-child {{
      page-break-after: auto;
      break-after: auto;
    }}
  }}
</style>
</head>
<body>

<nav class="toolbar" aria-label="نوار ابزار مطالعه">
  <button id="btn-toc" title="باز کردن فهرست مطالب">فهرست</button>
  <span class="tb-sep"></span>
  <button id="btn-mode-book" class="active">صفحه‌به‌صفحه</button>
  <button id="btn-mode-scroll">پیوسته</button>
  <span class="tb-sep"></span>
  <button id="btn-font-dec" title="کوچک‌تر کردن قلم">آ−</button>
  <button id="btn-font-inc" title="بزرگ‌تر کردن قلم">آ+</button>
  <span class="tb-sep"></span>
  <button id="btn-theme-paper" class="active" title="تم کاغذ کتاب">کاغذ</button>
  <button id="btn-theme-white" title="تم روشن">سفید</button>
  <button id="btn-theme-dark" title="تم شب">شب</button>
  <span class="tb-sep"></span>
  <button id="btn-print" title="چاپ یا ذخیره PDF">چاپ / <span class="en" style="font-size:10px;padding:0;">PDF</span></button>
  <span class="tb-pos" id="tb-stats">در حال صفحه‌بندی…</span>
</nav>

<div class="drawer-backdrop" id="drawer-backdrop"></div>
<aside class="drawer" id="toc-drawer" aria-label="فهرست مطالب">
  <div class="drawer-head">
    <strong>شغل‌های به‌هم‌ریخته</strong>
    <button class="drawer-close" id="drawer-close" aria-label="بستن">×</button>
  </div>
  <div class="drawer-body">
    {"".join(drawer_items)}
  </div>
</aside>

<!-- HIDDEN RAW BOOK CONTENT (paginated cleanly into .book-page elements on load) -->
<div id="source-content">
  <!-- COVER -->
  <section class="fixed-page is-cover" id="page-cover" data-title="جلد" data-kind="cover">
    <div class="cover-authors">لوئیس گاریکانو، جین لی، یانهوی وو</div>
    <h1 class="cover-title">شغل‌های<br>به‌هم‌ریخته</h1>
    <div class="cover-art-wrap">
      <img class="cover-art" src="assets/cover_sphere_clean.png" alt="طرح روی جلد کتاب شغل‌های به‌هم‌ریخته">
    </div>
    <div class="cover-subtitle">کارهایی که هوش مصنوعی به آن‌ها نمی‌رسد</div>
    <div class="cover-translator">ترجمه: <strong>احسان شهبازی</strong></div>
  </section>

  <!-- PRAISE (pp. 2-3) -->
  {sections_html[0]}

  <!-- HALF TITLE (p. 4) -->
  <section class="fixed-page" id="page-half-title" data-title="نیم‌عنوان" data-kind="front-blank">
    <div class="title-page-inner">
      <div class="tp-title">شغل‌های<br>به‌هم‌ریخته</div>
      <div class="tp-subtitle">کارهایی که هوش مصنوعی به آن‌ها نمی‌رسد</div>
      <div class="tp-authors">لوئیس گاریکانو<br>جین لی<br>و یانهوی وو</div>
      <div class="tp-translator">ترجمه: <strong>احسان شهبازی</strong><br>دانشجوی علم داده بهشتی</div>
    </div>
  </section>

  <!-- COPYRIGHT (p. 5) -->
  <section class="fixed-page" id="page-copyright" data-title="شناسنامه" data-kind="front-blank">
    <div class="copyright-inner">
      <div class="cr-title">شغل‌های به‌هم‌ریخته: کارهایی که هوش مصنوعی به آن‌ها نمی‌رسد</div>
      <div class="cr-block">
        عنوان اصلی: <span class="en italic">Messy Jobs: The Work That AI Cannot Reach</span><br>
        حق نشر © ۲۰۲۶ لوئیس گاریکانو، جین لی، یانهوی وو (<span class="en">Luis Garicano, Jin Li, Yanhui Wu</span>)
      </div>
      <div class="cr-block">
        تمامی حقوق محفوظ است. هیچ بخشی از این کتاب نباید بدون اجازه کتبی نویسندگان به هیچ شکلی بازتولید یا استفاده شود، مگر در موارد نقل‌قول کوتاه در مقالات، نقدها و نشریات دانشگاهی. از احترام شما به حقوق مالکیت فکری نویسندگان و ناشران سپاسگزاریم.
      </div>
      <div class="cr-block">
        ناشر نسخه اصلی: انتشارات آپ‌ریور پرس (<span class="en">Upriver Press</span>)<br>
        <span class="en">P.O. Box 51455, Colorado Springs, CO 80949</span><br>
        <span class="en">upriverpress.com</span>
      </div>
      <div class="cr-block">
        شابک نسخه چاپی (<span class="en">ISBN Print</span>): <span class="en">9798995221906</span><br>
        شابک نسخه دیجیتال (<span class="en">ISBN Ebook</span>): <span class="en">9798995221913</span>
      </div>
      <div class="cr-block">
        طراحی جلد نسخه اصلی: جیمز کلارک (<span class="en">James Clarke — jclarke.net</span>)
      </div>
      <div class="cr-block" style="margin-top:34px; padding-top:16px; border-top:1px solid var(--rule); color:var(--ink-muted);">
        <strong style="color:var(--ink);">ترجمه فارسی: احسان شهبازی</strong> — دانشجوی علم داده بهشتی<br>
        نسخه فارسی با طراحی منطبق بر کتاب اصلی، حروف‌چینی با قلم «لحظه» (<span class="en">Lahzeh</span>).<br>
        در این ترجمه، اصطلاحات تخصصی دنیای فناوری و کسب‌وکار برای حفظ روانی و دقت معنایی، در صورت نیاز با همان معادل رایج انگلیسی حفظ شده‌اند.
      </div>
    </div>
  </section>

  <!-- FULL TITLE (p. 6) -->
  <section class="fixed-page" id="page-full-title" data-title="صفحه عنوان" data-kind="front-blank">
    <div class="title-page-inner">
      <div class="tp-title">شغل‌های<br>به‌هم‌ریخته</div>
      <div class="tp-subtitle">کارهایی که هوش مصنوعی به آن‌ها نمی‌رسد</div>
      <div class="tp-authors">لوئیس گاریکانو<br>جین لی<br>و یانهوی وو</div>
      <div class="tp-translator">ترجمه: <strong>احسان شهبازی</strong><br>دانشجوی علم داده بهشتی</div>
    </div>
  </section>

  <!-- PUBLISHER LOGO (p. 7) -->
  <section class="fixed-page" id="page-logo" data-title="نشان ناشر" data-kind="front-blank">
    <div class="logo-page-inner">
      <img class="publisher-logo" src="assets/page_007_img_1.jpeg" alt="Upriver Press">
    </div>
  </section>

  <!-- DEDICATION (p. 8) -->
  <section class="fixed-page" id="page-dedication" data-title="تقدیم‌نامه" data-kind="front-blank">
    <div class="dedication-inner">
      <div>تقدیم به فرزندانمان و همه کسانی که زندگی کاری خود را<br>در این دنیای تازه آغاز می‌کنند.<br>دغدغه ما درباره آینده آن‌ها انگیزه نوشتن این کتاب بود.</div>
    </div>
  </section>

  <!-- TABLE OF CONTENTS -->
  <section class="fixed-page" id="sec-toc" data-title="فهرست مطالب" data-kind="front-blank">
    <h1 class="toc-heading">فهرست مطالب</h1>
    <div class="toc-list" id="toc-list">
      {"".join(toc_html_items)}
    </div>
  </section>

  <!-- BODY: PREFACE .. ENDNOTES -->
  {"".join(sections_html[1:])}

  <!-- BACK COVER -->
  <section class="fixed-page is-cover" id="page-back-cover" data-title="پشت جلد" data-kind="cover">
    <div class="back-cover-inner">
      <div>
        <div class="bc-kicker">اقتصاد · هوش مصنوعی · آینده کار</div>
        <h2 class="bc-headline">وقتی شناخت ارزان می‌شود،<br>چه چیزی هنوز ارزشمند می‌ماند؟</h2>
        <div class="bc-blurb">
          <p>تیترهای آخرالزمانی هشدار می‌دهند که هوش مصنوعی به‌زودی بیشتر مشاغل دفتری را می‌بلعد. اما کسانی که چنین پیش‌بینی‌هایی می‌کنند معمولاً درک درستی از این ندارند که کارمندان، مدیران و متخصصان در طول روز واقعاً چه&nbsp;می‌کنند.</p>
          <p>در کتاب <strong>شغل‌های به‌هم‌ریخته</strong>، سه اقتصاددان برجسته سازمانی—لوئیس گاریکانو، جین لی و یانهوی وو—نشان می‌دهند که سرنوشت هر شغل به جایگاه آن روی «طیف به‌هم‌ریختگی» بستگی دارد. در یک سر طیف، کارهای تمیز و تک‌وظیفه‌ای قرار دارند که به‌سادگی خودکار می‌شوند. در سر دیگر، بسته‌های پیچیده از وظایف به‌هم‌پیوسته و شبکه‌های پر از سیاست، تعارض، اعتماد و مسئولیت‌پذیری انسانی ایستاده‌اند.</p>
          <p>این کتاب نه فناوری‌ستایی آرمان‌شهری است و نه هراس آخرالزمانی؛ بلکه با تکیه بر منطق روشن اقتصادی و مثال‌های زنده از کسب‌وکارهای امروز توضیح می‌دهد کدام شغل‌ها دوام می‌آورند، کدام‌ها بازترکیب می‌شوند، و سازمان‌ها و افراد چطور باید خودشان را برای عصر ترکیب انسان و هوش مصنوعی بازطراحی کنند.</p>
        </div>
        <div class="bc-quotes">
          <div class="bc-quote">
            «کاربردی درخشان از نظریه قیمت… وقتی هوش ارزان شود، قضاوت، هماهنگی، اعتماد و مسئولیت‌پذیری ارزشمندتر&nbsp;می‌شوند.»
            <div class="bc-quote-by">— <strong>بنگت هولمستروم</strong>، برنده جایزه نوبل اقتصاد و استاد <span class="en">MIT</span></div>
          </div>
          <div class="bc-quote">
            «هوش مصنوعی قرار نیست به بیکاری گسترده منجر شود و این بهترین کتابی است که توضیح می‌دهد&nbsp;چرا.»
            <div class="bc-quote-by">— <strong>تایلر کوئن</strong>، استاد اقتصاد دانشگاه جورج میسون</div>
          </div>
        </div>
      </div>
      <div class="bc-bottom">
        <div class="bc-brand">
          <img class="bc-logo" src="assets/page_007_img_1.jpeg" alt="Upriver Press">
          <div class="bc-meta">
            نویسندگان: لوئیس گاریکانو · جین لی · یانهوی وو<br>
            ترجمه: <strong>احسان شهبازی</strong> (دانشجوی علم داده بهشتی)<br>
            <span class="en">upriverpress.com</span>
          </div>
        </div>
        <div class="bc-barcode">
          {barcode_svg}
        </div>
      </div>
    </div>
  </section>
</div>

<!-- RENDERED BOOK CONTAINER -->
<main class="book-stage" id="book-stage" aria-live="polite"></main>

<script>
(() => {{
  const FA_DIGITS = ['۰','۱','۲','۳','۴','۵','۶','۷','۸','۹'];
  const toFa = (n) => String(n).replace(/\\d/g, d => FA_DIGITS[+d]);

  const stage = document.getElementById('book-stage');
  const source = document.getElementById('source-content');
  const tbStats = document.getElementById('tb-stats');
  const htmlEl = document.documentElement;

  let currentMode = 'book';
  let currentFontSize = 13;

  function makePage({{ id, isCover, kind, headerTitle, showPageNum, pageNum }}) {{
    const page = document.createElement('article');
    page.className = 'book-page' + (isCover ? ' is-cover' : '');
    if (id) page.id = id;
    if (kind) page.dataset.kind = kind;

    if (headerTitle) {{
      const hd = document.createElement('div');
      hd.className = 'page-header';
      hd.innerHTML = `<span class="ph-ch">${{headerTitle}}</span><span class="ph-book">شغل‌های به‌هم‌ریخته</span>`;
      page.appendChild(hd);
    }}

    const body = document.createElement('div');
    body.className = 'page-body';
    page.appendChild(body);

    if (showPageNum) {{
      const ft = document.createElement('div');
      ft.className = 'page-footer';
      ft.textContent = toFa(pageNum);
      page.appendChild(ft);
    }}
    return {{ page, body }};
  }}

  function isHeading(el) {{
    return el.classList && (
      el.classList.contains('sec-h3') ||
      el.classList.contains('sec-h4') ||
      el.classList.contains('sec-h1') ||
      el.classList.contains('chapter-header')
    );
  }}

  function splitParagraphToFit(pEl, body, maxH) {{
    // Split a paragraph cleanly on Persian/English sentence boundaries (then word boundaries if needed)
    const html = pEl.innerHTML;
    // Try splitting by spaces outside HTML tags into tokens!
    const tokens = [];
    let cur = '';
    let inTag = false;
    let tagDepth = 0;
    for (let i = 0; i < html.length; i++) {{
      const ch = html[i];
      if (ch === '<') {{
        inTag = true;
        if (html[i+1] === '/') tagDepth = Math.max(0, tagDepth - 1);
        else if (!html.slice(i, i+4).startsWith('<br')) tagDepth++;
        cur += ch;
      }} else if (ch === '>') {{
        inTag = false;
        cur += ch;
      }} else if (ch === ' ' && !inTag && tagDepth === 0) {{
        if (cur) {{ tokens.push(cur); cur = ''; }}
      }} else {{
        cur += ch;
      }}
    }}
    if (cur) tokens.push(cur);
    if (tokens.length < 12) return null;

    const testP = pEl.cloneNode(false);
    testP.className = (testP.className ? testP.className + ' ' : '') + 'split-first';
    body.appendChild(testP);

    // Binary search largest prefix fitting inside maxH
    let lo = 1, hi = tokens.length - 1, best = 0;
    while (lo <= hi) {{
      const mid = (lo + hi) >> 1;
      testP.innerHTML = tokens.slice(0, mid).join(' ');
      if (body.scrollHeight <= maxH) {{
        best = mid;
        lo = mid + 1;
      }} else {{
        hi = mid - 1;
      }}
    }}

    // Avoid tiny 1-line orphan at start or end of split (at least ~2 full lines on each side)
    if (best < 20 || tokens.length - best < 16) {{
      body.removeChild(testP);
      return null;
    }}

    // Prefer snapping backward slightly to a sentence end within 14 tokens if close
    let snap = best;
    for (let k = best; k >= Math.max(20, best - 14); k--) {{
      const plain = tokens[k-1].replace(/<[^>]+>/g, '');
      if (/[.؟!؛»]$/.test(plain)) {{
        snap = k;
        break;
      }}
    }}

    testP.innerHTML = tokens.slice(0, snap).join(' ');
    if (body.scrollHeight > maxH) {{
      testP.innerHTML = tokens.slice(0, best).join(' ');
      snap = best;
    }}
    // Only justify the trailing line of a split fragment when breaking mid-sentence near the margin edge!
    if (snap === best) {{
      testP.style.textAlignLast = 'justify';
    }} else {{
      testP.style.textAlignLast = 'right';
    }}

    const restP = pEl.cloneNode(false);
    restP.innerHTML = tokens.slice(snap).join(' ');
    restP.className = (restP.className ? restP.className + ' ' : '') + 'split-cont';
    return restP;
  }}

  function buildBook() {{
    const scrollRatio = document.documentElement.scrollHeight > 0
      ? window.scrollY / document.documentElement.scrollHeight : 0;

    stage.innerHTML = '';
    const sections = Array.from(source.children);

    if (currentMode === 'scroll') {{
      sections.forEach(sec => {{
        const p = document.createElement('article');
        const isCover = sec.classList.contains('is-cover');
        p.className = 'book-page' + (isCover ? ' is-cover' : '');
        p.id = sec.id;
        p.innerHTML = sec.innerHTML;
        stage.appendChild(p);
      }});
      tbStats.textContent = 'نمای پیوسته';
      bindLinks();
      return;
    }}

    const sectionPageMap = {{}};
    let globalPageNum = 0;
    let bodyPageNum = 0;
    let startedBodyNum = false;

    for (const sec of sections) {{
      const kind = sec.dataset.kind || '';
      const title = sec.dataset.title || '';
      const isCover = sec.classList.contains('is-cover');
      const isFixed = sec.classList.contains('fixed-page');

      if (kind === 'front' && sec.id === 'sec-preface') startedBodyNum = true;

      if (isFixed) {{
        globalPageNum++;
        if (startedBodyNum && !isCover) bodyPageNum++;
        const {{ page, body }} = makePage({{
          id: sec.id,
          isCover,
          kind,
          headerTitle: '',
          showPageNum: startedBodyNum && !isCover && kind !== 'part',
          pageNum: bodyPageNum,
        }});
        body.innerHTML = sec.innerHTML;
        if (isCover) {{
          page.innerHTML = sec.innerHTML;
        }}
        stage.appendChild(page);
        sectionPageMap[sec.id] = startedBodyNum ? bodyPageNum : globalPageNum;
        continue;
      }}

      // Flow section (praise, preface, chapters, ack, authors, endnotes)
      const isEndnotes = sec.classList.contains('endnotes-section');
      const isPraise = sec.classList.contains('praise-section');
      const showHeader = !isPraise && kind !== 'front';

      // Collect flowable child items (unwrap .endnotes-list into individual .endnote-item nodes!)
      const rawChildren = [];
      for (const ch of Array.from(sec.children)) {{
        if (ch.classList.contains('endnotes-list')) {{
          for (const item of Array.from(ch.children)) rawChildren.push(item.cloneNode(true));
        }} else if (ch.classList.contains('book-list')) {{
          for (const li of Array.from(ch.children)) {{
            const ulWrap = document.createElement('ul');
            ulWrap.className = 'book-list';
            ulWrap.appendChild(li.cloneNode(true));
            rawChildren.push(ulWrap);
          }}
        }} else {{
          rawChildren.push(ch.cloneNode(true));
        }}
      }}

      let isFirstSecPage = true;
      let curPageObj = null;
      let maxH = 0;

      function openNextPage() {{
        globalPageNum++;
        if (startedBodyNum) bodyPageNum++;
        const showH = showHeader && !isFirstSecPage;
        curPageObj = makePage({{
          id: isFirstSecPage ? sec.id : '',
          isCover: false,
          kind,
          headerTitle: showH ? title : '',
          showPageNum: startedBodyNum,
          pageNum: bodyPageNum,
        }});
        stage.appendChild(curPageObj.page);
        maxH = curPageObj.body.clientHeight;
        if (!maxH || maxH < 100) {{
          // fallback if hidden/mobile
          maxH = 750;
        }}
        if (isFirstSecPage) {{
          sectionPageMap[sec.id] = startedBodyNum ? bodyPageNum : globalPageNum;
          isFirstSecPage = false;
        }}
      }}

      openNextPage();
      let queue = rawChildren.slice();

      while (queue.length > 0) {{
        const node = queue.shift();
        curPageObj.body.appendChild(node);

        const overflows = curPageObj.body.scrollHeight > maxH + 1;
        if (!overflows) {{
          // Avoid orphaned heading (including heading -> subheading -> paragraph chains!)
          if (isHeading(node) && queue.length > 0 && curPageObj.body.children.length > 1) {{
            let look = [];
            let extraH = 0;
            for (let li = 0; li < Math.min(2, queue.length); li++) {{
              const cand = queue[li];
              if (isHeading(cand)) {{
                curPageObj.body.appendChild(cand);
                look.push(cand);
              }} else {{
                curPageObj.body.appendChild(cand);
                const overNow = curPageObj.body.scrollHeight > maxH + 1;
                look.push(cand);
                if (overNow) extraH = 9999;
                break;
              }}
            }}
            const overChain = curPageObj.body.scrollHeight > maxH + 1;
            const prevNode = look[look.length - 1];
            const remSpace = maxH - (node.offsetTop + node.offsetHeight);
            for (let li = look.length - 1; li >= 0; li--) curPageObj.body.removeChild(look[li]);
            if (overChain && (extraH > 0 || remSpace < 165) && (prevNode.tagName !== 'P' || remSpace < 165)) {{
              curPageObj.body.removeChild(node);
              openNextPage();
              curPageObj.body.appendChild(node);
            }}
          }}
          continue;
        }}

        // Overflowed! Remove node and decide split vs move to next page
        curPageObj.body.removeChild(node);
        const pageEmpty = curPageObj.body.children.length === 0;

        if (!isEndnotes && node.tagName === 'P' && !node.classList.contains('praise-body')) {{
          const rest = splitParagraphToFit(node, curPageObj.body, maxH + 1);
          if (rest) {{
            openNextPage();
            queue.unshift(rest);
            continue;
          }}
        }}

        if (pageEmpty) {{
          // Force place even if oversized to prevent infinite loop
          curPageObj.body.appendChild(node);
          if (queue.length > 0) openNextPage();
          continue;
        }}

        // Move overflowing node cleanly to the next page
        openNextPage();
        queue.unshift(node);
      }}
    }}

    // Fill live page numbers inside the printed Table of Contents
    const tocRows = stage.querySelectorAll('#toc-list .toc-row');
    tocRows.forEach(row => {{
      const target = row.dataset.target;
      const pnum = sectionPageMap[target];
      const pEl = row.querySelector('.toc-page');
      if (pEl && pnum) {{
        pEl.textContent = toFa(pnum);
      }}
      row.addEventListener('click', () => jumpTo(target));
    }});

    tbStats.textContent = `${{toFa(globalPageNum)}} صفحه`;
    window.__BOOK_PAGE_COUNT__ = globalPageNum;
    window.__SECTION_PAGES__ = sectionPageMap;
    bindLinks();

    if (scrollRatio > 0.01) {{
      window.scrollTo(0, scrollRatio * document.documentElement.scrollHeight);
    }}
  }}

  function jumpTo(id) {{
    const el = stage.querySelector('#' + CSS.escape(id)) || document.getElementById(id);
    if (!el) return;
    el.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    if (el.classList.contains('endnote-item') || el.tagName === 'A') {{
      el.classList.add('fn-highlight');
      setTimeout(() => el.classList.remove('fn-highlight'), 2200);
    }}
  }}

  function bindLinks() {{
    stage.querySelectorAll('sup.fn a, a.endnote-num').forEach(a => {{
      a.addEventListener('click', (e) => {{
        const href = a.getAttribute('href');
        if (href && href.startsWith('#')) {{
          e.preventDefault();
          const targetId = href.slice(1);
          jumpTo(targetId);
        }}
      }});
    }});
  }}

  // Drawer controls
  const drawer = document.getElementById('toc-drawer');
  const backdrop = document.getElementById('drawer-backdrop');
  const toggleDrawer = (open) => {{
    drawer.classList.toggle('open', open);
    backdrop.classList.toggle('open', open);
  }};
  document.getElementById('btn-toc').addEventListener('click', () => toggleDrawer(true));
  document.getElementById('drawer-close').addEventListener('click', () => toggleDrawer(false));
  backdrop.addEventListener('click', () => toggleDrawer(false));
  document.querySelectorAll('.drawer-link').forEach(btn => {{
    btn.addEventListener('click', () => {{
      toggleDrawer(false);
      jumpTo(btn.dataset.target);
    }});
  }});

  // Mode controls
  const bBook = document.getElementById('btn-mode-book');
  const bScroll = document.getElementById('btn-mode-scroll');
  bBook.addEventListener('click', () => {{
    currentMode = 'book';
    htmlEl.dataset.mode = 'book';
    bBook.classList.add('active');
    bScroll.classList.remove('active');
    buildBook();
  }});
  bScroll.addEventListener('click', () => {{
    currentMode = 'scroll';
    htmlEl.dataset.mode = 'scroll';
    bScroll.classList.add('active');
    bBook.classList.remove('active');
    buildBook();
  }});

  // Font size controls
  document.getElementById('btn-font-inc').addEventListener('click', () => {{
    if (currentFontSize >= 16) return;
    currentFontSize += 0.5;
    htmlEl.style.setProperty('--body-size', currentFontSize + 'px');
    buildBook();
  }});
  document.getElementById('btn-font-dec').addEventListener('click', () => {{
    if (currentFontSize <= 11) return;
    currentFontSize -= 0.5;
    htmlEl.style.setProperty('--body-size', currentFontSize + 'px');
    buildBook();
  }});

  // Theme controls
  const themes = ['paper', 'white', 'dark'];
  themes.forEach(t => {{
    document.getElementById('btn-theme-' + t).addEventListener('click', () => {{
      htmlEl.dataset.theme = t;
      themes.forEach(x => document.getElementById('btn-theme-' + x).classList.toggle('active', x === t));
    }});
  }});

  document.getElementById('btn-print').addEventListener('click', () => {{
    if (currentMode !== 'book') {{
      currentMode = 'book';
      htmlEl.dataset.mode = 'book';
      bBook.classList.add('active');
      bScroll.classList.remove('active');
      buildBook();
    }}
    setTimeout(() => window.print(), 120);
  }});

  // Wait strictly for embedded Lahzeh fonts before measuring pagination!
  Promise.resolve(document.fonts ? document.fonts.ready : null).then(() => {{
    requestAnimationFrame(() => {{
      buildBook();
      window.__BOOK_READY__ = true;
    }});
  }});
}})();
</script>
</body>
</html>
'''
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(doc_html, encoding="utf-8")
    print(f"Wrote {OUT_HTML} ({len(doc_html):,} bytes)")

if __name__ == "__main__":
    main()
