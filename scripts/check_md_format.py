#!/usr/bin/env python3
r"""Markdown 公式格式自检（推送前跑，替代人肉逐条看）。

用法：
    python3 scripts/check_md_format.py                # 检查全仓库 md
    python3 scripts/check_md_format.py 01-高等数学/01-一元函数微积分/07-常微分方程.md
    python3 scripts/check_md_format.py --fix          # 自动补开界符前的空格（只修能安全修的）
    python3 scripts/check_md_format.py --no-katex     # 跳过 KaTeX 编译（CI 无 node 时用）

退出码：0 全通过，1 有错误。

规则编号（报错里会带）：
  R1  行内 $ 必须成对（$$ 块已剔除后再数）
  R2  开界符 $ 前面必须是空白（中文、全角标点、引号、* 紧贴都会让公式不渲染）
  R3  闭界符 $ 后面紧跟 *（会被当成加粗标记吞掉）
  R4  禁止 \,
  R5  禁止 \[ \] 定界（GitHub 不认）
  R6  禁止 \operatorname \label \tag \newcommand
  R7  上标禁止裸 *（必须 \ast）
  R8  表格单元格里的 $...$ 内不能有裸 |
  R9  KaTeX 编译（throwOnError）
  R10 公式内禁止 \\\\ 换行（GitHub 预处理器会吞掉一个反斜杠，改 \\cr）
"""

import argparse
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

KATEX_DIR = os.environ.get("KATEX_DIR", "/home/user/.cache/kv/node_modules/katex")

DISPLAY = re.compile(r"\$\$(?:.|\n)*?\$\$")
INLINE = re.compile(r"(?<![$])\$(?![$])([^$\n]+?)\$(?!\$)")
CJK_OR_FULLWIDTH = re.compile(
    "[\u3000-\u303f\uff00-\uffef\u4e00-\u9fff\u2018\u2019\u201c\u201d\u0022\u0027*]"
)


def strip_display(text):
    return DISPLAY.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def mask_code_fences(text):
    """把 ``` 围栏内的内容替换成等长空格，保留偏移量，避免误判代码块。"""
    out = []
    in_fence = False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(" " * len(line))
            continue
        out.append(" " * len(line) if in_fence else line)
    return "".join(out)


def iter_math_spans(text):
    """返回所有 math 区段（$$ 块与行内 $...$）的 (start, end) 偏移。"""
    masked = mask_code_fences(text)
    spans = [m.span() for m in DISPLAY.finditer(masked)]
    spans += [m.span() for m in INLINE.finditer(masked)]
    return masked, sorted(spans)


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def check_file(path, do_katex):
    raw = open(path, encoding="utf-8").read()
    lines = raw.split("\n")
    flat = strip_display(raw).split("\n")
    errs = []
    warns = []
    formulas = []

    for i, line in enumerate(flat, 1):
        if line.count("$") % 2:
            errs.append((i, "R1", "本行 $ 个数为奇数，有公式没闭合"))
        for m in INLINE.finditer(line):
            st = m.start()
            prev = line[st - 1] if st > 0 else ""
            if prev and not prev.isspace():
                errs.append((i, "R2", "开界符前是 %r，需留空格：%s" % (prev, m.group(0)[:30])))
            nxt = line[m.end()] if m.end() < len(line) else ""
            if nxt == "*":
                warns.append((i, "W3", "闭界符后紧跟 *（实测不影响渲染，仅提示）：%s" % m.group(0)[:30]))
            formulas.append(m.group(1))

    for i, line in enumerate(lines, 1):
        if "\\," in line:
            errs.append((i, "R4", "用了 \\, 细空格，改 \\ 或 \\ \\mathrm{d}"))
        if "\\[" in line or "\\]" in line:
            errs.append((i, "R5", "\\[ \\] 定界，GitHub 不渲染，改 $$"))
        for bad in ("\\operatorname", "\\label", "\\tag", "\\newcommand"):
            if bad in line:
                errs.append((i, "R6", "禁用宏 %s" % bad))
        if re.search(r"\^\s*\{?\s*\*", line):
            errs.append((i, "R7", "上标用了裸 *，改 \\ast"))
        if line.lstrip().startswith("|"):
            for m in INLINE.finditer(line):
                if "|" in m.group(1):
                    errs.append((i, "R8", "表格单元格公式内含裸 |：%s" % m.group(0)[:30]))

    masked, spans = iter_math_spans(raw)
    for st, en in spans:
        seg = raw[st:en]
        if "\\\\" in seg:
            errs.append((line_of(raw, st), "R10",
                         "公式内用 \\\\ 换行，GitHub 预处理器会吞掉一个反斜杠（KaTeX 收到 \\0 报错），改 \\cr：%s" % seg.strip()[:40]))

    for m in DISPLAY.finditer(raw):
        formulas.append(m.group(0)[2:-2])

    if do_katex:
        errs.extend(katex_check(formulas))

    return errs, warns, len(formulas)


