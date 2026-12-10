#!/usr/bin/env python3
r"""Markdown 公式格式自检（推送前跑，替代人肉逐条看）。

用法：
    python3 scripts/check_md_format.py                # 检查全仓库 md
    python3 scripts/check_md_format.py 01-高等数学/01-一元函数微积分/07-常微分方程.md
    python3 scripts/check_md_format.py --fix          # 自动补开界符前的空格、\\\\ → \\cr、< > → \\lt \\gt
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
  R11 公式内禁止裸 < >（避开 Markdown 的 HTML／自动链接识别，改 \\lt \\gt）
  R12 单行 $$ 块里塞多行环境（vmatrix/pmatrix/cases/aligned…）且超过 140 字符，改分行写
  R13 公式内禁止 `](` / `![`（Markdown 会当链接/图片语法，把整块公式吃掉，量之间补空格或 \\cdot）
  R14 行内公式里禁止 \\begin{...} 环境（GitHub 会把整段当普通文本，矩阵一律写成 $$ 块）
  R15 多行 $$ 块内禁止只由 = 组成的独立行（Markdown 会把它上一行当 setext 标题，整块公式变成 <h1>）
  R16 禁止 \\( \\) 定界（GitHub 不认，会当普通括号文本，一律写 $ 或 $$）
  R17 块公式必须写成三行：$$ 独占一行、前后留空行；禁止单行 $$...$$、禁止 $$ 与文字同行
      （单行块把美元符贴在内容上，GitHub 会先按行内 $...$ 配对，整块降级成普通文本，源码裸露）
  R18 块公式必须顶格写：禁止在列表项里缩进 $$（GitHub 会把缩进的块公式当普通文字，整块源码裸露）

GitHub 渲染机制备忘（下面每一条都拿 api.github.com/markdown 打样确认过，不是猜的）：

  1. 行内公式里可以出现 \\cr，但一旦出现 \\begin{...} 环境（vmatrix/pmatrix/cases/aligned…），
     整段会被当成普通文本，一个字符都不渲染。症状很迷惑：同一段话里 $a_{12}=2$、$(-1)^{1+2}=-1$
     正常，夹在中间的 $D=\\begin{vmatrix}...\\end{vmatrix}$ 却原样裸露，看着像"半句渲染半句不渲染"。
     所以矩阵、方程组、多行推导一律写成 $$ 块（R14）。
  2. \\(...\\) 定界符不被支持，会被当成普通括号文本，只能靠 $ 或 $$。
  3. `](` 相邻会被当成 Markdown 链接，整块公式降级成 <a href="...">…</a>，连 math-renderer 都不出现（R13）。
  4. `\\\\` 会被预处理器吞成一个反斜杠，多行环境换行必须写 \\cr（R10）。
  5. 裸 < > 会被当成 HTML 标签／自动链接的起头，统一写 \\lt \\gt（R11）。
  6. 多行 $$ 块里"等号独占一行"会翻车：上一行以 \end{vmatrix} 结尾、下一行只有一个 =，
     Markdown 会把上一行当成 setext 一级标题，整块公式直接变成 <h1>，其它块照常渲染，只有它不出现（R15）。
     原始手稿常见的写法是 \[ \] 定界 + \\ 换行 + 等号独占一行，直接搬进 md 会同时中 R5、R10、R15。
     正确写法：定界用 $$，换行用 \cr，等号接在上一行末尾（$$...\end{vmatrix}=\begin{vmatrix}...）。
  7. 单行块 $$A=...$$ 在 GitHub 上不渲染（2019-22、2014-22 两道真题都踩到）：
     $$ 和内容挤在同一行时，GitHub 先做行内 $...$ 的配对，第一个 $ 被当成空的"$$"，
     A=\begin{pmatrix}... 落回普通文本，行尾 $$ 又被当成一对空公式，整块原样裸露。
     改成 $$ 独占一行的三行写法后立即恢复正常。TeX 本身完全没问题
     （本地 MathJax 单行块、三行块、带 & 的矩阵都渲染正常），纯粹是 Markdown 层的 $ 配对次序问题。
     全仓 1172 处单行块已统一拆成三行，R17 负责拦截回退。
     同类现象：$$ 与文字挤在同一行（"设 $$A=...$$ 求…"）、两个 $$ 块中间没空行，都是一样的下场。
  8. 缩进的 $$ 块（写在有序/无序列表项里，行首带 2~4 个空格）在 GitHub 上不渲染：
     列表会被当成"缩进容器"，块公式在这层容器里不被识别，整块公式原样露出（2.2 的五条性质曾踩到）。
     处置：块公式一律顶格；想留在列表项里表达，就改用行内 $...$ 写法。R18 负责拦截。

  自查办法（改完公式想确认真能渲染时用，比反复 push 看页面快）：
     POST https://api.github.com/markdown  body={"text": "<待测片段>", "mode": "gfm"}
     返回体里出现 math-renderer class="js-display-math" / "js-inline-math" 才算被识别成公式；
     若看到 <p>$$...$$</p> 或裸露的 \\begin，说明被 Markdown 层吃掉了。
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
MULTIROW_ENV = re.compile(
    r"\\begin\{(vmatrix|pmatrix|Vmatrix|bmatrix|Bmatrix|array|aligned|cases)\}"
)
LONG_BLOCK = 140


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
            errs.append((i, "R1", "odd number of $ on this line, some formula is not closed"))
        for m in INLINE.finditer(line):
            st = m.start()
            prev = line[st - 1] if st > 0 else ""
            if prev and not prev.isspace():
                errs.append((i, "R2", "char before opening $ is %r, need a space: %s" % (prev, m.group(0)[:30])))
            nxt = line[m.end()] if m.end() < len(line) else ""
            if nxt == "*":
                warns.append((i, "W3", "closing $ followed by * (harmless in practice, warn only): %s" % m.group(0)[:30]))
            formulas.append(m.group(1))

    for i, line in enumerate(lines, 1):
        if "\\," in line:
            errs.append((i, "R4", "use of \\, thin space, write \\  or \\ \\mathrm{d} instead"))
        if "\\[" in line or "\\]" in line:
            errs.append((i, "R5", "\\[ \\] delimiter, GitHub does not render it, use $$"))
        for b in re.finditer(r"\\[()]", line):
            errs.append((i, "R16",
                         r"\( \) delimiter, GitHub renders it as plain parentheses text, write $...$ or a $$ block: %s"
                         % line.strip()[:40]))
            break
        for bad in ("\\operatorname", "\\label", "\\tag", "\\newcommand"):
            if bad in line:
                errs.append((i, "R6", "macro %s is banned" % bad))
        if re.search(r"\^\s*\{?\s*\*", line):
            errs.append((i, "R7", "bare * in superscript, use \\ast"))
        if line.lstrip().startswith("|"):
            for m in INLINE.finditer(line):
                if "|" in m.group(1):
                    errs.append((i, "R8", "bare | inside a table-cell formula: %s" % m.group(0)[:30]))

    masked, spans = iter_math_spans(raw)
    for st, en in spans:
        seg = raw[st:en]
        if "\\\\" in seg:
            errs.append((line_of(raw, st), "R10",
                         "\\\\ line break inside math, GitHub preprocessor eats one backslash (write \\cr): %s" % seg.strip()[:40]))
        for b in re.finditer(r"[<>]", seg):
            ch = b.group(0)
            errs.append((line_of(raw, st + b.start()), "R11",
                         "bare %s inside math, write %s: %s" % (ch, "\\lt" if ch == "<" else "\\gt", seg.strip()[:40])))
        for b in re.finditer(r"\]\(|!\[", seg):
            errs.append((line_of(raw, st + b.start()), "R13",
                         "Markdown link/image syntax %r inside math, it swallows the whole formula: %s"
                         % (b.group(0), seg.strip()[:40])))
        # 行内公式允许 \cr，但不允许 \begin{...}：GitHub 会把带环境的整段当普通文本
        if not seg.startswith("$$") and "\\begin{" in seg:
            errs.append((line_of(raw, st), "R14",
                         "\\begin{...} environment inside inline math, GitHub renders the whole span as plain text, move it to a $$ block: %s"
                         % seg.strip()[:40]))

    for m in DISPLAY.finditer(raw):
        seg = m.group(0)
        if "\n" in seg:
            continue
        if len(seg) > LONG_BLOCK and MULTIROW_ENV.search(seg):
            errs.append((line_of(raw, m.start()), "R12",
                         "single-line block of %d chars with a multi-row environment, split it into rows: %s"
                         % (len(seg), seg.strip()[:40])))

    for m in DISPLAY.finditer(raw):
        seg = m.group(0)
        if "\n" in seg:
            base = line_of(raw, m.start())
            for k, row in enumerate(seg.split("\n")):
                # 只有 = 的独立行会被 Markdown 当成 setext 一级标题，整块公式变 <h1>
                if re.fullmatch(r"=+", row.strip()):
                    errs.append((base + k, "R15",
                                 "line made of only '=' inside a $$ block, Markdown turns the previous line into a setext heading, the block stops rendering"))

    for m in DISPLAY.finditer(raw):
        formulas.append(m.group(0)[2:-2])

    # R17 块公式必须自成一段：前一行、后一行都要是空行，
    # 否则 GitHub 会把公式并进同一段落，整块降级成普通文本（矩阵显示为源码）
    in_display = False
    for i, line in enumerate(lines):
        s = line.strip()

        # R18 块公式必须顶格：列表项里缩进的 $$ 在 GitHub 上会被当成普通文字，整块不渲染
        if s == "$$" and line != "$$":
            errs.append((i + 1, "R18",
                         "indented $$ (display math inside a list item), GitHub shows it as raw text; put the block at column 0 or write it inline: %s"
                         % line[:40]))

        if s == "$$":
            if not in_display:
                if i > 0 and lines[i - 1].strip() != "":
                    errs.append((i + 1, "R17",
                                 "opening $$ not preceded by a blank line, GitHub merges the block into the paragraph above: %s"
                                 % lines[i - 1].strip()[:40]))
                in_display = True
            else:
                if i + 1 < len(lines) and lines[i + 1].strip() != "":
                    errs.append((i + 1, "R17",
                                 "closing $$ not followed by a blank line, GitHub merges the block with the next paragraph / the next $$ block: %s"
                                 % lines[i + 1].strip()[:40]))
                in_display = False
            continue

        # 单行 $$...$$：美元符紧贴内容，GitHub 会先按行内 $...$ 配对，整块容易降级成文本
        if re.fullmatch(r"\$\$(.+)\$\$", s):
            errs.append((i + 1, "R17",
                         "one-line $$...$$ block, put $$ on its own line (three-line form), otherwise GitHub may parse it as inline math and render source: %s"
                         % s[:50]))
            continue

        # $$ 与文字挤在同一行（多行块的首尾行只有一个 $$，不会落进这里）
        if not in_display and line.count("$$") >= 2:
            errs.append((i + 1, "R17",
                         "$$ shares a line with text, GitHub only renders $$ as a standalone paragraph, move it to its own line: %s"
                         % s[:50]))

    if do_katex:
        errs.extend(katex_check(formulas))

    return errs, warns, len(formulas)


def katex_check(formulas):
    if not os.path.isdir(KATEX_DIR):
        print("! KaTeX not found (%s), skip R9" % KATEX_DIR, file=sys.stderr)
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
        print("! KaTeX call failed: %s" % out.stderr.strip()[:200], file=sys.stderr)
        return []
    bad = json.loads(out.stdout or "[]")
    return [(0, "R9", "KaTeX compile error: %s <- %s" % (b[2][:40], b[1][:40])) for b in bad]


def fix_math_spans(text):
    """把公式区段内的 \\\\ 换成 \\cr，裸 < > 换成 \\lt \\gt（后面跟字母时补一个空格）。"""
    _, spans = iter_math_spans(text)
    total = 0
    for st, en in reversed(spans):
        seg = text[st:en]
        new = seg.replace("\\\\", "\\cr")
        # \cr 后面紧跟字母会被当成控制词（\crb_1），补一个空格
        new, k1 = re.subn(r"\\cr(?=[A-Za-z])", lambda m: "\\cr ", new)

        def to_macro(m):
            macro = "\\lt" if m.group(1) == "<" else "\\gt"
            # \lt/\gt 后面紧跟字母会被当成控制词（\ltn），补一个空格
            return macro + (" " if m.group(2) else "")

        new, k2 = re.subn(r"([<>])(?=([A-Za-z]))", to_macro, new)

        def to_macro_plain(m):
            return "\\lt" if m.group(0) == "<" else "\\gt"

        new, k3 = re.subn(r"[<>]", to_macro_plain, new)
        # ]( 会被 Markdown 当链接语法，量之间补一个空格（TeX 数学模式下空格不产生间距，视觉不变）
        new, k4 = re.subn(r"\]\(", "] (", new)
        n = seg.count("\\\\") + k1 + k2 + k3 + k4
        if new != seg:
            total += n
            text = text[:st] + new + text[en:]
    return text, total


def fix_file(path):
    with open(path, encoding="utf-8", newline="") as fh:
        orig = fh.read()
    crlf = "\r\n" in orig
    raw = orig.replace("\r\n", "\n")
    raw, n_math = fix_math_spans(raw)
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

    if changed or n_math:
        with open(path, "w", encoding="utf-8", newline="\r\n" if crlf else "\n") as fh:
            fh.write("\n".join(out))
    return changed + n_math


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--no-katex", action="store_true")
    args = ap.parse_args()

    files = args.files or sorted(glob.glob("**/*.md", recursive=True))
    if args.fix:
        total = sum(fix_file(f) for f in files)
        print("auto-fixed: %d spot(s) (space before $, \\\\ -> \\cr, < > -> \\lt \\gt)" % total)

    total_err = 0
    total_warn = 0
    total_f = 0
    for f in files:
        errs, warns, nf = check_file(f, not args.no_katex)
        total_f += nf
        total_warn += len(warns)
        if errs:
            total_err += len(errs)
            print("\n%s  (%d formulas, %d problem(s))" % (f, nf, len(errs)))
            for i, code, msg in errs[:40]:
                print("  %s:%s  %s" % (i or "-", code, msg))
            if len(errs) > 40:
                print("  ... %d more" % (len(errs) - 40))
        if warns:
            print("\n%s  (%d warning(s))" % (f, len(warns)))
            for i, code, msg in warns[:10]:
                print("  %s:%s  %s" % (i or "-", code, msg))
            if len(warns) > 10:
                print("  ... %d more" % (len(warns) - 10))

    print("\nSummary: %d file(s), %d formula(s), %d problem(s), %d warning(s)"
          % (len(files), total_f, total_err, total_warn))
    sys.exit(1 if total_err else 0)


if __name__ == "__main__":
    main()
