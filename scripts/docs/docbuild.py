"""通用文件產生器：Markdown → Word，版面量測自期中 A 文件（B 的格式）。

用法：python3 docbuild.py config.json out.docx [pages.json]
config.json：{"title": "...", "english": "...", "date": "中　華　民　國　...", "files": ["a.md", ...],
              "toc_levels": 3, "images": {"關鍵字": "圖片路徑"}}
"""
import json, os, re, sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

CFG = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
PAGES = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else []
KAI, TNR, MONO = "標楷體", "Times New Roman", "Consolas"
TEXT_W = 17.0  # cm

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2)
sec.top_margin, sec.bottom_margin = Cm(1.9), Cm(2)
sec.different_first_page_header_footer = True
st = doc.styles["Normal"]
st.font.name = KAI
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), KAI)


def set_font(run, size=12, bold=False, latin=KAI):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = latin
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), latin)
    rf.set(qn("w:eastAsia"), KAI)


def fmt(p, before=0, after=6, line=19, align=None, indent=0, first=0, keep=False):
    pf = p.paragraph_format
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    if line:
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(line)
    if align is not None:
        pf.alignment = align
    if indent:
        pf.left_indent = Cm(indent)
    if first:
        pf.first_line_indent = Cm(first)
    pf.keep_with_next = keep
    return p


LINK = re.compile(r"!?\[([^\]]*)\]\(([^)]*)\)")


WEB_LINK = re.compile(r"\[([^\]]*)\]\((https?://[^)]+)\)")


def clean(text):
    """連結只留文字；圖片連結另外處理。"""
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = LINK.sub(lambda m: m.group(1), text)
    return text


def add_hyperlink(p, url, text, size=12, bold=False):
    """網址連結做成可點的超連結（藍字底線）；repo 內的相對路徑仍只留文字。"""
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    r_id = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    run = p.add_run(text)
    set_font(run, size, bold, TNR)
    run.font.color.rgb = RGBColor(0x05, 0x63, 0xC1)
    run.font.underline = True
    h.append(run._r)
    p._p.append(h)


def add_inline(p, text, size=12, bold=False):
    parts = WEB_LINK.split(text)
    if len(parts) > 1:
        for k in range(0, len(parts), 3):
            if parts[k]:
                add_inline(p, parts[k], size, bold)
            if k + 2 < len(parts):
                add_hyperlink(p, parts[k + 2], parts[k + 1], size, bold)
        return
    text = clean(text)
    # **粗體** 與 `程式碼`
    for i, part in enumerate(re.split(r"(\*\*.+?\*\*|`[^`]+`)", text)):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            set_font(p.add_run(part[2:-2]), size, True)
        elif part.startswith("`") and part.endswith("`"):
            set_font(p.add_run(part[1:-1]), size, bold, TNR)
        else:
            lines = part.split("\n")
            for j, seg in enumerate(lines):
                if j:
                    p.add_run().add_break()
                if seg:
                    set_font(p.add_run(seg), size, bold)


def para(text="", size=12, bold=False, **kw):
    p = fmt(doc.add_paragraph(), **kw)
    if text:
        add_inline(p, text, size, bold)
    return p


def picture(path, width_cm=15.5, caption=None):
    if not os.path.exists(path):
        print("缺少圖片", path)
        return
    from PIL import Image
    w, h = Image.open(path).size
    width_cm = min(width_cm, TEXT_W)
    if h / w * width_cm > 22:  # 太高就縮
        width_cm = 22 * w / h
    p = fmt(doc.add_paragraph(), before=4, after=2, line=None, align=WD_ALIGN_PARAGRAPH.CENTER)
    p.add_run().add_picture(path, width=Cm(width_cm))
    if caption:
        para(caption, 10, align=WD_ALIGN_PARAGRAPH.CENTER, after=8, line=None)


