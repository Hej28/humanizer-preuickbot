#!/usr/bin/env python3
"""Check an edit ledger and optionally make an offline, searchable HTML comparison."""
import argparse
import difflib
import hashlib
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

NUMBER = re.compile(r"(?<![\w.])[+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][+−-]?\d+)?%?|(?<!\w)[+−-]?\.\d+%?")
CITE = re.compile(r"\[\s*\d+(?:\s*[,–—-]\s*\d+)*\s*\]|\b(?i:Fig(?:ure)?\.?|Table|Section|Eq\.?)\s+(?:[IVXLCDM]+(?:-[A-Z])?\b|\(\d+\)|\d+[a-z]?\b)")
MODEL = re.compile(r"(?<!\w)[A-Za-z][\w-]*\d+[A-Za-z]*(?:\.\d+)?(?!\w)")
WORDS = re.compile(r"\s+|[\w]+(?:[.,’'-][\w]+)*%?|[^\w\s]")
escape = html.escape


# These tests flag wording to compare with the source. They do not infer missing data.
WORDING = "核对原意　"
REMAINDER = re.compile(
    r"\b(?:remaining\s+(?P<prefix>\d[\d,]*)|"
    r"(?P<suffix>\d[\d,]*)(?:\s+(?:different|distinct|valid|eligible|usable))?"
    r"(?:\s+[\w-]+){0,2}\s+(?:left(?!\s+out\b)|remained|were\s+left(?!\s+out\b)|remaining))\b",
    re.I,
)
SHARED = re.compile(r"^\s*both\s+(?:used|ran|had|shared|use|run|have|share)\s+the\s+same\b", re.I)
CONTEXT = re.compile(r"\b(?:separate|another|control|additional|independent)\s+(?:control\s+)?(?:test|study|experiment|trial|comparison)\b|\bin a control\b", re.I)
WEAK_SUBJECT = re.compile(r"^\s*(?:then\s+)?(?:we\s+let\s+it|it)\s+(?:play\w*|generat\w*|produc\w*|collect\w*|creat\w*|train\w*)\b", re.I)
DATA = re.compile(r"\b(?:self[- ]play|train(?:ing|ed)?|data|targets?|labels?|dataset)\b", re.I)
FIXED_MODEL = re.compile(r"\b(?:model|network|engine|player|classifier|predictor|system)\s+(?:which|that)\s+we\s+fixed\b", re.I)


def remainder_counts(text):
    return {next(g for g in m.groups() if g).replace(",", "") for m in REMAINDER.finditer(text)}


def wording_checks(row):
    source = row.get("original", row["before"])
    target = row["after"]
    if source == target:
        return
    added = remainder_counts(target) - remainder_counts(source)
    if added:
        yield WORDING + "改后新增表示剩余的数量（" + "、".join(sorted(added)) + "）。核实原稿说的是实际用了多少，还是剩下多少。"
    if WEAK_SUBJECT.search(target) and not WEAK_SUBJECT.search(source) and DATA.search(source + " " + target):
        yield WORDING + "句首 it 与数据来源有关。对照方法段，核实生成数据和接受训练的分别是谁。"
    if SHARED.search(target) and not SHARED.search(source) and not CONTEXT.search(target):
        yield WORDING + "句首 Both 指哪两方？若换了对照实验，先说明这是一组新测试。"
    if FIXED_MODEL.search(target) and not FIXED_MODEL.search(source):
        yield WORDING + "which we fixed 可能被读成修理程序。核实原意是否为保持模型参数不变。"


def context_view(row, rows):
    """Resolve only the explicit neighbours. Adjacent ledger rows can be pages apart."""
    context = row.get("context")
    if not isinstance(context, dict) or set(context) != {"left", "right"}:
        raise ValueError("context 需提供 left 和 right，段落边界可用空字符串")

    def neighbour(side):
        item = context[side]
        if isinstance(item, str):
            return item, item
        if not isinstance(item, dict) or set(item) != {"ref"} or not isinstance(item["ref"], str):
            raise ValueError(side + " 应为原文或含 ref 的对象")
        key = item["ref"]
        if key == row["id"] or key not in rows:
            raise ValueError("邻句不能引用自己或不存在的编号 " + key)
        return rows[key]["before"], rows[key]["after"]

    left, right = neighbour("left"), neighbour("right")
    if not (left[0].strip() or right[0].strip()):
        raise ValueError("没有可用邻句时省略 context，不要虚构上下文")
    return {field: [left[i], row[field], right[i]] for i, field in enumerate(("before", "after"))}


