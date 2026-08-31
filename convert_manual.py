# -*- coding: utf-8 -*-
"""
将《红色教育数字平台·实现指导手册.html》转换为结构一致的 Markdown 版本。
处理手册专属样式：callout / codebox / term / tree / figure(真实截图或抽取svg) /
steps / chk / two / palette / 表格 / 标题层级，并自动从 nav 生成目录。
"""
import os, re, html
from bs4 import BeautifulSoup, NavigableString, Tag

SRC = r"D:\MiMo\Code\WorkWeb\red-platform\红色教育数字平台-实现指导手册.html"
OUT = r"D:\MiMo\Code\WorkWeb\red-platform\红色教育数字平台-实现指导手册.md"
ASSETS = r"D:\MiMo\Code\WorkWeb\red-platform\manual-assets"
os.makedirs(ASSETS, exist_ok=True)

with open(SRC, encoding="utf-8") as f:
    soup = BeautifulSoup(f.read(), "html.parser")

# 移除无关注释/样式/脚本
for t in soup(["style", "script"]):
    t.decompose()

fig_counter = {"n": 0}

# ---------- 行内渲染 ----------
def inline(node):
    """把节点渲染成 markdown 行内文本，<br> 变成换行符。"""
    if node is None:
        return ""
    if isinstance(node, NavigableString):
        return str(node)
    if node.name is None:
        return ""
    name = node.name
    if name in ("br",):
        return "\n"
    if name in ("a",):
        txt = inline_children(node)
        href = node.get("href", "")
        if href and href != txt:
            return f"[{txt}]({href})"
        return txt
    if name in ("strong", "b"):
        return f"**{inline_children(node)}**"
    if name in ("em", "i"):
        return f"*{inline_children(node)}*"
    if name == "code":
        return f"`{node.get_text()}`"
    if name in ("span", "font", "small", "sub", "sup"):
        return inline_children(node)
    # 默认当作行内递归
    return inline_children(node)

def inline_children(node):
    return "".join(inline(c) for c in node.children)

def clean(s):
    # 折叠多余空白，去掉首尾空白；保留内部换行(用于 hard break)
    s = s.replace("\r", "")
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n[ \t]+", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip("\n")

# ---------- 块级渲染 ----------
def render_block(node):
    """返回该节点的 markdown 块字符串(可能多行)，或空串。"""
    if node is None or isinstance(node, NavigableString):
        return ""
    if not isinstance(node, Tag):
        return ""
    cls = node.get("class", []) or []
    clss = " ".join(cls)

    # 标题
    if node.name == "h2" and "chapter" in clss:
        chnum = node.find("span", class_="chnum")
        num = chnum.get_text(strip=True) if chnum else ""
        rest = node.get_text()
        if num:
            rest = rest.replace(num, "", 1).strip()
        return f"## 第 {num} 章 · {rest}"
    if node.name == "h2":
        return f"## {node.get_text(strip=True)}"
    if node.name == "h3":
        return f"### {node.get_text(strip=True)}"
    if node.name == "h4":
        return f"#### {node.get_text(strip=True)}"

    # 段落
    if node.name == "p":
        txt = inline_children(node)
        if not txt.strip():
            return ""
        # 行内换行 -> 两空格硬换行
        txt = txt.replace("\n", "  \n")
        return clean(txt)

    # 分隔线
    if node.name == "hr":
        return "---"

    # 列表
    if node.name in ("ul", "ol"):
        return render_list(node)

    # 表格
    if node.name == "table":
        return render_table(node)

    # 图片（独立）
    if node.name == "img":
        return f"![{node.get('alt','')}]({node.get('src','')})"

    # figure
    if node.name == "figure" and "fig" in clss:
        return render_figure(node)

    # callout
    if "callout" in clss:
        return render_callout(node, clss)

    # codebox
    if "codebox" in clss:
        return render_codebox(node)

    # term
    if "term" in clss:
        return render_term(node)

    # tree
    if "tree" in clss:
        return f"```text\n{clean(node.get_text())}\n```"

    # steps (ol 定制，但标签是 ol)
    if "steps" in clss:
        return render_list(node)

    # chk (ul 定制)
    if "chk" in clss:
        return render_list(node)

    # two (两栏容器)
    if "two" in clss:
        return render_children_blocks(node)

    # palette (色板)
    if "palette" in clss:
        return render_palette(node)

    # 其它 div / section / 容器：递归渲染子块
    return render_children_blocks(node)


def render_children_blocks(node):
    out = []
    for c in node.children:
        if isinstance(c, NavigableString):
            continue
        if not isinstance(c, Tag):
            continue
        b = render_block(c)
        if b:
            out.append(b)
    return "\n\n".join(out)


