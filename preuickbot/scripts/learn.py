#!/usr/bin/env python3
"""Store short, confirmed writing examples locally. No network, training or report upload."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1] / "profiles"


def author_path(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,47}", name):
        raise ValueError("请用字母、数字或短横线指定作者代号")
    path = ROOT / (name.lower() + ".voice.json")
    if ROOT.is_symlink() or path.is_symlink():
        raise ValueError("不通过符号链接读写作者偏好")
    return path


def load(path):
    if not path.exists():
        return {"schema": 1, "learning": False, "topics": {}}
    state = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(state, dict) or state.get("schema") != 1
            or not isinstance(state.get("learning"), bool) or not isinstance(state.get("topics"), dict)):
        raise ValueError("现有偏好档案格式异常，未覆盖")
    return state


def save(path, state):
    ROOT.mkdir(exist_ok=True, mode=0o700)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=ROOT, delete=False) as f:
            tmp = Path(f.name)
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    finally:
        if tmp and tmp.exists():
            tmp.unlink()


def clean(value, maxlen):
    if not isinstance(value, str) or not value.strip() or len(value) > maxlen or "\n" in value:
        raise ValueError("请提供简短的单行偏好、语境和例句")
    return value.strip()


def put(state, rows):
    if not state["learning"]:
        raise ValueError("此作者未开启持续记录。本轮仅在对话里使用例句。")
    if not isinstance(rows, list) or not rows:
        raise ValueError("需要非空 JSON 数组")
    for row in rows:
        if not isinstance(row, dict) or not set(row).issubset({"topic", "pattern", "limit", "source", "example"}):
            raise ValueError("示例字段不正确")
        key = clean(row.get("topic"), 64)
        pattern = clean(row.get("pattern"), 360)
        limit = clean(row.get("limit"), 240)
        example = clean(row.get("example"), 420)
        source = row.get("source")
        if source not in ("author", "choice", "correction"):
            raise ValueError("仅保存作者亲写、明确选定或明确纠正的例句")
        prior = state["topics"].get(key, {})
        samples = [] if source == "correction" else list(prior.get("samples", []))
        sample = {"source": source, "example": example}
        if any(s["example"] == example for s in samples):
            continue
        samples.append(sample)
        state["topics"][key] = {"pattern": pattern, "limit": limit, "samples": samples[-3:]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", required=True, help="Use a short pseudonym for each author")
    sub = p.add_subparsers(dest="cmd", required=True)
    for op in ("show", "enable", "pause"):
        sub.add_parser(op)
    sub.add_parser("put").add_argument("examples", type=Path)
    sub.add_parser("forget").add_argument("topic")
    args = p.parse_args()
    path = author_path(args.profile)
    state = load(path)
    if args.cmd == "show":
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return
    initial = json.dumps(state, ensure_ascii=False)
    if args.cmd in ("enable", "pause"):
        state["learning"] = args.cmd == "enable"
    elif args.cmd == "put":
        put(state, json.loads(args.examples.read_text(encoding="utf-8")))
    elif args.cmd == "forget":
        if args.topic not in state["topics"]:
            raise ValueError("持续记录中没有该条目。另检查作者手写的偏好卡。")
        del state["topics"][args.topic]
    changed = initial != json.dumps(state, ensure_ascii=False)
    if changed:
        save(path, state)
    print(json.dumps(dict(changed=changed, learning=state["learning"], topics=len(state["topics"]))))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
