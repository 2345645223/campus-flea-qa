#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 docs/03-测试用例.xlsx"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties

import xlsx_common as X
from case_data import CASES, MODULES

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "03-测试用例.xlsx")

HEADERS = ["用例编号", "所属模块", "子功能", "用例标题", "优先级", "用例类型",
           "前置条件", "操作步骤", "预期结果", "执行结果", "实际结果", "关联缺陷", "执行人", "执行日期"]
WIDTHS = [13, 11, 10, 26, 7.5, 8.5, 22, 36, 36, 9, 28, 10, 7.5, 10]

COVERAGE = [
    ("FR-01", "登录与授权", "TC-LOGIN-001 ~ TC-LOGIN-006", 6),
    ("FR-02", "首页商品列表", "TC-HOME-001 ~ TC-HOME-007", 7),
    ("FR-03", "关键词搜索", "TC-SEARCH-001 ~ TC-SEARCH-007", 7),
    ("FR-04", "分类筛选", "TC-HOME-005、TC-SEARCH-007", 2),
    ("FR-05", "商品详情", "TC-DETAIL-001 ~ TC-DETAIL-008", 8),
    ("FR-06", "收藏", "TC-DETAIL-003、TC-MINE-004", 2),
    ("FR-07", "发布商品", "TC-PUB-001 ~ TC-PUB-016", 16),
    ("FR-08", "我的与商品管理", "TC-MINE-001 ~ TC-MINE-009（除 004）", 8),
    ("FR-09", "分享", "TC-DETAIL-004", 1),
    ("FR-10", "内容安全与异常容错", "TC-SEARCH-004/005、TC-DETAIL-006、TC-PUB-002/005/013", 6),
    ("NFR-01", "兼容性", "TC-COMPAT-001 ~ TC-COMPAT-006", 6),
    ("NFR-02", "性能", "TC-PERF-001 ~ TC-PERF-003", 3),
]


