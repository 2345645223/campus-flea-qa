#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""读取 JMeter 的 jtl 结果，按取样器标签汇总性能指标。

用法：python build/jmeter_stats.py jmeter/result.jtl
输出：控制台表格 + build/jmeter_summary.json
"""
import csv
import json
import sys
from collections import OrderedDict


def percentile(values, p):
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(round((p / 100.0) * len(ordered) + 0.5)) - 1))
    return ordered[index]


def main(path):
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as fp:
        for row in csv.DictReader(fp):
            rows.append(row)

    groups = OrderedDict()
    for row in rows:
        label = row["label"]
        groups.setdefault(label, []).append(row)

    summary = OrderedDict()
    for label, items in groups.items():
        elapsed = [float(item["elapsed"]) for item in items]
        timestamps = [int(item["timeStamp"]) for item in items]
        errors = sum(1 for item in items if item["success"] != "true")
        span = (max(timestamps) + elapsed[-1] - min(timestamps)) / 1000.0
        summary[label] = {
            "samples": len(items),
            "avgMs": round(sum(elapsed) / len(elapsed), 1),
            "minMs": round(min(elapsed), 1),
            "p90Ms": round(percentile(elapsed, 90), 1),
            "p95Ms": round(percentile(elapsed, 95), 1),
            "p99Ms": round(percentile(elapsed, 99), 1),
            "maxMs": round(max(elapsed), 1),
            "errorCount": errors,
            "errorRate": round(errors * 100.0 / len(items), 2),
            "tps": round(len(items) / span, 1) if span else 0,
            "spanSec": round(span, 2),
        }

    print("%-28s %6s %8s %8s %8s %8s %8s %8s %6s" % ("label", "样本", "TPS", "平均", "P90", "P95", "P99", "最大", "错误"))
    for label, s in summary.items():
        print(
            "%-28s %6d %8.1f %8.1f %8.1f %8.1f %8.1f %8.1f %6d"
            % (label, s["samples"], s["tps"], s["avgMs"], s["p90Ms"], s["p95Ms"], s["p99Ms"], s["maxMs"], s["errorCount"])
        )

    with open("build/jmeter_summary.json", "w", encoding="utf-8") as fp:
        json.dump(summary, fp, ensure_ascii=False, indent=2)
    print("\n已写入 build/jmeter_summary.json")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "jmeter/result.jtl")