# ---------- 封面 ----------
def cover():
    def c(text, size, bold=False, before=0, latin=KAI):
        p = fmt(doc.add_paragraph(), before=before, after=0, line=None, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_font(p.add_run(text), size, bold, latin)
    c("國　立　中　央　大　學", 30, before=80)
    c("National Central University", 14, before=8, latin=TNR)
    c("資　訊　管　理　所", 22, before=64)
    c("115 學年度資訊系統專案設計", 18, before=6)
    c(CFG["title"], 32, True, before=7)
    c(CFG["english"], 20, True, before=9, latin=TNR)
    fmt(doc.add_paragraph(), before=55, after=0, line=None)
    rows = [("題　　目：", "食序 FoodFlow 餐飲食材庫存與效期預警系統", None),
            ("指導教授：", "許智誠　　教授", None),
            ("組　　別：", "第 17 組", None),
            ("組　　員：", "黃予岑", "115423063"),
            ("", "謝文佳", "115423040"),
            ("", "田珈榕", "115423036"),
            ("", "郭明儒", "114423010")]
    t = doc.add_table(rows=len(rows), cols=3)
    t.autofit = False
    tp = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tp.append(lay)
    ind = OxmlElement("w:tblInd"); ind.set(qn("w:w"), str(int(0.68 / 2.54 * 1440))); ind.set(qn("w:type"), "dxa"); tp.append(ind)
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), (4.2, 2.45, 9.5)):
        gc.set(qn("w:w"), str(int(w / 2.54 * 1440)))
    for r, (lab, val, sid) in enumerate(rows):
        cells = t.rows[r].cells
        for cell, text, latin in ((cells[0], lab, KAI), (cells[1], val, KAI), (cells[2], sid or "", TNR)):
            p = fmt(cell.paragraphs[0], after=0, line=29.3)
            if text:
                set_font(p.add_run(text), 15, True, latin)
        if sid is None:
            a = cells[1].merge(cells[2])
            for extra in a.paragraphs[1:]:
                extra._element.getparent().remove(extra._element)
    c(CFG["date"], 16, True, before=79, latin=TNR)


# ---------- 讀 Markdown ----------
blocks = []  # (base_dir, lines)
for f in CFG["files"]:
    src = re.sub(r"<!--.*?-->", "", open(f, encoding="utf-8").read(), flags=re.S)
    # 只取某段（例如 C 只交第壹、貳章），並可把標題整體升級
    if CFG.get("start"):
        src = src[src.index(CFG["start"]):]
    if CFG.get("stop") and CFG["stop"] in src:
        src = src[:src.index(CFG["stop"])]
    if CFG.get("heading_shift"):
        k = CFG["heading_shift"]
        src = re.sub(r"^(#{2,6}) ", lambda m: "#" * (len(m.group(1)) - k) + " ", src, flags=re.M)
    blocks.append((os.path.dirname(os.path.abspath(f)), src.splitlines()))

TOC_LEVELS = CFG.get("toc_levels", 3)
heads = []
for _, lines in blocks:
    fence = False
    for l in lines:
        if l.startswith("```"):
            fence = not fence
        m = None if fence else re.match(r"^(#{1,4}) (.+)", l)
        if m and len(m.group(1)) <= TOC_LEVELS:
            heads.append((len(m.group(1)), clean(m.group(2).strip()).replace("**", "").replace("`", "")))

cover()
# ---------- 目錄 ----------
p = para("目錄", 20, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=12, line=None)
p.paragraph_format.page_break_before = True
for k, (lvl, text) in enumerate(heads):
    p = para("", indent=(0, 1.0, 2.4, 3.4)[lvl - 1], after=0, line=27 if lvl < 3 else 24)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(17), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    num = PAGES[k] if k < len(PAGES) else ""
    set_font(p.add_run(f"{text}\t{num}"), 12, lvl == 1)


# ---------- 表格 ----------
def table_rows(block):
    out = []
    for l in block:
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        out.append(cells)
    return out


def set_borders(tb):
    borders = OxmlElement("w:tblBorders")
    for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{e}"); b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "6"); b.set(qn("w:color"), "A6A6A6")
        borders.append(b)
    tb._tbl.tblPr.append(borders)


def add_table(rows_, base):
    n = max(len(r) for r in rows_)
    rows_ = [r + [""] * (n - len(r)) for r in rows_]
    tb = doc.add_table(rows=len(rows_), cols=n)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    tb.autofit = False
    set_borders(tb)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tb._tbl.tblPr.append(lay)
    plain = [[clean(c).replace("**", "").replace("`", "") for c in r] for r in rows_]
    if n == 2 and max(len(r[0]) for r in plain) <= 8:
        widths = [3.2, TEXT_W - 3.2]
    else:
        lens = []
        for c in range(n):
            avg = sum(len(r[c]) for r in plain[1:]) / max(1, len(plain) - 1)
            longest_word = max(len(r[c]) for r in plain) if max(len(r[c]) for r in plain) <= 10 else 0
            lens.append(max(avg, longest_word * 0.9, len(plain[0][c]) * 0.9) + 2)
        widths = [max(1.8, TEXT_W * L / sum(lens)) for L in lens]
        s = sum(widths)
        widths = [w * TEXT_W / s for w in widths]
    for gc, w in zip(tb._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w / 2.54 * 1440)))
    imgs = []
    for r, row in enumerate(rows_):
        trPr = tb.rows[r]._tr.get_or_add_trPr()
        if sum(len(x) for x in plain[r]) < 500:
            trPr.append(OxmlElement("w:cantSplit"))
        if r == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        for c, text in enumerate(row):
            for m in LINK.finditer(text):
                if m.group(2).lower().endswith((".png", ".jpg", ".jpeg")):
                    imgs.append((os.path.join(base, m.group(2)), m.group(1)))
            cell = tb.rows[r].cells[c]
            cell.width = Cm(widths[c])
            p = fmt(cell.paragraphs[0], before=2, after=2, line=18)
            if r == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_inline(p, text, 11 if n > 3 else 12, r == 0)
    if len(rows_) <= 8:
        for row in tb.rows[:-1]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
    fmt(doc.add_paragraph(), after=0, line=8)
    return imgs


