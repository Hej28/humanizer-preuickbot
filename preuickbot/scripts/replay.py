#!/usr/bin/env python3
"""Save or replay byte-exact private revisions. Takes no filenames from the archive."""
import argparse
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lines(data):
    stream = io.BytesIO(data)
    while stream.tell() < len(data):
        yield stream.tell(), stream.readline()


def delta(src, dst):
    # Keep addresses of unchanged runs, including PDF streams. Store changed bytes separately.
    indices = {line: start for start, line in lines(src) if len(line) >= 9}
    literal, ops = bytearray(), []
    next_index = 0
    for _, line in lines(dst):
        if src.startswith(line, next_index):
            index = next_index
        else:
            index = indices.get(line)
        if index is None:
            which, pos = 1, len(literal)
            literal.extend(line)
        else:
            which, pos = 0, index
            next_index = index + len(line)
        if ops and ops[-1][0] == which and ops[-1][1] + ops[-1][2] == pos:
            ops[-1][2] += len(line)
        else:
            ops.append([which, pos, len(line)])
    return ops, literal


def freeze(source, archive, revisions):
    manifest = {"schema": 1, "base": sha(source), "steps": []}
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for i, filename in enumerate(revisions, 1):
            revised = filename.read_bytes()
            ops, payload = delta(source, revised)
            z.writestr(f"{i}.data", payload)
            manifest["steps"].append(dict(digest=sha(revised), length=len(revised), ops=ops))
            source = revised
            print(i, sha(source))
        z.writestr("index.json", json.dumps(manifest, separators=(",", ":")))


def restore(source, archive, output, step=None):
    with zipfile.ZipFile(archive) as z:
        meta = json.loads(z.read("index.json"))
        if meta["schema"] != 1:
            raise ValueError("不支持该存档版本")
        steps = meta["steps"]
        target = len(steps) if step is None else step
        if not 1 <= target <= len(steps):
            raise ValueError("指定的步骤不存在")
        digests = [meta["base"]] + [s["digest"] for s in steps]
        if sha(source) not in digests[:target+1]:
            raise ValueError("输入文件与此步骤或它之前的版本不一致。没有写入任何文件。")
        start = digests.index(sha(source))
        for i in range(start, target):
            info, data = steps[i], z.read(f"{i+1}.data")
            out = bytearray()
            for which, offset, length in info["ops"]:
                buf = (source, data)[which]
                if offset < 0 or length < 1 or offset + length > len(buf) or len(out)+length > info["length"]:
                    raise ValueError("存档中的范围无效")
                out.extend(buf[offset:offset+length])
            if len(out) != info["length"] or sha(out) != info["digest"]:
                raise ValueError(f"第 {i+1} 步未通过 SHA-256 校验")
            source = bytes(out)
    with output.open("xb") as f:
        f.write(source)
    print(target, sha(source))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    actions = p.add_subparsers(dest="action", required=True)
    for name in ("freeze", "restore"):
        a = actions.add_parser(name)
        a.add_argument("source", type=Path)
        a.add_argument("archive", type=Path)
        if name == "freeze":
            a.add_argument("revisions", nargs="+", type=Path)
        else:
            a.add_argument("output", type=Path)
            a.add_argument("--step", type=int)
    args = p.parse_args()
    source = args.source.read_bytes()
    if args.action == "freeze":
        for f in args.revisions:
            if not f.is_file():
                raise ValueError("缺少文件 " + str(f))
        freeze(source, args.archive, args.revisions)
    else:
        restore(source, args.archive, args.output, args.step)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, zipfile.BadZipFile) as exc:
        sys.exit(str(exc))
