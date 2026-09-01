"""
精确测量 4 个模块图标的像素重心，返回需要的 translate 偏移。
做法：把 4 个图标渲染到大尺寸（10x viewBox = 240x240），用 PIL 算 alpha 重心。
"""
import subprocess, os, json
from pathlib import Path

ROOT = Path(r"D:\MiMo\Code\WorkWeb\red-platform")
DIAG = ROOT / "scripts" / "_diag_icons.html"

icons = [
    ("i-projector", 0),
    ("i-pencil", 1),
    ("i-frame", 2),
    ("i-satchel", 3),
]

# 诊断页：把 4 个图标放大渲染到 240x240，黑色填充
DIAG.write_text("""<!DOCTYPE html><html><head><meta charset="UTF-8"><style>
body { margin:0; padding:0; background:#FFC400; }
.wrap { display:flex; gap:0; }
.box { width:240px; height:240px; display:grid; place-items:center; background:#FFC400; }
svg { display:block; }
svg use { fill:#1E1B18; }
</style></head><body>
<svg width="0" height="0" style="position:absolute">
""" + "\n".join([
    open(ROOT / "public" / "index.html", encoding="utf-8").read().split('<symbol id="' + sid + '"')[1].split('</symbol>')[0]
    for sid, _ in icons
]).join(['', '']) + """
</svg>
<div class="wrap" id="w"></div>
<script>
const ids = """ + json.dumps([i[0] for i in icons]) + """;
const w = document.getElementById('w');
ids.forEach(id => {
  const box = document.createElement('div');
  box.className = 'box';
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('width', '220');
  svg.setAttribute('height', '220');
  const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
  use.setAttribute('href', '#' + id);
  use.setAttribute('fill', '#1E1B18');
  svg.appendChild(use);
  box.appendChild(svg);
  w.appendChild(box);
});
</script>
</body></html>
""", encoding="utf-8")
print(f"诊断页写入: {DIAG}")
