#!/usr/bin/env python3
"""Find identical text that changed from unmarked to blue, for manual confirmation."""
import argparse
import hashlib
import re
import difflib
import json
import sys
from collections import defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
from blue_marks import inspect, pdfplumber


def read_columns(paper, meta, cols):
    result = defaultdict(list)
    positions = {p['paper_page']:p for p in meta['pages']}
    with pdfplumber.open(paper) as doc:
        for page_no, page in enumerate(doc.pages, 1):
            item = positions[page_no]
            boxes = [m['box'] for m in item['marks']]
            lines = defaultdict(list)
            for c in page.chars:
                mid = (c["x0"]+c["x1"])/2
                col = "single" if cols == 1 else ("L" if mid < page.bbox[0]+page.width/2 else "R")
                base = c["matrix"][-1] if c.get("matrix") else -c["bottom"]
                lines[(col, -round(base,1))].append(c)
            for (col,_), row in sorted(lines.items()):
                last = None
                for c in sorted(row,key=lambda c:c["x0"]):
                    x, y = (c["x0"]+c["x1"])/2, (c["top"]+c["bottom"])/2
                    marked = any(a-.25 <= x <= b+.25 and top <= y <= end for a,top,b,end in boxes)
                    text = c["text"]
                    if last is not None and c["x0"]-last > 1.5:
                        text = " " + text
                    for char in text:
                        result[page_no,col].append((char,marked,round(c['top'],1)))
                    last = c['x1']
                result[page_no,col].append((" ",False,0))
            page.close()
    return result


def squeeze(row):
    idx = [n for n,c in enumerate(row) if not c[0].isspace()]
    return idx, "".join(row[n][0] for n in idx)


def plain(run):
    return " ".join("".join(item[0] for item in run).split())


def compare(a,b,min_chars):
    ia,s = squeeze(a)
    ib,t = squeeze(b)
    aligned = {}
    for i,j,n in difflib.SequenceMatcher(None,s,t,autojunk=False).get_matching_blocks():
        aligned.update((j+k,i+k) for k in range(n))

    # Split mixed highlights between sentences, not at decimals, initials, or common abbreviations.
    starts = set()
    for j in range(1,len(t)):
        if t[j-1] not in ".?!" or ib[j] == ib[j-1]+1 or not (t[j].isupper() or t[j].isdigit()):
            continue
        context = plain(b[max(0,ib[j-1]-16):ib[j-1]+1])
        if not re.search(r"(?:^|\s)(?:[A-Z]|Fig|Eq|Dr|Prof|Mr|No|vs|al|e\.g|i\.e)\.$",context):
            starts.add(j)
    fragments=[]
    for j,index in enumerate(ib):
        if not b[index][1]:
            continue
        if not fragments or j != fragments[-1][1] or j in starts:
            fragments.append([j,j+1])
        else:
            fragments[-1][1]=j+1

    regions=[]
    for start,end in fragments:
        matched = [aligned.get(n) for n in range(start,end)]
        missing = any(i is None for i in matched)
        contiguous = not missing and matched[-1]-matched[0]+1 == len(matched)
        if not contiguous:
            group = "edited_or_moved"
        elif all(a[ia[i]][1] for i in matched):
            group = "previously_blue"
        elif any(a[ia[i]][1] for i in matched):
            group = "partial_overlap"
        else:
            group = "candidates"
        if group in ("edited_or_moved","partial_overlap"):
            # Retain exact subranges for review, but not a shared start word from the next sentence.
            pos=None
            for j in range(start,end+1):
                idx=aligned.get(j)
                valid=j<end and idx is not None and not a[ia[idx]][1]
                if pos is not None and (not valid or idx!=aligned[j-1]+1):
                    if j-pos>=min_chars:
                        piece=b[ib[pos]:ib[j-1]+1]
                        yield "candidates",dict(first_top=a[ia[aligned[pos]]][2],later_top=piece[0][2],text=plain(piece))
                    pos=None
                if valid and pos is None:
                    pos=j
        if regions and regions[-1][0]==group and regions[-1][2]==start:
            regions[-1][2]=end
        else:
            regions.append([group,start,end])
    for group,start,end in regions:
        piece=b[ib[start]:ib[end-1]+1]
        row=dict(later_top=piece[0][2],text=plain(piece))
        if group=="candidates":
            if end-start<min_chars:
                continue
            row["first_top"]=a[ia[aligned[start]]][2]
        yield group,row


def decision(display, warnings, confirmed=None):
    """A report alone cannot establish that an entire eligible sentence is new."""
    text = str(display or "").strip().replace(" ", "")
    if text in ("*", "*%"):
        return "stop_masked"
    if not re.fullmatch(r"[0-9]+(?:[.][0-9]+)?%", text) or float(text[:-1]) > 100:
        return "check_overview"
    if float(text[:-1]) <= 20:
        return "stop_threshold"
    if warnings:
        return "verify_pair"
    if confirmed is None:
        return "verify_new_sentences"
    if confirmed < 0:
        raise ValueError("新增句数不能为负数")
    return "ask_then_revise" if confirmed else "stop_no_new"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(args):
    extra = dict(candidates=[],edited_or_moved=[],previously_blue=[],partial_overlap=[],warnings=[])
    pairs = ((args.first_report,args.first_paper),(args.later_report,args.later_paper))
    a,b = [inspect(rep,doc,args.columns) for rep,doc in pairs]
    extra["versions"] = [dict(report_sha256=digest(rep),paper_sha256=digest(doc),overview=m["overview"])
                         for (rep,doc),m in zip(pairs,(a,b))]
    for label,meta in (("较早",a),("较晚",b)):
        if (meta.get("overview") or {}).get("display") in ("*","*%") or not meta['regions']:
            extra["warnings"].append(label+"报告缺少可比较的逐句标记或仅显示星号。不能据此判断新增或消失。")
        extra["warnings"].extend(label+"报告　"+v for v in meta["warnings"])
    if a['paper_pages'] != b['paper_pages']:
        extra['warnings'].append("页数不同，需按章节和句子重新定位。")
    if not extra["warnings"]:
        left = read_columns(args.first_paper,a,args.columns)
        right = read_columns(args.later_paper,b,args.columns)
        for key,arr in right.items():
            for group,row in compare(left.get(key,[]),arr,args.min_chars):
                extra[group].append(dict(paper_page=key[0],column=key[1],**row))
    for key in ("candidates","edited_or_moved","previously_blue","partial_overlap"):
        extra[key].sort(key=lambda item:(item["paper_page"],item["column"],item["later_top"]))
    extra["next"] = decision((b["overview"] or {}).get("display"),extra["warnings"],args.confirmed_new)
    if extra["next"] == "ask_then_revise":
        extra["style_choice"] = {
            "question": "这轮改稿用哪种写法？",
            "options": ["使用内置 HEJ 写法（推荐）", "重新学习你的写法"],
            "required": True,
            "before": "sample_questions_and_revision",
        }
    return extra


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("first_report","first_paper","later_report","later_paper"):
        p.add_argument(name,type=Path)
    p.add_argument("--columns",type=int,choices=[1,2],default=1)
    p.add_argument("--min-chars",type=int,default=8)
    p.add_argument("--confirmed-new",type=int,help="Manually verified, in-scope new sentences only")
    args=p.parse_args()
    if args.min_chars < 1 or (args.confirmed_new is not None and args.confirmed_new < 0):
        p.error("min-chars 必须为正数，confirmed-new 不能为负数")
    result=run(args)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    sys.exit(1 if result['warnings'] else 0)
