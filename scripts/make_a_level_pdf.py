#!/usr/bin/env python3
"""把 00-公式速查.md 里"A 级：保命公式"整段排成 A4 单页 PDF。

依赖：本机 chromium（headless 打印）、node + katex（离线包）。
用法：
    python3 scripts/make_a_level_pdf.py            # 用同目录 _config.txt
缺配置时自动生成模板并退出。
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

DEFAULT_CONFIG_TEXT = """# make_a_level_pdf_config.txt —— A 级保命公式单页 PDF 生成配置
# 每行 key = value，# 开头为注释

src_md        = 01-高等数学/00-总览与导航/00-公式速查.md
start_heading = ## A 级
end_heading   = ## B 级
out_pdf       = 01-高等数学/00-总览与导航/数学二-A级保命公式-一页打印.pdf

page_size  = A4
margin_mm  = 7
font_pt    = 8.4
math_scale = 0.84
title_pt   = 12.5
label_pt   = 9.0

short_max_chars  = 40
short_grid_cols  = 3

cjk_font   = Noto Serif CJK SC
katex_dir  = /home/user/.cache/kv/node_modules/katex
chromium   = /usr/local/bin/chromium
"""

NODE_RENDER = r"""
const katex = require(process.argv[2]);
const fs = require('fs');
const items = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const out = items.map(it => {
  try {
    return katex.renderToString(it.tex, {displayMode: !!it.display, throwOnError: true,
      strict: 'ignore', trust: true});
  } catch (e) {
    return '<span class="math-error">[KaTeX 错误] ' + String(it.tex).slice(0, 50) + '</span>';
  }
});
process.stdout.write(JSON.stringify(out));
"""

INLINE = re.compile(r"(?<![$])\$(?![$])([^$\n]+?)\$(?!\$)")


def load_config(path):
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(DEFAULT_CONFIG_TEXT)
        print("已生成配置模板：%s\n请检查后重新运行。" % path)
        sys.exit(0)
    cfg = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            cfg[k.strip()] = v.strip()
    return cfg


def slice_section(text, start_heading, end_heading):
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if l.startswith(start_heading)), None)
    if start is None:
        raise SystemExit("找不到起始标题：%s" % start_heading)
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].startswith(end_heading)), len(lines))
    return lines[start:end]


def parse(lines, cfg):
    """解析成块，同时收集所有公式（display 与 inline）。

    返回 (blocks, items)；blocks 中 math/inline 段用 items 的下标引用。
    """
    blocks = []
    items = []

    def add_math(tex, display):
        items.append({"tex": tex, "display": display})
        return len(items) - 1

    for raw in lines:
        line = raw.rstrip()
        if not line.strip() or line.startswith("## "):
            continue
        if line.startswith("$$") and line.endswith("$$") and len(line) > 4:
            for tex in split_formulas(line[2:-2].strip()):
                idx = add_math(tex, True)
                blocks.append(("math", idx, tex))
            continue
        if line.startswith("**") and line.endswith("**") and len(line) > 4:
            blocks.append(("label", segments(line[2:-2], add_math)))
            continue
        blocks.append(("para", segments(line, add_math)))
    return blocks, items


def segments(line, add_math):
    """把一行文本切成 (text|math) 段，去掉加粗标记。"""
    segs, pos = [], 0
    for m in INLINE.finditer(line):
        if m.start() > pos:
            segs.append(("text", line[pos:m.start()].replace("**", "")))
        segs.append(("math", add_math(m.group(1), False)))
        pos = m.end()
    if pos < len(line):
        segs.append(("text", line[pos:].replace("**", "")))
    return segs


def split_formulas(tex):
    """按顶层 \\quad / \\qquad 把一条 display 公式拆成若干独立公式。"""
    out, buf, depth, i = [], [], 0, 0
    seps = ("\\qquad", "\\quad")
    while i < len(tex):
        ch = tex[i]
        if ch == "\\":
            esc = tex[i:i + 7]
            if depth == 0 and any(esc.startswith(sep) for sep in seps):
                hit = "\\qquad" if esc.startswith("\\qquad") else "\\quad"
                out.append("".join(buf).strip())
                buf = []
                i += len(hit)
                continue
            buf.append(ch)
            i += 1
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        buf.append(ch)
        i += 1
    if "".join(buf).strip():
        out.append("".join(buf).strip())
    cleaned = []
    for x in out:
        x = x.strip().rstrip(",，;；").strip()
        if x:
            cleaned.append(x)
    return cleaned


def is_short(tex, cfg):
    """能否参与自动多列排布（过宽或结构太大的单独占一行）。"""
    if len(tex) > int(cfg["short_max_chars"]):
        return False
    for token in ("\\iint", "\\sum", "\\lim", "\\text"):
        if token in tex:
            return False
    return True


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(items, cfg):
    node = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    node.write(NODE_RENDER)
    node.close()
    data = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    json.dump(items, data, ensure_ascii=False)
    data.close()
    proc = subprocess.run(["node", node.name, cfg["katex_dir"], data.name],
                          capture_output=True, text=True)
    os.unlink(node.name)
    os.unlink(data.name)
    if proc.returncode:
        raise SystemExit("KaTeX 渲染失败：%s" % proc.stderr[:300])
    return json.loads(proc.stdout)


CSS = """
@page { size: %(page)s; margin: %(margin)smm; }
* { box-sizing: border-box; }
body { font-family: "%(font)s", serif; font-size: %(fs)spt; line-height: 1.22; margin: 0; }
h1 { font-size: %(tpt)spt; text-align: center; margin: 0 0 1pt 0; }
h2 { font-size: %(lpt)spt; margin: 3.2pt 0 1pt 0; border-bottom: 0.6pt solid #333;
     padding-bottom: 0.8pt; }