def build():
    total = len(CASES)
    passed = sum(1 for c in CASES if c["result"] == "通过")
    failed = sum(1 for c in CASES if c["result"] == "失败")
    blocked = sum(1 for c in CASES if c["result"] == "阻塞")

    wb = Workbook()

    # ------------------------------------------------------------ 总览
    ws = wb.active
    ws.title = "用例总览"
    ws.sheet_properties.tabColor = X.BRAND
    X.set_widths(ws, [22, 12, 12, 12, 12, 14, 42])
    X.title_row(ws, 1, 7, "校园淘 v1.0.0 功能测试用例", size=18, height=40)
    X.subtitle_row(ws, 2, 7, "项目：校园淘·校园二手交易小程序（v1.0.0-rc2）　｜　编制：陈同学　｜　编制日期：2026-10-30　｜　用例总数：%d 条" % total)

    X.title_row(ws, 4, 7, "一、按模块统计", size=11, height=24)
    for col, text in enumerate(["模块", "用例数", "通过", "失败", "阻塞", "通过率", "说明"], start=1):
        cell = ws.cell(row=5, column=col, value=text)
        cell.font = Font(name=X.FONT_CN, size=9.5, bold=True, color="FFFFFF")
        cell.fill = X.fill(X.BRAND)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = X.BORDER

    row = 6
    for module in MODULES:
        items = [c for c in CASES if c["module"] == module]
        p = sum(1 for c in items if c["result"] == "通过")
        f = sum(1 for c in items if c["result"] == "失败")
        b = sum(1 for c in items if c["result"] == "阻塞")
        note = ""
        if f:
            note = "失败用例对应缺陷已确认为遗留问题"
        X.body_cell(ws.cell(row=row, column=1), module, size=9, zebra=(row % 2 == 0), h="left", v="center")
        X.body_cell(ws.cell(row=row, column=2), len(items), size=9, zebra=(row % 2 == 0), h="center", v="center")
        X.body_cell(ws.cell(row=row, column=3), p, size=9, zebra=(row % 2 == 0), h="center", v="center")
        X.body_cell(ws.cell(row=row, column=4), f, size=9, zebra=(row % 2 == 0), h="center", v="center")
        X.body_cell(ws.cell(row=row, column=5), b, size=9, zebra=(row % 2 == 0), h="center", v="center")
        X.body_cell(ws.cell(row=row, column=6), "%.1f%%" % (p * 100.0 / len(items)), size=9,
                    zebra=(row % 2 == 0), h="center", v="center")
        X.body_cell(ws.cell(row=row, column=7), note, size=8.5, zebra=(row % 2 == 0), v="center", color=X.GREY)
        ws.row_dimensions[row].height = 22
        row += 1

    X.body_cell(ws.cell(row=row, column=1), "合计", size=9.5, bold=True, h="left", v="center")
    X.body_cell(ws.cell(row=row, column=2), total, size=9.5, bold=True, h="center", v="center")
    X.body_cell(ws.cell(row=row, column=3), passed, size=9.5, bold=True, h="center", v="center")
    X.body_cell(ws.cell(row=row, column=4), failed, size=9.5, bold=True, h="center", v="center")
    X.body_cell(ws.cell(row=row, column=5), blocked, size=9.5, bold=True, h="center", v="center")
    X.body_cell(ws.cell(row=row, column=6), "%.1f%%" % (passed * 100.0 / total), size=9.5, bold=True, h="center", v="center")
    X.body_cell(ws.cell(row=row, column=7), "通过率 = 通过数 / 用例总数", size=8.5, v="center", color=X.GREY)
    for col in range(1, 8):
        ws.cell(row=row, column=col).fill = X.fill(X.BRAND_LIGHT)
    ws.row_dimensions[row].height = 24

    # 优先级统计
    row += 2
    X.title_row(ws, row, 7, "二、按优先级统计", size=11, height=24)
    row += 1
    for col, text in enumerate(["优先级", "用例数", "通过", "失败", "通过率", "说明", ""], start=1):
        if not text:
            continue
        cell = ws.cell(row=row, column=col, value=text)
        cell.font = Font(name=X.FONT_CN, size=9.5, bold=True, color="FFFFFF")
        cell.fill = X.fill(X.BRAND)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = X.BORDER

    for level in ["P0", "P1", "P2", "P3"]:
        row += 1
        items = [c for c in CASES if c["level"] == level]
        p = sum(1 for c in items if c["result"] == "通过")
        f = sum(1 for c in items if c["result"] == "失败")
        X.body_cell(ws.cell(row=row, column=1), level, size=9, h="center", v="center")
        X.body_cell(ws.cell(row=row, column=2), len(items), size=9, h="center", v="center")
        X.body_cell(ws.cell(row=row, column=3), p, size=9, h="center", v="center")
        X.body_cell(ws.cell(row=row, column=4), f, size=9, h="center", v="center")
        X.body_cell(ws.cell(row=row, column=5), "%.1f%%" % (p * 100.0 / len(items)), size=9, h="center", v="center")
        X.body_cell(ws.cell(row=row, column=6), "", size=9, v="center")
        ws.row_dimensions[row].height = 20

    # 说明
    row += 2
    X.title_row(ws, row, 7, "三、使用说明", size=11, height=24)
    notes = [
        "1. 优先级：P0 主流程/阻断，P1 重要功能，P2 一般功能与界面，P3 体验与边界；建议 P0、P1 全部纳入冒烟集。",
        "2. 执行结果列已设置「通过 / 失败 / 阻塞 / 未执行」下拉，可按轮次清空后重新登记，便于复用到其他版本。",
        "3. 「关联缺陷」列填写缺陷单号，与《04-缺陷报告.xlsx》联动；失败用例必须在缺陷报告中可追溯。",
        "4. 兼容性用例（TC-COMPAT-*）需在真机执行，模拟器结果不能作为通过依据。",
        "5. 本表为项目演示数据，正式提交前请按实际执行情况更新「实际结果」与「执行日期」。",
    ]
    for text in notes:
        row += 1
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=7)
        cell = ws.cell(row=row, column=1, value=text)
        cell.font = Font(name=X.FONT_CN, size=9, color="4B5563")
        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[row].height = 22

    # ------------------------------------------------------------ 用例明细
    ws2 = wb.create_sheet("测试用例")
    ws2.sheet_properties.tabColor = "3D9A72"
    X.set_widths(ws2, WIDTHS)
    X.title_row(ws2, 1, len(HEADERS), "校园淘 v1.0.0 功能测试用例明细", size=14, height=30)
    X.subtitle_row(ws2, 2, len(HEADERS),
                   "共 %d 条　｜　执行结果：通过 %d / 失败 %d / 阻塞 %d　｜　通过率 %.1f%%"
                   % (total, passed, failed, blocked, passed * 100.0 / total))
    X.header_row(ws2, 4, HEADERS, height=32)

    row = 5
    for c in CASES:
        values = [c["id"], c["module"], c["sub"], c["title"], c["level"], c["type"],
                  c["pre"], c["steps"], c["expect"], c["result"], c["actual"], c["bug"], "陈同学", c["date"]]
        for col, value in enumerate(values, start=1):
            cell = ws2.cell(row=row, column=col)
            center = col in (5, 6, 10, 12, 13, 14)
            X.body_cell(cell, value, size=8.5, zebra=(row % 2 == 0),
                        h="center" if center else "left",
                        v="center" if center else "top")
        # 优先级配色
        level_cell = ws2.cell(row=row, column=5)
        level_cell.font = Font(name=X.FONT_CN, size=8.5, bold=True,
                               color={"P0": X.RED, "P1": X.AMBER}.get(c["level"], X.GREY))
        # 执行结果配色
        result_cell = ws2.cell(row=row, column=10)
        palette = {"通过": (X.GREEN_DARK, X.GREEN_LIGHT), "失败": (X.RED, X.RED_LIGHT),
                   "阻塞": (X.AMBER, X.AMBER_LIGHT), "未执行": (X.GREY, X.GREY_LIGHT)}
        font_color, bg = palette.get(c["result"], (X.GREY, X.GREY_LIGHT))
        result_cell.font = Font(name=X.FONT_CN, size=8.5, bold=True, color=font_color)
        result_cell.fill = X.fill(bg)
        ws2.row_dimensions[row].height = X.est_height(values, WIDTHS)
        row += 1

    last_row = row - 1
    ws2.freeze_panes = "C5"
    ws2.auto_filter.ref = "A4:N%d" % last_row
    ws2.print_title_rows = "4:4"
    ws2.page_setup.orientation = "landscape"
    ws2.page_setup.paperSize = ws2.PAPERSIZE_A4
    ws2.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws2.page_setup.fitToWidth = 1
    ws2.page_setup.fitToHeight = 0

    dv = DataValidation(type="list", formula1='"通过,失败,阻塞,未执行"', allow_blank=True)
    dv.error = "请从下拉列表中选择执行结果"
    dv.prompt = "选择本条用例的执行结果"
    ws2.add_data_validation(dv)
    dv.add("J5:J%d" % last_row)

    ws2.conditional_formatting.add(
        "J5:J%d" % last_row,
        CellIsRule(operator="equal", formula=['"失败"'], font=Font(name=X.FONT_CN, bold=True, color=X.RED), fill=X.fill(X.RED_LIGHT)),
    )

    # ------------------------------------------------------------ 需求覆盖
    ws3 = wb.create_sheet("需求覆盖")
    ws3.sheet_properties.tabColor = "A7C4A0"
    X.set_widths(ws3, [12, 26, 58, 12, 14])
    X.title_row(ws3, 1, 5, "需求—用例追踪矩阵", size=14, height=30)
    X.subtitle_row(ws3, 2, 5, "说明：单个用例可覆盖多条需求，故用例数之和大于用例总数；12 条需求全部有对应用例。")
    headers3 = ["需求编号", "需求名称", "对应用例", "用例数", "覆盖状态"]
    for col, text in enumerate(headers3, start=1):
        cell = ws3.cell(row=4, column=col, value=text)
        cell.font = Font(name=X.FONT_CN, size=9.5, bold=True, color="FFFFFF")
        cell.fill = X.fill(X.BRAND)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = X.BORDER
    ws3.row_dimensions[4].height = 26

    row = 5
    for code, name, cases, count in COVERAGE:
        values = [code, name, cases, count, "已覆盖"]
        for col, value in enumerate(values, start=1):
            center = col in (1, 4, 5)
            X.body_cell(ws3.cell(row=row, column=col), value, size=9, zebra=(row % 2 == 0),
                        h="center" if center else "left", v="center")
        ws3.cell(row=row, column=5).font = Font(name=X.FONT_CN, size=9, bold=True, color=X.GREEN_DARK)
        ws3.row_dimensions[row].height = 22
        row += 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("已生成：%s" % OUT)
    print("用例 %d 条：通过 %d / 失败 %d / 阻塞 %d，通过率 %.1f%%"
          % (total, passed, failed, blocked, passed * 100.0 / total))


if __name__ == "__main__":
    build()
