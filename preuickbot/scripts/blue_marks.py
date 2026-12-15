#!/usr/bin/env python3
"""Extract candidate blue text from a searchable report PDF. Never edits a PDF."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    raise SystemExit("需要 pdfplumber。也可直接渲染报告，对照正文检查蓝色范围。")


def page_text(page):
    text = "".join(c["text"] for c in page.chars)
    return "".join(unicodedata.normalize("NFKC", text).split())


def geometry(page):
    return [(c["text"], c["fontname"], c["x0"], c["top"], c["size"]) for c in page.chars]


def same_layout(source, report):
    # Ignore the added report wrapper. A text match alone does not verify typography.
    if not source:
        return False
    for i, first in enumerate(report):
        if first[:2] != source[0][:2] or i + len(source) > len(report):
            continue
        if all(a[:2] == b[:2] and max(abs(x-y) for x,y in zip(a[2:], b[2:])) <= .1
               for a,b in zip(source, report[i:i+len(source)])):
            return True
    return False


def overview(page, n):
    text = " ".join((page.extract_text() or "").split())
    if "AI Writing Overview" not in text:
        return None
    value = re.search(r"(\*|\d{1,3}(?:\.\d+)?)\s*%\s+detected as AI\b", text, re.I)
    if value:
        note = re.search(r"scores below the (\d+)% threshold", text, re.I)
        return {"report_page": n, "display": value[1]+"%",
                "threshold_note": note[0] if note else None}


def blue(color):
    if not isinstance(color, (list, tuple)) or len(color) != 3:
        return False
    r, g, b = map(float, color)
    return b >= .50 and b - r >= .09 and b >= g - .025


def regions(page):
    for r in page.rects:
        if r.get("fill") and blue(r.get("non_stroking_color")) and 3 <= r["height"] <= 60:
            yield (r["x0"], r["top"], r["x1"], r["bottom"]), "fill"
    for ann in page.annots:
        info = ann.get("data", {})
        if getattr(info.get("Subtype"), "name", "") != "Highlight" or not blue(info.get("C")):
            continue
        pts = info.get("QuadPoints") or []
        if pts and len(pts) % 8 == 0 and not page.rotation and page.bbox[:2] == (0, 0):
            for i in range(0, len(pts), 8):
                xs, ys = pts[i:i+8:2], pts[i+1:i+8:2]
                yield (min(xs), page.height - max(ys), max(xs), page.height - min(ys)), "highlight"
        else:
            yield (ann["x0"], ann["top"], ann["x1"], ann["bottom"]), "check-annotation"


def get_segment(chars, box):
    x0, y0, x1, y1 = box
    selected = [c for c in chars if x0-.25 <= (c["x0"]+c["x1"])/2 <= x1+.25
                and y0 <= (c["top"]+c["bottom"])/2 <= y1]
    if not selected:
        return ""
    return pdfplumber.utils.extract_text(selected, x_tolerance=1.4, y_tolerance=2).strip()


def inspect(report, paper, columns):
    originals, layouts = {}, {}
    if paper:
        with pdfplumber.open(paper) as doc:
            for i, page in enumerate(doc.pages, 1):
                originals[i] = page_text(page)
                layouts[i] = geometry(page)
                page.close()
    result = {"paper_pages": len(originals) or None, "overview": None, "pages": [], "warnings": []}
    matched, count = [], 0
    with pdfplumber.open(report) as doc:
        for n, page in enumerate(doc.pages, 1):
            body = page_text(page)
            candidates = [i for i, text in originals.items() if len(text) >= 48 and text in body]
            origin = candidates[0] if len(candidates) == 1 else None
            if origin:
                matched.append(origin)
            if n <= 4 and not result["overview"] and not origin:
                result["overview"] = overview(page, n)
            layout = same_layout(layouts[origin], geometry(page)) if origin else None
            if layout is False:
                result["warnings"].append(f"原稿第 {origin} 页文字归一化后匹配，未确认字形位置一致。请检查重排或版本差异。")
            marks, seen = [], set()
            for box, kind in regions(page):
                bounds = tuple(round(float(x), 2) for x in box)
                if bounds in seen:
                    continue
                seen.add(bounds)
                mid = page.bbox[0] + page.width / 2
                col = "single" if columns == 1 else ("L" if box[2] <= mid else "R" if box[0] >= mid else "wide")
                text = get_segment(page.chars, box)
                if not text or "\n" in text or "(cid:" in text or kind == "check-annotation":
                    result["warnings"].append(f"报告第 {n} 页 {bounds} 需要看原图确认文字。")
                marks.append(dict(column=col, box=bounds, kind=kind, text=text))
            marks.sort(key=lambda m: (m["column"], m["box"][1], m["box"][0]))
            if marks and paper and not origin:
                result["warnings"].append(f"报告第 {n} 页不能唯一对应原稿。仅供查看，须核准版本和段落。")
            count += len(marks)
            if origin or marks:
                result["pages"].append(dict(report_page=n, paper_page=origin,
                                            glyph_layout_match=layout, marks=marks))
            page.close()
    if originals and sorted(matched) != list(originals):
        result["warnings"].append("原稿页未能逐一匹配。请检查版本、缺页、提取顺序或扫描页。")
    if not count and not (result["overview"] and result["overview"]["display"] == "*%"):
        result["warnings"].append("没有识别到支持的蓝色区域。请渲染检查，不代表检测结果为零。")
    result["regions"] = count
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    p.add_argument("--paper", type=Path)
    p.add_argument("--columns", type=int, choices=[1, 2], default=1)
    args = p.parse_args()
    result = inspect(args.report, args.paper, args.columns)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["warnings"]:
        print("请检查 JSON 中的 warnings。", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
