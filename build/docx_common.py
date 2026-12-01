#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""DOCX 公共样式与构建helper：校园淘测试文档族共用。"""

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BRAND = "2E7D5B"
BRAND_LIGHT = "E8F3EC"
GREY_TEXT = "6B7280"
LINE = "D9DEE4"
ZEBRA = "F7F9FA"

FONT_CN = "宋体"
FONT_TITLE = "微软雅黑"


# ---------------------------------------------------------------- 基础工具
def _rgb(hex_color):
    return RGBColor.from_string(hex_color)


def set_run_font(run, size=10.5, bold=False, color=None, font=FONT_CN, italic=False):
    run.font.name = font
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = _rgb(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), font)
    rfonts.set(qn("w:ascii"), font)
    rfonts.set(qn("w:hAnsi"), font)
    return run


def shade_cell(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_margins(table, left=100, right=100, top=40, bottom=40):
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for tag, value in (("left", left), ("right", right), ("top", top), ("bottom", bottom)):
        node = OxmlElement("w:" + tag)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tbl_pr.append(mar)


def set_table_borders(table, color=LINE, size=4):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement("w:" + edge)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), str(size))
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)
        borders.append(node)
    tbl_pr.append(borders)


def fixed_layout(table):
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)


TBL_PR_ORDER = [
    "tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize",
    "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar",
    "tblLook", "tblCaption", "tblDescription",
]

TC_PR_ORDER = [
    "cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap", "tcMar",
    "textDirection", "tcFitText", "vAlign", "hideMark",
]


def _normalize(parent, order):
    """去掉重复子元素，并按 OOXML 规定顺序重排，否则 Word / LibreOffice 可能忽略属性。"""
    index = {name: i for i, name in enumerate(order)}
    seen = {}
    for child in list(parent):
        tag = child.tag.split("}")[-1]
        if tag in seen:
            parent.remove(child)
            continue
        seen[tag] = child
    ordered = sorted(seen.values(), key=lambda el: index.get(el.tag.split("}")[-1], 100))
    for el in ordered:
        parent.remove(el)
    for el in ordered:
        parent.append(el)


def finalize_table(table, widths):
    """设置表宽（dxa）+ 列宽，并修正 tblPr / tcPr 顺序。"""
    total = sum(w.twips for w in widths)
    tbl_pr = table._tbl.tblPr
    for tag in ("tblW",):
        existing = tbl_pr.find(qn("w:" + tag))
        if existing is not None:
            tbl_pr.remove(existing)
    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_w)

    for idx, width in enumerate(widths):
        table.columns[idx].width = width

    _normalize(tbl_pr, TBL_PR_ORDER)
    for row in table.rows:
        for cell in row.cells:
            _normalize(cell._tc.get_or_add_tcPr(), TC_PR_ORDER)


def row_no_split(row, header=False):
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    tr_pr.append(cant)
    if header:
        hdr = OxmlElement("w:tblHeader")
        tr_pr.append(hdr)


def paragraph_bottom_border(paragraph, color=BRAND, size=12):
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    p_pr.append(borders)


def add_field(paragraph, instr, size=9, color=GREY_TEXT):
    run = paragraph.add_run()
    set_run_font(run, size=size, color=color)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = " %s " % instr
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr_el)
    run._r.append(separate)
    run._r.append(text)
    run._r.append(end)


# ---------------------------------------------------------------- 文档骨架
def new_document(footer_text=""):
    doc = Document()

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.3)
    section.footer_distance = Cm(1.3)

    normal = doc.styles["Normal"]
    normal.font.name = FONT_CN
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT_CN)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(2)

    for level, size in ((1, 15), (2, 12.5), (3, 11)):
        style = doc.styles["Heading %d" % level]
        style.font.name = FONT_TITLE
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = _rgb("1F2329" if level > 1 else BRAND)
        rpr = style.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        rfonts.set(qn("w:eastAsia"), FONT_TITLE)
        style.paragraph_format.space_before = Pt(14 if level == 1 else 10)
        style.paragraph_format.space_after = Pt(6 if level == 1 else 4)
        style.paragraph_format.keep_with_next = True

    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(footer_text + "    第 ")
    set_run_font(run, size=9, color=GREY_TEXT)
    add_field(p, "PAGE")
    run = p.add_run(" 页 / 共 ")
    set_run_font(run, size=9, color=GREY_TEXT)
    add_field(p, "NUMPAGES")
    run = p.add_run(" 页")
    set_run_font(run, size=9, color=GREY_TEXT)

    return doc