def katex_check(formulas):
    if not os.path.isdir(KATEX_DIR):
        print("! 找不到 KaTeX（%s），R9 跳过" % KATEX_DIR, file=sys.stderr)
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(formulas, fh, ensure_ascii=False)
        tmp = fh.name
    js = """
const katex=require(process.argv[1]);
const fs=require('fs');
const list=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
let bad=[];
list.forEach((t,i)=>{try{katex.renderToString(t,{throwOnError:true,displayMode:false})}catch(e){bad.push([i,t,e.message])}});
console.log(JSON.stringify(bad));
"""
    out = subprocess.run(
        ["node", "-e", js, KATEX_DIR, tmp], capture_output=True, text=True
    )
    os.unlink(tmp)
    if out.returncode:
        print("! KaTeX 调用失败：%s" % out.stderr.strip()[:200], file=sys.stderr)
        return []
    bad = json.loads(out.stdout or "[]")
    return [(0, "R9", "KaTeX 编译失败：%s ← %s" % (b[2][:40], b[1][:40])) for b in bad]


def convert_cr(text):
    """把公式区段内的 \\\\ 换成 \\cr（GitHub 预处理不会吞 \\c）。"""
    _, spans = iter_math_spans(text)
    total = 0
    for st, en in reversed(spans):
        seg = text[st:en]
        new = seg.replace("\\\\", "\\cr")
        # \cr 后面紧跟字母会被当成控制词（\crb_1），补一个空格
        new, k = re.subn(r"\\cr(?=[A-Za-z])", lambda m: "\\cr ", new)
        n1 = seg.count("\\\\")
        if new != seg:
            total += n1 + k
            text = text[:st] + new + text[en:]
    return text, total


def fix_file(path):
    raw = open(path, encoding="utf-8").read()
    raw, n_cr = convert_cr(raw)
    out = []
    changed = 0
    for line in raw.split("\n"):
        if "$$" in line:  # 含 $$ 的行不动，避免毁掉独立公式块
            out.append(line)
            continue
        new = line
        for m in reversed(list(INLINE.finditer(line))):
            st, en = m.start(), m.end()
            if st > 0 and not new[st - 1].isspace():
                new = new[:st] + " " + new[st:]
                en += 1
                changed += 1

        out.append(new)
    if changed or n_cr:
        open(path, "w", encoding="utf-8").write("\n".join(out))
    return changed + n_cr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--no-katex", action="store_true")
    args = ap.parse_args()

    files = args.files or sorted(glob.glob("**/*.md", recursive=True))
    if args.fix:
        total = sum(fix_file(f) for f in files)
        print("自动修复：%d 处（补空格 + 公式内 \\\\ → \\cr）" % total)

    total_err = 0
    total_f = 0
    for f in files:
        errs, warns, nf = check_file(f, not args.no_katex)
        total_f += nf
        if errs:
            total_err += len(errs)
            print("\n%s  (%d 公式, %d 问题)" % (f, nf, len(errs)))
            for i, code, msg in errs[:40]:
                print("  %s:%s  %s" % (i or "-", code, msg))
            if len(errs) > 40:
                print("  …… 还有 %d 条" % (len(errs) - 40))

    print("\n合计：%d 个文件，%d 个公式，%d 个问题" % (len(files), total_f, total_err))
    sys.exit(1 if total_err else 0)


if __name__ == "__main__":
    main()
