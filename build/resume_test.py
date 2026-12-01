#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成「软件测试实习生」简历（杨嘉卿），排版对齐原 运维 版模板，控制在一页。"""

import os

from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "微软雅黑"
INK = "1F2933"
ACCENT = "1F5C6B"
MUTED = "5B6673"
LINE = "C7D6D9"

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                   "简历-软件测试实习生-杨嘉卿.docx")

CONTENT_WIDTH = Cm(21.0 - 1.7 * 2)


def style_run(run, size=9.5, bold=False, color=INK):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:eastAsia", "w:ascii", "w:hAnsi"):
        rfonts.set(qn(attr), FONT)


def bottom_border(paragraph, color, size):
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    p_pr.append(borders)


def add_para(doc, space_before=0, space_after=1, indent=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.0
    if indent is not None:
        pf.left_indent = Cm(indent)
    return p


def section(doc, title):
    p = add_para(doc, space_before=7, space_after=2.5)
    style_run(p.add_run(title), size=10.5, bold=True, color=ACCENT)
    bottom_border(p, LINE, 6)


def bullet(doc, label, text):
    p = add_para(doc, space_after=1, indent=0.52)
    style_run(p.add_run("•  "), size=9.5, color=ACCENT)
    if label:
        style_run(p.add_run(label), size=9.5, bold=True, color=INK)
    style_run(p.add_run(text), size=9.5, color=INK)


def entry_title(doc, name, meta, date):
    p = add_para(doc, space_before=2, space_after=0.5)
    p.paragraph_format.tab_stops.add_tab_stop(CONTENT_WIDTH, WD_TAB_ALIGNMENT.RIGHT)
    style_run(p.add_run(name), size=10, bold=True, color=INK)
    style_run(p.add_run(meta), size=10, color=INK)
    style_run(p.add_run("\t" + date), size=9, color=MUTED)


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.5)
    sec.bottom_margin = Cm(1.5)
    sec.left_margin = Cm(1.7)
    sec.right_margin = Cm(1.7)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(9.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = 1.02

    # ---------------- 抬头
    p = add_para(doc, space_after=1)
    style_run(p.add_run("杨嘉卿"), size=21, bold=True)

    p = add_para(doc, space_after=1)
    style_run(p.add_run("求职意向：软件测试实习生"), size=10, bold=True, color=ACCENT)
    style_run(p.add_run("　｜　广州　｜　2027 年 6 月毕业　｜　可实习 6 个月以上，随时到岗"), size=9.5, color=MUTED)

    p = add_para(doc, space_after=4)
    style_run(p.add_run("17876648439　·　2451147046@qq.com　·　广州商学院　·　计算机科学与技术（本科）"), size=9, color=MUTED)
    bottom_border(p, ACCENT, 8)

    # ---------------- 教育背景
    section(doc, "教育背景")
    entry_title(doc, "广州商学院", "　计算机科学与技术（本科）", "2023.09 – 2027.06")
    p = add_para(doc, space_after=0.5)
    style_run(p.add_run("主修课程：软件测试基础、数据库原理、计算机网络、Java 程序设计、Web 前端开发、操作系统"), size=9, color=MUTED)

    # ---------------- 专业技能
    section(doc, "专业技能")
    bullet(doc, "测试设计与文档：",
           "熟悉测试流程，能独立输出测试计划、测试用例、缺陷报告与测试报告；熟练运用等价类、边界值、场景法、错误推测；"
           "用禅道做缺陷闭环跟踪，用 Excel 整理测试数据与统计报表。")
    bullet(doc, "接口测试：",
           "Postman 设计并执行接口用例（参数校验、鉴权、异常场景、接口关联）；Fiddler 抓包；MySQL 基础查询，"
           "能结合抓包 + 日志 + 数据库定位前后端问题。")
    bullet(doc, "自动化测试：",
           "Python + pytest + Selenium（Page Object、YAML 数据驱动）搭建 UI 自动化；requests + pytest 做接口自动化，Allure 输出报告。")
    bullet(doc, "性能测试：",
           "JMeter 执行负载与压力测试，命令行传参调整并发与时长，能读懂聚合报告的 P90 / P99、TPS、错误率并判断瓶颈。")

    # ---------------- 项目经验
    section(doc, "项目经验")

    entry_title(doc, "校园淘 · 校园二手交易小程序", "　｜　个人项目（独立完成）", "2026.09")
    bullet(doc, "需求与文档：",
           "独立完成 4 个页面（首页、详情、发布、我的）的需求梳理与实现，输出 9 页需求规格说明书，"
           "定义 10 条功能需求、8 条字段校验规则与 12 条验收标准。")
    bullet(doc, "用例设计：",
           "设计 62 条功能测试用例，覆盖 8 个模块，用等价类、边界值、场景法、错误推测补充异常场景，需求覆盖率 100%。")
    bullet(doc, "缺陷与报告：",
           "提交缺陷 12 个（严重 4 个），推动修复 10 个；P0 用例通过率 100%，整体 96.8%，输出缺陷报告与 8 页测试报告。")
    bullet(doc, "性能与优化：",
           "用 JMeter 压测列表、详情、发布 3 个接口（50 / 30 / 20 并发），列表接口 P90 51ms、TPS 1133、错误率 0%，"
           "另做 10→400 并发阶梯加压；针对弱网重复提交，推动前端加锁 + 接口幂等。")

    entry_title(doc, "多标签信息管理系统自动化测试", "　｜　个人项目（独立完成）", "2026.08")
    bullet(doc, "UI 与场景：",
           "基于 Python + pytest + Selenium 搭建 UI 自动化框架，Page Object 封装门户、登录注册与后台页面；"
           "设计 20 个 UI 场景（搜索、筛选、分页、详情跳转、表单校验、验证码刷新、页面导航）。")
    bullet(doc, "接口、数据与报告：",
           "requests 覆盖门户访问、搜索、验证码错误、未登录收藏与后台写操作；PyMySQL 只读 SQL 校验孤儿数据与重复收藏；"
           "接入 Allure，失败用例自动附加截图、源码与日志，累计完成约 40 项校验场景。")

    # ---------------- 自我评价
    section(doc, "自我评价")
    bullet(doc, "缺陷闭环：",
           "提交缺陷写清环境、步骤、预期与实际，修复后主动回归，不让问题“静默关闭”；四类测试文档按模板归档，可追溯。")
    bullet(doc, "执行力：",
           "能承担重复性的用例执行与回归工作，也愿意在需求评审阶段提前提问。")

    # ---------------- 其他信息
    section(doc, "其他信息")
    p = add_para(doc, space_after=0.5)
    style_run(p.add_run("证书：计算机二级（WPS Office）　｜　英语：【CET-4 / CET-6】　｜　共青团员　｜　"
                        "可随时到岗，实习期至 2027 年 6 月"), size=9, color=MUTED)

    doc.save(OUT)
    print("已生成：%s" % OUT)


if __name__ == "__main__":
    build()