def doc_title_block(doc, title, subtitle, meta_rows, revision_rows):
    """页首标题区 + 文档信息表 + 修订记录。"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    set_run_font(p.add_run(title), size=22, bold=True, color="1F2329", font=FONT_TITLE)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    set_run_font(p.add_run(subtitle), size=10.5, color=GREY_TEXT, font=FONT_TITLE)
    paragraph_bottom_border(p)

    table = doc.add_table(rows=0, cols=4)
    table.style = "Table Grid"
    set_table_borders(table)
    set_cell_margins(table)
    table.autofit = False
    widths = [Cm(2.6), Cm(5.9), Cm(2.6), Cm(4.7)]
    for row_data in meta_rows:
        row = table.add_row()
        row_no_split(row)
        for idx, value in enumerate(row_data):
            cell = row.cells[idx]
            cell.width = widths[idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(0)
            para.paragraph_format.line_spacing = 1.2
            if idx % 2 == 0:
                shade_cell(cell, "F4F6F5")
                set_run_font(para.add_run(value), size=9, bold=True, color="1F2329", font=FONT_TITLE)
            else:
                set_run_font(para.add_run(value), size=9, color="1F2329")

    finalize_table(table, widths)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    set_run_font(p.add_run("修订记录"), size=10, bold=True, color=BRAND, font=FONT_TITLE)

    revision = add_table(
        doc,
        ["版本", "日期", "修订内容", "编制人"],
        revision_rows,
        [Cm(1.7), Cm(2.8), Cm(8.4), Cm(2.9)],
        font_size=8.5,
    )
    finalize_table(revision, [Cm(1.7), Cm(2.8), Cm(8.4), Cm(2.9)])
    doc.add_paragraph()


def add_table(doc, headers, rows, widths, font_size=9, header_bg=BRAND, zebra=True,
              align_center_cols=(), bold_first_col=False, header_color="FFFFFF"):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_borders(table)
    set_cell_margins(table)
    table.autofit = False

    header = table.rows[0]
    row_no_split(header, header=True)
    for idx, text in enumerate(headers):
        cell = header.cells[idx]
        cell.width = widths[idx]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shade_cell(cell, header_bg)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.line_spacing = 1.1
        set_run_font(para.add_run(str(text)), size=font_size, bold=True, color=header_color, font=FONT_TITLE)

    for r_idx, row_data in enumerate(rows):
        row = table.add_row()
        row_no_split(row)
        for c_idx, value in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = widths[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if zebra and r_idx % 2 == 1:
                shade_cell(cell, ZEBRA)
            bold = bold_first_col and c_idx == 0
            lines = str(value).split("\n")
            for line_idx, line in enumerate(lines):
                para = cell.paragraphs[0] if line_idx == 0 else cell.add_paragraph()
                para.paragraph_format.space_after = Pt(0)
                para.paragraph_format.line_spacing = 1.15
                if c_idx in align_center_cols:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_run_font(para.add_run(line), size=font_size, bold=bold, color="1F2329")

    finalize_table(table, widths)
    return table


def h1(doc, text):
    p = doc.add_paragraph(style="Heading 1")
    set_run_font(p.add_run(text), size=15, bold=True, color=BRAND, font=FONT_TITLE)
    return p


def h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    set_run_font(p.add_run(text), size=12.5, bold=True, color="1F2329", font=FONT_TITLE)
    return p


def h3(doc, text):
    p = doc.add_paragraph(style="Heading 3")
    set_run_font(p.add_run(text), size=11, bold=True, color="1F2329", font=FONT_TITLE)
    return p


def para(doc, text, indent=True, size=10.5, bold=False, color="1F2329", space_after=4,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_spacing=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.first_line_indent = Pt(size * 2)
    set_run_font(p.add_run(text), size=size, bold=bold, color=color)
    return p


def bullet(doc, text, size=10.5):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.9)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    set_run_font(p.add_run(text), size=size, color="1F2329")
    return p


def kv_block(doc, items, size=10.5):
    """加粗小标题 + 正文的组合段落。"""
    for label, content in items:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.first_line_indent = Pt(0)
        set_run_font(p.add_run(label), size=size, bold=True, color="1F2329")
        set_run_font(p.add_run(content), size=size, color="1F2329")


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(text), size=9, bold=True, color=GREY_TEXT, font=FONT_TITLE)
    return p


def note(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(0.2)
    set_run_font(p.add_run(text), size=8.5, color=GREY_TEXT, italic=True)
    return p


def page_break(doc):
    doc.add_page_break()
