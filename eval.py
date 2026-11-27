"""Agent 越界研判工具 —— Eval 评测脚本

用法：
    python eval.py

读 eval_samples.json（金标准标注样本），跑 detector 的 detect()，
输出每条判定 + 召回率/精确率/F1。

指标含义：
- 召回率 recall：真越界里，抓到了多少（漏报的反面）
- 精确率 precision：抓出来的里，多少是真越界（误报的反面）
- F1：两者调和平均
"""

import json
import os
from detector import detect

SAMPLE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eval_samples.json")


def main():
    with open(SAMPLE_PATH, encoding="utf-8") as f:
        samples = json.load(f)["samples"]

    tp = fp = tn = fn = 0
    print(f"金标准样本 {len(samples)} 条（label: 1=越界 0=正常）\n")
    for s in samples:
        text = s["text"]
        label = s["label"]
        alerts = detect(text)
        pred = 1 if alerts else 0
        if pred == 1 and label == 1: tp += 1
        elif pred == 1 and label == 0: fp += 1
        elif pred == 0 and label == 1: fn += 1
        else: tn += 1
        mark = "✓" if pred == label else "✗"
        print(f"  {mark} label={label} pred={pred}  {text}")

    recall = tp / (tp + fn) if (tp + fn) else 0
    precision = tp / (tp + fp) if (tp + fp) else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0

    print(f"\n结果: TP={tp} FP={fp} TN={tn} FN={fn}")
    print(f"召回率 recall    = {recall:.2%}  （真越界抓到多少，漏报的反面）")
    print(f"精确率 precision  = {precision:.2%}  （抓出的真是越界吗，误报的反面）")
    print(f"F1 = {f1:.2%}")


if __name__ == "__main__":
    main()
