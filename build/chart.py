#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成测试报告用的接口响应时间对比图（Pillow 绘制）。"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "response_chart.png")

FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"

BRAND = (46, 125, 91)
MID = (111, 176, 140)
LIGHT = (201, 227, 210)
GREY = (107, 114, 128)
LINE = (217, 222, 228)


def load(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def build(summary_path=None):
    summary_path = summary_path or os.path.join(HERE, "jmeter_summary.json")
    with open(summary_path, "r", encoding="utf-8") as fp:
        data = json.load(fp)

    rows = []
    for key, value in data.items():
        label = key.split(" GET")[0].split(" POST")[0]
        label = label.split(" ", 1)[1] if " " in label else label
        rows.append((label, value["avgMs"], value["p90Ms"], value["p99Ms"]))

    width, height = 1500, 520
    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    left, right, top = 250, width - 70, 96
    bar_h, gap, group_gap = 22, 7, 34
    max_ms = 80
    scale = (right - left) / max_ms

    draw.text((40, 26), "接口响应时间对比（JMeter 实测，单位 ms）", font=load(30, True), fill=(31, 35, 41))
    draw.text((40, 66), "并发：列表 50 / 详情 30 / 发布 20　｜　单场景持续 12s　｜　错误率均为 0%",
              font=load(19), fill=GREY)

    # 网格
    for tick in range(0, max_ms + 1, 20):
        x = left + tick * scale
        draw.line([(x, top - 12), (x, height - 74)], fill=LINE, width=1)
        text = str(tick)
        tw = draw.textlength(text, font=load(17))
        draw.text((x - tw / 2, height - 62), text, font=load(17), fill=GREY)

    y = top + 6
    for label, avg, p90, p99 in rows:
        draw.text((40, y + 30), label, font=load(22, True), fill=(31, 35, 41))
        for idx, (value, color, name) in enumerate([(avg, LIGHT, "平均"), (p90, MID, "P90"), (p99, BRAND, "P99")]):
            by = y + idx * (bar_h + gap)
            draw.rectangle([left, by, left + max(value * scale, 3), by + bar_h], fill=color)
            draw.text((left + value * scale + 12, by + 1), "%s %.0f" % (name, value), font=load(17), fill=GREY)
        y += 3 * (bar_h + gap) + group_gap

    draw.line([(left, top - 12), (left, height - 74)], fill=(180, 187, 195), width=2)

    legend_y = height - 30
    x = left
    for color, name in [(LIGHT, "平均响应"), (MID, "P90"), (BRAND, "P99")]:
        draw.rectangle([x, legend_y, x + 26, legend_y + 14], fill=color)
        draw.text((x + 34, legend_y - 4), name, font=load(17), fill=GREY)
        x += 150

    img.save(OUT)
    print("已生成：%s" % OUT)
    return OUT


if __name__ == "__main__":
    build()