def followup(row, view):
    """Bind an editor's reread to the actual text. No automated semantic verdict."""
    note = row["meaning"]
    if not isinstance(note, dict) or not all(isinstance(note.get(k), str) and note[k].strip()
                                            for k in ("risk", "intent", "suggestion")):
        raise ValueError("meaning 需提供 risk、intent 和 suggestion")
    if "repair" not in note:
        if "checked" in note:
            raise ValueError("记录 checked 前需要提供 repair")
        return {}
    if not isinstance(note["repair"], str) or not note["repair"].strip():
        raise ValueError("repair 应为有依据的最小修复句")
    if row.get("locked") or "verbatim" in row:
        return {"status": "protected"}
    if not view:
        return {"status": "missing_context"}
    facts = {key: value for key, value in note.items() if key != "checked"}
    snapshot = [row["id"], row.get("original"), row.get("protect"), row["context"], view, facts]
    key = hashlib.sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest()[:16]
    status = "pending"
    if "checked" in note:
        status = "reviewed" if note["checked"] == key else "stale"
    return {"status": status, "key": key}


def issues(row, state=None):
    before, after = row["before"], row["after"]
    if "meaning" in row and state != "reviewed":
        note = row["meaning"]
        yield "重大歧义　" + note["risk"]
        yield "需表达或确认的意思　" + note["intent"]
        yield "最小改法　" + note["suggestion"]
        if state:
            yield {
                "pending": "已记录最小修复，待确认本人写法和段落衔接。",
                "stale": "目标、邻句或修复依据已变，需重新连段复核。",
                "protected": "指定原话或锁定句仅提示，不得标为已修复。",
                "missing_context": "缺少邻句，无法记录连段复核。",
            }[state]
    if "verbatim" in row and row["verbatim"] != after:
        yield "与作者指定的原话不一致"
    if row.get("locked") and before != after:
        yield "锁定原文已改变"
    for name, regex in (("数值", NUMBER), ("引用", CITE), ("字母数字组合", MODEL)):
        a, b = regex.findall(before), regex.findall(after)
        if a == b:
            continue
        removed = "、".join((Counter(a)-Counter(b)).elements())
        added = "、".join((Counter(b)-Counter(a)).elements())
        if removed or added:
            yield name + (" 少了 " + removed if removed else "") + (" 新增 " + added if added else "")
        else:
            yield name + " 顺序变化"
    yield from wording_checks(row)
    for token in row.get("protect", []):
        if not before.count(token) or before.count(token) != after.count(token):
            yield "请核对 " + token


def diff(a, b):
    a, b = WORDS.findall(a), WORDS.findall(b)
    left, right = [], []
    for op, x, y, u, v in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        old, new = escape("".join(a[x:y])), escape("".join(b[u:v]))
        left.append(old if op == "equal" else "<del>"+old+"</del>")
        right.append(new if op == "equal" else "<ins>"+new+"</ins>")
    return "".join(left), re.sub(r"\b(which)\b", r"<mark>\1</mark>", "".join(right), flags=re.I)


HEAD = """<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>论文改句对照</title><style>
body{background:#f7f8f6;color:#203a38;font:16px/1.55 system-ui;margin:0 auto;padding:0 4vw 6em;max-width:1140px}
header{background:#f7f8f6;position:sticky;top:0;padding:1em 0;border-bottom:1px solid #bbc9c7}
h1{font-size:1.3em;margin:0 0 .5em} small{color:#546969;font-weight:400}
input,select{background:white;color:inherit;font:inherit;padding:.3em .6em;max-width:90%;border-radius:6px;border:1px solid #bbc9c7}
article{padding:1em 1.3em;margin:1em 0;border:1px solid #dce4e1;background:white;border-radius:10px;scroll-margin-top:9em}
section{display:grid;grid-template-columns:1fr 1fr;gap:1.5em;overflow-wrap:anywhere}
p{white-space:pre-wrap;font:1.11em/1.52 Georgia,serif;margin:.3em 0} aside{font-size:.9em;color:#8c461c;overflow-wrap:anywhere}aside:empty{display:none}article[data-tags~=meaning] aside{padding:.8em;border-left:3px solid #a1461e;background:#fff8f2}
.context{margin:.7em 0;border-top:1px solid #e0e7e5;padding-top:.6em;color:#546969}
.context strong{font-weight:normal;background:#e4effb;color:#173750}
details,summary{overflow-wrap:anywhere}summary{cursor:pointer}
.checked{margin:.6em 0;color:#165b48;background:#edf8f1;padding:.55em .8em}
ins{background:#d1f3e2;text-decoration:none}del{background:#fbe8e5;text-decoration:none}mark{background:#ffea9d}
@media(max-width:680px){section{grid-template-columns:auto;gap:.5em}header{position:static}}
</style><header><h1>改句对照　<small id="count"></small></h1>
<input id="q" type="search" aria-label="搜索" placeholder="搜编号、页码、词或改法">
<select id="type" aria-label="筛选"><option value="all">全部片段</option><option value="edit">有改动</option>
<option value="context">连读上下文</option><option value="reviewed">已复核修复</option><option value="wording">核对原意</option><option value="meaning">重大歧义待核</option><option value="warn">需要核对</option><option value="own">指定原话或锁定</option></select>
<small>　粉色为原句差异，绿色为新写法，黄色为 which</small></header>"""
END = """<script>
const query=document.querySelector('#q'), filter=document.querySelector('#type');
function show(){let n=0;for(const row of document.querySelectorAll('article')){
 row.hidden=!row.dataset.tags.split(' ').includes(filter.value)||!row.textContent.toLowerCase().includes(query.value.trim().toLowerCase());
 if(!row.hidden)n++;
}document.querySelector('#count').textContent=n+' 处';}
query.oninput=filter.onchange=show;show();
</script></html>"""


