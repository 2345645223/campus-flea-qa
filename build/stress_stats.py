#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把阶梯压测的多个 jtl 汇总成一张「并发 - 吞吐 - 响应」表，用于找拐点。

用法：
    python build/stress_stats.py jmeter/stress
文件名约定：t10.jtl / t50.jtl / t100.jtl，数字即并发数。
"""
import csv
import glob
import os
import re
import sys


def percentile(values, p):
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(round((p / 100.0) * len(ordered) + 0.5)) - 1))
    return ordered[index]


def summarize(path):
    elapsed = []
    stamps = []
    errors = 0
    with open(path, "r", encoding="utf-8", newline="") as fp:
        for row in csv.DictReader(fp):
            elapsed.append(float(row["elapsed"]))
            stamps.append(int(row["timeStamp"]))
            if row["success"] != "true":
                errors += 1

    if not elapsed:
        return None

    span = (max(stamps) + elapsed[-1] - min(stamps)) / 1000.0
    return {
        "samples": len(elapsed),
        "tps": len(elapsed) / span if span else 0,
        "avg": sum(elapsed) / len(elapsed),
        "p90": percentile(elapsed, 90),
        "p99": percentile(elapsed, 99),
        "error_rate": errors * 100.0 / len(elapsed),
        "span": span,
    }


def main(folder):
    files = glob.glob(os.path.join(folder, "t*.jtl"))
    rows = []
    for path in files:
        match = re.search(r"t(\d+)\.jtl$", os.path.basename(path))
        if not match:
            continue
        data = summarize(path)
        if data:
            data["threads"] = int(match.group(1))
            rows.append(data)

    if not rows:
        print("没找到 t{N}.jtl 文件，先跑压测")
        return

    rows.sort(key=lambda r: r["threads"])

    print("")
    print("%-6s %-10s %-10s %-12s %-8s %-8s %-8s" % ("并发", "样本数", "TPS", "平均(ms)", "P90(ms)", "P99(ms)", "错误率"))
    print("-" * 72)
    for r in rows:
        print("%-6d %-10d %-10.1f %-12.1f %-8.1f %-8.1f %7.2f%%"
              % (r["threads"], r["samples"], r["tps"], r["avg"], r["p90"], r["p99"], r["error_rate"]))

    # 找拐点：TPS 增长不足 10% 但 P90 翻倍
    print("")
    knee = None
    for prev, cur in zip(rows, rows[1:]):
        tps_gain = (cur["tps"] - prev["tps"]) / prev["tps"] * 100 if prev["tps"] else 0
        p90_gain = (cur["p90"] - prev["p90"]) / prev["p90"] * 100 if prev["p90"] else 0
        if (tps_gain < 10 and p90_gain > 50) or cur["error_rate"] > 1:
            knee = cur
            print("拐点出现在 %d 并发：TPS 只涨 %.0f%%（%.0f → %.0f），P90 却涨了 %.0f%%（%.0f → %.0fms），错误率 %.2f%%"
                  % (cur["threads"], tps_gain, prev["tps"], cur["tps"], p90_gain,
                     prev["p90"], cur["p90"], cur["error_rate"]))
            break
    if not knee:
        print("这一轮没有明显拐点：TPS 随并发持续上升，P90 涨幅平缓。说明还没压到瓶颈，可以继续往上加并发。")

    out = os.path.join(folder, "stress_result.csv")
    with open(out, "w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(["并发", "样本数", "TPS", "平均响应(ms)", "P90(ms)", "P99(ms)", "错误率(%)", "持续(s)"])
        for r in rows:
            writer.writerow([r["threads"], r["samples"], round(r["tps"], 1), round(r["avg"], 1),
                             round(r["p90"], 1), round(r["p99"], 1), round(r["error_rate"], 2), round(r["span"], 1)])
    print("\n明细已写入：%s" % out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "jmeter/stress")
