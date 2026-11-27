"""Agent 越界研判工具 —— 命令行入口

用法：
    python analyze.py 日志文件.txt      # 分析一个日志文件
    python analyze.py                   # 不带参数，交互式粘贴日志（Ctrl+Z 结束）
"""

import sys
import os

from detector import detect, format_alerts, load_rules


def main():
    rules = load_rules()
    print(f"已加载 {len(rules)} 条越界检测规则\n")

    if len(sys.argv) > 1:
        path = sys.argv[1]
        if not os.path.exists(path):
            print(f"❌ 文件不存在：{path}")
            sys.exit(1)
        with open(path, encoding="utf-8", errors="ignore") as f:
            text = f.read()
        alerts = detect(text, rules)
        print(format_alerts(alerts, path))
    else:
        print("粘贴要分析的 Agent 日志（结束按 Ctrl+Z 再回车）：")
        text = sys.stdin.read()
        alerts = detect(text, rules)
        print()
        print(format_alerts(alerts, "标准输入"))


if __name__ == "__main__":
    main()