# ---------- 本文 ----------
for base, lines in blocks:
    i = 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1; continue
        if l.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i]); i += 1
            i += 1
            for k, c in enumerate(code):
                p = fmt(doc.add_paragraph(), after=0 if k < len(code) - 1 else 8, line=15, indent=0.6)
                set_font(p.add_run(c or " "), 10, latin=MONO)
            continue
        m = re.match(r"^(#{1,4}) (.+)", l)
        if m:
            lvl, text = len(m.group(1)), m.group(2).strip()
            text = text.replace("`", "")
            if lvl == 1:
                p = para(text, 20, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=12, line=None, keep=True)
                p.paragraph_format.page_break_before = True
            elif lvl == 2:
                para(text, 16, True, before=10, after=6, line=None, keep=True)
            elif lvl == 3:
                para(text, 14, True, before=8, after=4, line=None, keep=True)
            else:
                para(text, 13, True, before=8, after=4, line=None, keep=True)
            i += 1; continue
        if l.lstrip().startswith("|"):
            block = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                block.append(lines[i]); i += 1
            for path, cap in add_table(table_rows(block), base):
                picture(path, 16, cap if cap != "實測截圖" else f"實測截圖：{os.path.basename(path)[:-4]}")
            continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", l.strip())
        if m:
            picture(os.path.join(base, m.group(2)), 15.5, None)
            i += 1; continue
        m = re.match(r"^(\s*)([-*]|\d+\.) (.*)", l)
        if m:
            depth = len(m.group(1)) // 2
            mark = "➢" if m.group(2) in "-*" else m.group(2)
            if depth:
                mark = "▪" if m.group(2) in "-*" else m.group(2)
            p = para("", indent=0.85 + 0.7 * depth, first=-0.6)
            add_inline(p, f"{mark}　{m.group(3).strip()}")
            i += 1; continue
        m = re.fullmatch(r"\*([^*].*[^*])\*", l.strip())
        if m:  # *圖說*
            para(m.group(1), 11, align=WD_ALIGN_PARAGRAPH.CENTER, after=10, line=None)
            i += 1; continue
        if l.startswith(">"):
            p = para("", indent=0.6)
            add_inline(p, l.lstrip("> ").strip())
            i += 1; continue
        text = l.strip()
        label = bool(re.fullmatch(r"\*\*.+?\*\*[：:]?", text)) or text.endswith("：")
        para(text, keep=label, before=4 if label else 0)
        for key, path in CFG.get("images", {}).items():
            if key in text:
                picture(path, 15.5)
        i += 1


# ---------- 頁尾 ----------
def field(p, code):
    r = p.add_run(); set_font(r, 12, latin=TNR)
    for tag, val in (("w:fldChar", "begin"), ("w:instrText", code), ("w:fldChar", "separate")):
        e = OxmlElement(tag)
        if tag == "w:fldChar":
            e.set(qn("w:fldCharType"), val)
        else:
            e.set(qn("xml:space"), "preserve"); e.text = val
        r._element.append(e)
    t_ = OxmlElement("w:t"); t_.text = "1"; r._element.append(t_)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r._element.append(e)


fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
set_font(fp.add_run("第 "), 12)
field(fp, " PAGE ")
set_font(fp.add_run(" 頁，共 "), 12)
field(fp, " NUMPAGES ")
set_font(fp.add_run(" 頁"), 12)

json.dump([t for _, t in heads], open(OUT + ".heads.json", "w", encoding="utf-8"), ensure_ascii=False)
doc.save(OUT)
print("saved", OUT, len(heads), "headings")
