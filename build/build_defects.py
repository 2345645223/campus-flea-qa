#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 docs/04-缺陷报告.xlsx"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.properties import PageSetupProperties

import xlsx_common as X
from defect_data import DEFECTS, SEVERITY_ORDER

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "04-缺陷报告.xlsx")

MODULES = ["登录与权限", "首页与列表", "搜索", "商品详情", "发布商品", "我的", "兼容性"]

HEADERS = ["缺陷编号", "缺陷标题", "所属模块", "严重程度", "优先级", "缺陷类型", "发现阶段", "复现概率",
           "测试环境", "前置条件", "复现步骤", "预期结果", "实际结果", "处理状态", "修复版本", "处理记录",
           "提出人", "提出日期"]
WIDTHS = [10, 30, 10, 8, 7, 8, 9, 9, 22, 18, 34, 24, 32, 8, 12, 30, 7, 10]


def build():
    total = len(DEFECTS)
    closed = sum(1 for d in DEFECTS if d["status"] == "已关闭")
    deferred = sum(1 for d in DEFECTS if d["status"] == "延期")
    severe = sum(1 for d in DEFECTS if d["severity"] in ("致命", "严重"))

    wb = Workbook()

    # -------------------------------------------------------- 缺陷列表
    ws = wb.active
    ws.title = "缺陷列表"
    ws.sheet_properties.tabColor = X.RED
    X.set_widths(ws, WIDTHS)
    X.title_row(ws, 1, len(HEADERS), "校园淘 v1.0.0 缺陷报告", size=18, height=40)
    X.subtitle_row(ws, 2, len(HEADERS),
                   "缺陷总数 %d 个（严重及以上 %d 个）　｜　已关闭 %d 个　｜　遗留 %d 个　｜　提出人：陈同学　｜　统计截止：2026-10-30"
                   % (total, severe, closed, deferred))
    X.header_row(ws, 4, HEADERS, height=34)

    row = 5
    for d in DEFECTS:
        record = d["fix_note"] + "；验证：" + d["verify"]
        values = [d["id"], d["title"], d["module"], d["severity"], d["priority"], d["type"], d["stage"],
                  d["rate"], d["env"], d["pre"], d["steps"], d["expect"], d["actual"], d["status"],
                  d["fix_version"], record, "陈同学", d["date"]]
        for col, value in enumerate(values, start=1):
            center = col in (1, 4, 5, 6, 7, 8, 14, 15, 17, 18)
            X.body_cell(ws.cell(row=row, column=col), value, size=8.5, zebra=(row % 2 == 0),
                        h="center" if center else "left", v="center" if center else "top")

        sev_cell = ws.cell(row=row, column=4)
        sev_color = {"致命": X.RED, "严重": X.RED, "一般": X.AMBER, "轻微": X.GREY}.get(d["severity"], X.GREY)
        sev_cell.font = Font(name=X.FONT_CN, size=8.5, bold=True, color=sev_color)

        st_cell = ws.cell(row=row, column=14)
        if d["status"] == "已关闭":
            st_cell.font = Font(name=X.FONT_CN, size=8.5, bold=True, color=X.GREEN_DARK)
            st_cell.fill = X.fill(X.GREEN_LIGHT)
        elif d["status"] == "延期":
            st_cell.font = Font(name=X.FONT_CN, size=8.5, bold=True, color=X.AMBER)
            st_cell.fill = X.fill(X.AMBER_LIGHT)

        ws.row_dimensions[row].height = X.est_height(values, WIDTHS)
        row += 1

    last_row = row - 1
    ws.freeze_panes = "C5"
    ws.auto_filter.ref = "A4:R%d" % last_row
    ws.print_title_rows = "4:4"
    ws.page_setup.orientation = "landscape"
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    # -------------------------------------------------------- 缺陷统计
    ws2 = wb.create_sheet("缺陷统计")
    ws2.sheet_properties.tabColor = X.AMBER
    X.set_widths(ws2, [16, 10, 10, 10, 10, 12, 40])
    X.title_row(ws2, 1, 7, "缺陷分布统计", size=16, height=34)
    X.subtitle_row(ws2, 2, 7, "按模块 × 严重程度交叉统计，数据与「缺陷列表」一致。")

    X.title_row(ws2, 4, 7, "一、按模块 × 严重程度", size=11, height=24)
    headers = ["模块", "致命", "严重", "一般", "轻微", "合计", "备注"]
    for col, text in enumerate(headers, start=1):
        cell = ws2.cell(row=5, column=col, value=text)
        cell.font = Font(name=X.FONT_CN, size=9.5, bold=True, color="FFFFFF")
        cell.fill = X.fill(X.BRAND)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = X.BORDER
    ws2.row_dimensions[5].height = 26

    row = 6
    col_totals = {s: 0 for s in SEVERITY_ORDER}
    for module in MODULES:
        items = [d for d in DEFECTS if d["module"] == module]
        counts = [sum(1 for d in items if d["severity"] == s) for s in SEVERITY_ORDER]
        for s, c in zip(SEVERITY_ORDER, counts):
            col_totals[s] += c
        values = [module] + counts + [len(items), ""]
        for col, value in enumerate(values, start=1):
            X.body_cell(ws2.cell(row=row, column=col), value, size=9, zebra=(row % 2 == 0),
                        h="center" if col > 1 else "left", v="center")
        if len(items) >= 4:
            ws2.cell(row=row, column=7, value="缺陷最集中模块，建议补充冒烟用例")
            ws2.cell(row=row, column=7).font = Font(name=X.FONT_CN, size=8.5, color=X.GREY)
            ws2.cell(row=row, column=7).alignment = Alignment(vertical="center", wrap_text=True)
        ws2.row_dimensions[row].height = 22
        row += 1

    values = ["合计"] + [col_totals[s] for s in SEVERITY_ORDER] + [total, ""]
    for col, value in enumerate(values, start=1):
        cell = ws2.cell(row=row, column=col, value=value)
        X.body_cell(cell, value, size=9.5, bold=True, h="center" if col > 1 else "left", v="center")
        cell.fill = X.fill(X.BRAND_LIGHT)
    ws2.row_dimensions[row].height = 24

    # 状态统计
    row += 2
    X.title_row(ws2, row, 7, "二、按处理状态", size=11, height=24)
    row += 1
    for col, text in enumerate(["状态", "数量", "占比", "", "", "", "说明"], start=1):
        if not text:
            continue
        cell = ws2.cell(row=row, column=col, value=text)
        cell.font = Font(name=X.FONT_CN, size=9.5, bold=True, color="FFFFFF")
        cell.fill = X.fill(X.BRAND)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = X.BORDER

    status_note = {"已关闭": "已修复并回归验证", "延期": "确认低优先级，排期 v1.0.1", "新建": "待开发确认", "修复中": "开发处理中"}
    for status in ["已关闭", "延期"]:
        row += 1
        count = sum(1 for d in DEFECTS if d["status"] == status)
        X.body_cell(ws2.cell(row=row, column=1), status, size=9, h="center", v="center")
        X.body_cell(ws2.cell(row=row, column=2), count, size=9, h="center", v="center")
        X.body_cell(ws2.cell(row=row, column=3), "%.1f%%" % (count * 100.0 / total), size=9, h="center", v="center")
        ws2.merge_cells(start_row=row, start_column=7, end_row=row, end_column=7)
        X.body_cell(ws2.cell(row=row, column=7), status_note[status], size=8.5, v="center", color=X.GREY)
        ws2.row_dimensions[row].height = 22

    # 严重程度定义
    row += 2
    X.title_row(ws2, row, 7, "三、严重程度与优先级定义", size=11, height=24)
    row += 1
    for col, text in enumerate(["等级", "定义", "", "", "", "", "处理要求"], start=1):
        if text == "":
            continue
        cell = ws2.cell(row=row, column=col, value=text)
        cell.font = Font(name=X.FONT_CN, size=9.5, bold=True, color="FFFFFF")
        cell.fill = X.fill(X.BRAND)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = X.BORDER

    definitions = [
        ("致命", "主流程不可用、数据丢失、闪退白屏，无绕行方案", "P0，当天修复"),
        ("严重", "主要功能异常或结果错误，有绕行方案", "P1，本迭代内修复"),
        ("一般", "次要功能异常、界面错乱，不影响主流程", "P2，本迭代或下迭代修复"),
        ("轻微", "体验问题、文案错误、极端场景", "P3，可排期到下个版本"),
    ]
    for level, define, requirement in definitions:
        row += 1
        ws2.merge_cells(start_row=row, start_column=2, end_row=row, end_column=6)
        X.body_cell(ws2.cell(row=row, column=1), level, size=9, h="center", v="center", bold=True)
        X.body_cell(ws2.cell(row=row, column=2), define, size=8.5, v="center")
        X.body_cell(ws2.cell(row=row, column=7), requirement, size=8.5, v="center", color=X.GREY)
        ws2.row_dimensions[row].height = 26

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("已生成：%s" % OUT)
    print("缺陷 %d 个：已关闭 %d，延期 %d；严重及以上 %d" % (total, closed, deferred, severe))


if __name__ == "__main__":
    build()
