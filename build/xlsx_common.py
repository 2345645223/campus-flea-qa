# -*- coding: utf-8 -*-
"""XLSX 公共样式 helper。"""

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BRAND = "2E7D5B"
BRAND_DARK = "1F5F46"
BRAND_LIGHT = "E8F3EC"
GREY = "6B7280"
LINE = "D9DEE4"
ZEBRA = "F7F9FA"
RED = "C0392B"
RED_LIGHT = "FBE9E7"
AMBER = "B7791F"
AMBER_LIGHT = "FDF3DC"
GREEN_DARK = "1E7B4D"
GREEN_LIGHT = "E6F4EA"
GREY_LIGHT = "EEF0F2"

THIN = Side(style="thin", color=LINE)
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

FONT_CN = "微软雅黑"


def fill(hex_color):
    return PatternFill("solid", fgColor=hex_color)


def title_row(ws, row, ncols, text, size=16, height=34):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = Font(name=FONT_CN, size=size, bold=True, color="1F2329")
    cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row].height = height


def subtitle_row(ws, row, ncols, text, height=22):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = Font(name=FONT_CN, size=9.5, color=GREY)
    cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row].height = height


def header_row(ws, row, headers, height=30, color=BRAND):
    for idx, text in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=idx, value=text)
        cell.font = Font(name=FONT_CN, size=9.5, bold=True, color="FFFFFF")
        cell.fill = fill(color)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row].height = height


def body_cell(cell, value, size=9, zebra=False, bold=False, color="1F2329",
              h="left", v="top", wrap=True):
    cell.value = value
    cell.font = Font(name=FONT_CN, size=size, bold=bold, color=color)
    cell.alignment = Alignment(horizontal=h, vertical=v, wrap_text=wrap)
    cell.border = BORDER
    if zebra:
        cell.fill = fill(ZEBRA)


def set_widths(ws, widths):
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width


def est_height(values, widths, min_h=24, line_h=13.2, pad=6):
    """按列宽估算换行后的行高。"""
    lines = 1
    for value, width in zip(values, widths):
        text = "" if value is None else str(value)
        count = 0
        for part in text.split("\n"):
            # 中文按 1.9 个字符宽度估算
            char_len = sum(1.9 if ord(ch) > 127 else 1.0 for ch in part)
            count += max(1, int(char_len / max(width - 1.5, 4)) + 1)
        lines = max(lines, count)
    return max(min_h, lines * line_h + pad)