p  { margin: 0.8pt 0; }
.grid3 { display: flex; flex-wrap: wrap; column-gap: 5pt; row-gap: 0.5pt; }
.cell { flex: 0 0 auto; max-width: 33%%; padding: 0.3pt 0; }
.full { margin: 0.6pt 0; overflow: hidden; }
.katex { font-size: %(ms)sem !important; }
.katex-display { margin: 0.4pt 0 !important; }
.katex-display > .katex { text-align: left !important; }
.math-error { color: #b00; }
"""


def build(blocks, rendered, cfg):
    head = """<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="file://%s/dist/katex.min.css">
<style>%s</style></head><body>
<h1>数学二 · A 级保命公式（单页）</h1>
""" % (cfg["katex_dir"], CSS % dict(page=cfg["page_size"], margin=cfg["margin_mm"],
                                   font=cfg["cjk_font"], fs=cfg["font_pt"],
                                   tpt=cfg["title_pt"], lpt=cfg["label_pt"],
                                   cols=int(cfg["short_grid_cols"]),
                                   ms=cfg["math_scale"]))
    body, pending = [], []

    def flush():
        if pending:
            body.append('<div class="grid3">' +
                        "".join('<div class="cell">%s</div>' % h for h in pending) +
                        "</div>")
            pending.clear()

    for b in blocks:
        if b[0] == "math":
            html, tex = rendered[b[1]], b[2]
            if is_short(tex, cfg):
                pending.append(html)
            else:
                flush()
                body.append('<div class="full">%s</div>' % html)
        elif b[0] == "label":
            flush()
            parts = []
            for seg in b[1]:
                if seg[0] == "text":
                    parts.append(esc(seg[1]))
                else:
                    parts.append(rendered[seg[1]])
            body.append("<h2>%s</h2>" % "".join(parts))
        else:
            flush()
            parts = []
            for seg in b[1]:
                if seg[0] == "text":
                    parts.append(esc(seg[1]))
                else:
                    parts.append('<span class="im">%s</span>' % rendered[seg[1]])
            body.append("<p>%s</p>" % "".join(parts))
    flush()
    return head + "".join(body) + "</body></html>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join("scripts", "make_a_level_pdf_config.txt"))
    args = ap.parse_args()
    cfg = load_config(args.config)

    text = open(cfg["src_md"], encoding="utf-8").read()
    blocks, items = parse(slice_section(text, cfg["start_heading"], cfg["end_heading"]), cfg)
    rendered = render(items, cfg)
    html = build(blocks, rendered, cfg)

    hf = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    hf.write(html)
    hf.close()

    out_pdf = os.path.abspath(cfg["out_pdf"])
    subprocess.run([cfg["chromium"], "--headless=new", "--no-sandbox", "--disable-gpu",
                    "--allow-file-access-from-files", "--no-pdf-header-footer",
                    "--print-to-pdf=" + out_pdf, "file://" + hf.name],
                   capture_output=True, text=True)
    if not os.path.exists(out_pdf):
        raise SystemExit("chromium 未生成 PDF。")
    info = subprocess.run(["pdfinfo", out_pdf], capture_output=True, text=True).stdout
    pages = [l for l in info.split("\n") if l.startswith("Pages:")]
    print("%s  %s  （公式 %d 个，块 %d 个）" % (
        out_pdf, pages[0] if pages else "?", len(items), len(blocks)))


if __name__ == "__main__":
    main()