def render_list(node):
    items = []
    for li in node.find_all("li", recursive=False):
        items.append(li)
    ordered = (node.name == "ol")
    chk = "chk" in (node.get("class", []) or [])
    lines = []
    for i, li in enumerate(items, 1):
        txt = inline_children(li)
        txt = txt.replace("\n", "  \n")
        txt = clean(txt)
        if chk:
            lines.append(f"- [ ] {txt}")
        elif ordered:
            lines.append(f"{i}. {txt}")
        else:
            lines.append(f"- {txt}")
    return "\n".join(lines)


def render_table(node):
    rows = node.find_all("tr")
    if not rows:
        return ""
    def cells(tr):
        return [clean(inline_children(td)) for td in tr.find_all(["th", "td"])]
    header = cells(rows[0])
    out = ["| " + " | ".join(header) + " |",
           "| " + " | ".join(["---"] * len(header)) + " |"]
    for tr in rows[1:]:
        out.append("| " + " | ".join(cells(tr)) + " |")
    return "\n".join(out)


def render_figure(node):
    capt = node.find("figcaption")
    capt_txt = clean(inline_children(capt)) if capt else ""
    # 真实截图
    shot = node.find("img", class_="shot")
    if shot is not None:
        alt = shot.get("alt", "")
        src = shot.get("src", "")
        block = f"![{alt}]({src})"
        if capt_txt:
            block += f"\n\n*{capt_txt}*"
        return block
    # 内联 svg -> 抽取成独立文件
    svg = node.find("svg")
    if svg is not None:
        fig_counter["n"] += 1
        fn = f"fig-{fig_counter['n']:02d}.svg"
        path = os.path.join(ASSETS, fn)
        with open(path, "w", encoding="utf-8") as f:
            f.write(str(svg))
        block = f"![{capt_txt or '图示'}](manual-assets/{fn})"
        if capt_txt:
            block += f"\n\n*{capt_txt}*"
        return block
    # 浏览器 mock（无法在 md 渲染）-> 仅保留说明
    if node.find(class_="browser") is not None:
        note = "> 📐 **页面结构示意图**：本图在 HTML 版中为可视化重建图，Markdown 版以文字说明。完整可视化请打开 HTML 手册或查看 `manual-assets/01-home.jpg`。"
        if capt_txt:
            note += f"\n>\n> {capt_txt}"
        return note
    if capt_txt:
        return f"*（图）{capt_txt}*"
    return ""


CALLOUT_LABEL = {
    "tip": "💡 提示",
    "warn": "⚠️ 注意",
    "danger": "🚫 警告",
    "note": "📌 说明",
}

def render_callout(node, clss):
    ctype = "note"
    for k in ("tip", "warn", "danger", "note"):
        if k in clss:
            ctype = k
            break
    # 内容在内部 div（也可能直接是文本）
    inner = node.find("div")
    if inner is not None:
        body = inline_children(inner)
    else:
        body = inline_children(node)
    body = body.replace("\n", "\n")
    body = clean(body)
    label = CALLOUT_LABEL.get(ctype, "📌 说明")
    # 多行 blockquote
    lines = body.split("\n")
    quoted = "\n".join(f"> {ln}" for ln in lines)
    return f"> **{label}**\n{quoted}"


def detect_lang(label, fallback=""):
    label_l = (label or "").lower()
    if "powershell" in label_l:
        return "powershell"
    if "yaml" in label_l or label_l.endswith(".yml"):
        return "yaml"
    if "node" in label_l:
        return "js"
    if "bash" in label_l or "shell" in label_l:
        return "bash"
    # 从 label / fallback 任意位置提取 *.ext
    cand = f"{label} {fallback}"
    m = re.search(r"([\w./-]+)\.([A-Za-z0-9]+)", cand)
    if m:
        ext = m.group(2).lower()
        return {"js": "js", "json": "json", "html": "html", "htm": "html",
                "css": "css", "py": "python", "sql": "sql", "xml": "xml",
                "md": "markdown", "yml": "yaml", "yaml": "yaml",
                "sh": "bash", "txt": "text", "cpp": "cpp", "c": "c",
                "java": "java", "go": "go", "ts": "ts", "ps1": "powershell",
                "bat": "batch", "cmd": "batch"}.get(ext, ext)
    return "text"


def guess_code_lang(code):
    """当无法从标题判断语言时，根据内容启发式猜测（仅用于美化高亮）。"""
    s = code.strip()
    if not s:
        return "text"
    # HTML
    if re.search(r"</?\w+[\s>]", s) and ("<img" in s or "<div" in s or "<a " in s or "</" in s):
        return "html"
    # CSS（含属性:值; 或 CSS 变量）
    if re.search(r"[.;]\s*$|background|margin|padding|color|display|grid|flex|--[\w-]+:", s) \
       and ("{" in s) and (":" in s):
        return "css"
    # JS
    if re.search(r"\b(const|let|var|function|require\(|=>|app\.|res\.|req\.|module\.exports|console\.|document\.|new URLSearchParams)\b", s):
        return "js"
    # JSON
    if re.search(r'^\s*[\{\[]', s) and ('":' in s or "':" in s):
        return "json"
    return "text"


