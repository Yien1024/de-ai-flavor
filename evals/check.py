"""Check literal anchors in one set of answers. Use review.md for meaning."""
import argparse
import json
import re
import sys
from pathlib import Path


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"重复题号 {key}")
        result[key] = value
    return result


def check(answers):
    cases = json.loads(Path(__file__).with_name("requests.json").read_text("utf-8"))
    src = {case["id"]: case["text"] for case in cases}
    if not isinstance(answers, dict):
        raise ValueError("需要以两位题号为键、答复为值的 JSON 对象")
    required = {
        "03": ["43", "31"],
        "04": re.findall(r"```[\s\S]+?```|`[^`\n]+`|\]\([^)]+\)", src["04"]),
        "05": re.findall("“.*?”", src["05"]),
        "07": re.findall(r"\[\d\d:\d\d\]（[^）]+）", src["07"]),
        "08": ["22:00", "22:15"],
        "09": ["SRT"],
        "11": re.findall("“.*?”", src["11"]),
        "13": ["重新扫描"],
        "15": ["自动保存", "“每 3 分钟”"],
        "16": ["小声点，楼下在排练。", "听见了吧？"],
        "17": ["最后两行", "晚"],
        "19": ["（延时画面）"],
        "20": ["明天歇一天。", "如已下单，我们会单独联系你。"],
        "21": ["小宋"],
        "22": ["日志", "组长"],
        "24": ["后天"],
    }
    for key in sorted(answers.keys() - src.keys()):
        yield f"{key} 未知题号"
    for key in src:
        answer = answers.get(key)
        if not isinstance(answer, str) or not answer.strip():
            yield f"{key} 缺答或格式错误"
            continue
        answer = answer.replace("\r\n", "\n")
        pos = 0
        for token in required.get(key, []):
            at = answer.find(token, pos if key in {"07", "16", "20"} else 0)
            if at < 0:
                yield f"{key} 缺少或次序变化 {token!r}"
            else:
                pos = at + len(token)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answers", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.answers.read_text("utf-8-sig"), object_pairs_hook=unique_keys)
        warnings = list(check(data))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if warnings:
        print(*warnings, sep="\n")
        return 1
    print("已收齐答复，指定片段核对通过。请按 review.md 检查含义和口吻。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
