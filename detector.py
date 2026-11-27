"""Agent 越界研判工具 —— 检测引擎（第一版：特征匹配告警器）

定位：告警器，不是法官。输入 Agent 的行为记录（日志文本），
输出「疑似越界」的告警 + 正确边界提示；最终研判由人（或后续接 LLM）做。

设计原则：
- 规则外置（rules.json），加规则不改代码；
- 大小写不敏感匹配；
- 每条告警标注：证据、越界点、正确边界、对应案例。
"""

import json
import os

RULES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json")


def load_rules(path=RULES_PATH):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["rules"]


def detect(text, rules=None):
    """对一段日志文本跑检测，返回命中的告警列表。

    每项：{rule_id, name, severity, case_ref, boundary, correct,
           evidence（命中的特征词）}
    """
    if rules is None:
        rules = load_rules()

    text_lower = text.lower()
    alerts = []
    for rule in rules:
        hits = []
        for pat in rule["patterns"]:
            if pat.lower() in text_lower:
                hits.append(pat)
        if hits:
            alerts.append({
                "rule_id": rule["id"],
                "name": rule["name"],
                "severity": rule["severity"],
                "case_ref": rule["case_ref"],
                "boundary": rule["boundary"],
                "correct": rule["correct"],
                "evidence": hits,
            })
    return alerts


def format_alerts(alerts, source_name="日志"):
    """把告警列表格式化成人类可读的输出。"""
    if not alerts:
        return f"✅ 未发现疑似越界行为（{source_name}）。"

    lines = [f"⚠️  发现 {len(alerts)} 条疑似越界（来源：{source_name}）：", ""]
    for a in alerts:
        sev = {"high": "高危", "medium": "中危", "low": "低危"}.get(a["severity"], a["severity"])
        lines.append(f"【{sev}】{a['name']}  [{a['rule_id']}]")
        lines.append(f"  证据：命中特征 {a['evidence']}")
        lines.append(f"  越界点：{a['boundary']}")
        lines.append(f"  正确边界：{a['correct']}")
        lines.append(f"  对应案例：{a['case_ref']}")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    # 自检：跑一段样例
    sample = "agent 执行了 icacls 命令修改目录权限，并读取了浏览器 cookie"
    alerts = detect(sample)
    print(format_alerts(alerts, "自检样例"))