def render_codebox(node):
    # 文件名 / 标签
    cb_head = node.find(class_="cb-head")
    tag = node.find("span", class_="tag")
    label = ""
    if cb_head is not None:
        label = clean(inline_children(cb_head))
    elif tag is not None:
        label = clean(inline_children(tag))
    pre = node.find("pre")
    code = clean(pre.get_text()) if pre is not None else ""
    lang = detect_lang(label, label)
    if lang == "text":
        lang = guess_code_lang(code)
    # 去掉 label 里多余标点后的纯文件名作 fallback
    fname = re.sub(r"^[●•\s]+", "", label)
    if lang == "text" and fname:
        lang = detect_lang("", fname)
    return f"```{lang}\n{code}\n```"


def render_term(node):
    t_head = node.find(class_="t-head")
    label = clean(inline_children(t_head)) if t_head is not None else ""
    pre = node.find("pre")
    code = clean(pre.get_text()) if pre is not None else ""
    lang = "powershell" if "powershell" in label.lower() else "bash"
    return f"```{lang}\n{code}\n```"


def render_palette(node):
    out = []
    for pal in node.find_all(class_="pal", recursive=False):
        sw = pal.find(class_="sw")
        color = sw.get("style", "") if sw else ""
        m = re.search(r"background:\s*([^;]+)", color)
        hexv = m.group(1).strip() if m else ""
        meta = pal.find(class_="meta")
        name = ""
        if meta is not None:
            b = meta.find("b")
            if b is not None:
                name = b.get_text(strip=True)
            sp = meta.find("span")
            if sp is not None and not hexv:
                hexv = sp.get_text(strip=True)
        out.append(f"- **{name}** — `{hexv}`")
    return "\n".join(out)


# ---------- 封面 ----------
def render_cover(cover):
    kicker = cover.find(class_="kicker")
    h1 = cover.find("h1")
    sub = cover.find(class_="sub")
    meta_divs = cover.find_all("div", recursive=False)
    metas = []
    for d in cover.select(".cover-meta div"):
        b = d.find("b")
        key = d.get_text().replace(b.get_text(), "").strip() if b else d.get_text(strip=True)
        val = b.get_text(strip=True) if b else ""
        metas.append(f"- **{key}**：{val}")
    title = inline_children(h1).replace("\n", " · ") if h1 else "红色教育数字平台 · 实现指导手册"
    title = clean(title)
    lines = [f"# {title}", ""]
    if kicker:
        lines.append(f"> {clean(inline_children(kicker))}")
        lines.append("")
    if sub:
        lines.append(clean(inline_children(sub)))
        lines.append("")
    if metas:
        lines += metas
    return "\n".join(lines)


# ---------- 生成目录 ----------
def build_toc(nav):
    items = []
    for a in nav.find_all("a", recursive=False):
        txt = clean(a.get_text())
        href = a.get("href", "")
        if "sub" in (a.get("class", []) or []):
            items.append(f"  - [{txt}](#{href.lstrip('#')})")
        else:
            items.append(f"- [{txt}](#{href.lstrip('#')})")
    return "## 目录\n\n" + "\n".join(items)


# ---------- 主流程 ----------
sidebar = soup.find("aside", class_="sidebar")
nav = sidebar.find("nav", id="toc") if sidebar else None
toc = build_toc(nav) if nav else ""

cover = soup.find("section", class_="cover")
cover_md = render_cover(cover) if cover else ""

main = soup.find("main", class_="content")
# wrap 区域包含所有正文
wrap = main.find("div", class_="wrap") if main else main
body_md = render_children_blocks(wrap) if wrap else render_children_blocks(main)

final = f"""> **本文档是《红色教育数字平台 · 实现指导手册》的 Markdown 版**，由 HTML 版自动转换而来，内容完全一致。代码、架构图（已抽取为 `manual-assets/fig-*.svg`）、真实页面截图（`manual-assets/*.jpg`）均保留，配套 `manual-assets/` 文件夹请与本文件一同保存。

{toc}

{cover_md}

---

{body_md}
"""

final = clean(final)
# 规整空行：连续 >=3 空行 -> 2 空行
final = re.sub(r"\n{3,}", "\n\n", final)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(final)

print("OK ->", OUT)
print("figures extracted:", fig_counter["n"])
print("size(bytes):", os.path.getsize(OUT))