def read_through(view):
    def passage(kind, title):
        left, focus, right = map(escape, view[kind])
        text = " ".join(part for part in (left, "<strong>"+focus+"</strong>", right) if part)
        return "<small>" + title + "</small><p>" + text + "</p>"
    return ('<details class="context" open><summary>连读上下文<small>　浅蓝仅标出正在读的句子</small></summary>'
            + passage("before", "原段摘录") + passage("after", "放回段落后") + "</details>")


def article(row, warnings, view, state):
    old, new = diff(row["before"], row["after"])
    tags = ["all"]
    if row["before"] != row["after"]:
        tags.append("edit")
    if "meaning" in row and state != "reviewed":
        tags.append("meaning")
    if any(w.startswith(WORDING) for w in warnings):
        tags.append("wording")
    if warnings:
        tags.append("warn")
    if row.get("locked") or "verbatim" in row:
        tags.append("own")
    original = ""
    if row.get("original") and row["original"] != row["before"]:
        original = "<details><summary>查看最初原文</summary><p>" + escape(row["original"]) + "</p></details>"
    extra = ""
    if view:
        tags.append("context")
        extra = read_through(view)
    if "repair" in row.get("meaning", {}):
        note = row["meaning"]
        if state == "reviewed":
            tags.append("reviewed")
            extra += ('<div class="checked">已复核修复 · ' + escape(note["risk"])
                      + '<br>原意　' + escape(note["intent"]) + '</div>')
        extra += '<details><summary>最小修复句</summary><p>' + escape(note["repair"]) + '</p></details>'
    label = " · ".join(str(row[key]) for key in ("id", "page", "source", "note") if row.get(key))
    return (f'<article data-tags="{" ".join(tags)}"><b>{escape(label)}</b>{original}'
            f'<section><div><small>本轮改前</small><p>{old}</p></div><div><small>改后</small><p>{new}</p></div></section>'
            f'{extra}<aside>{"<br>".join(map(escape, warnings))}</aside></article>')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("--html", type=Path)
    args = p.parse_args()
    rows = json.loads(args.ledger.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("需要非空的 JSON 数组")
    by_id, findings, changed = {}, {}, 0
    for n, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) and row[k].strip()
                                                for k in ("id", "before", "after")):
            raise ValueError(f"第 {n} 项需要字符串 id、before 和 after")
        if "original" in row and (not isinstance(row["original"], str) or not row["original"].strip()):
            raise ValueError(f"第 {n} 项的 original 应为非空原文")
        key = row["id"]
        if key in by_id:
            raise ValueError("重复编号 " + key)
        if not isinstance(row.get("protect", []), list) or not all(isinstance(t, str) and t for t in row.get("protect", [])):
            raise ValueError("protect 应为非空字符串组成的数组")
        by_id[key] = row
        changed += int(row["before"] != row["after"])
    views, checks = {}, {}
    for key, row in by_id.items():
        if "context" in row:
            views[key] = context_view(row, by_id)
        if "meaning" in row:
            follow = followup(row, views.get(key))
            if follow:
                checks[key] = follow
        check = list(issues(row, checks.get(key, {}).get("status")))
        if check:
            findings[key] = check
    if args.html:
        with args.html.open("x", encoding="utf-8") as f:
            f.write(HEAD)
            for key, row in by_id.items():
                f.write(article(row, findings.get(key, []), views.get(key), checks.get(key, {}).get("status")))
            f.write(END)
    result = dict(total=len(rows), changed=changed, review=findings)
    if views:
        result["context"] = views
    if checks:
        result["recheck"] = checks
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if findings else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
