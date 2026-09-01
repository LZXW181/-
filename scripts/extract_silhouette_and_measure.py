"""
第 2.5 批：抠 5 人红色剪影 + 测算 i-projector / i-pencil 居中参数
"""
import os, sys
from PIL import Image
import re

ROOT = r"D:\MiMo\Code\WorkWeb\red-platform"
PNG_SRC = r"C:\Users\LENOVO\.workbuddy\clipboard-images\clipboard-2026-09-01T08-35-42-205Z-76ffc06a.png"
PNG_OUT = os.path.join(ROOT, "public", "img", "hongsilhouette.png")

# ── 1) 抠图：白底→透明 ───────────────────────────────────────────────
img = Image.open(PNG_SRC).convert("RGBA")
px = img.load()
W, H = img.size
print(f"抠图源: {W}x{H}")
for y in range(H):
    for x in range(W):
        r, g, b, a = px[x, y]
        # 灰度 = min(R,G,B)（白色三通道都大）
        whiteness = min(r, g, b)
        if whiteness >= 235:
            px[x, y] = (255, 255, 255, 0)
        elif whiteness >= 180:
            # 边缘过渡：whiteness 越大越透明
            alpha = int(255 * (1 - (whiteness - 180) / 55))
            px[x, y] = (r, g, b, alpha)
        else:
            # 主体：完全不透明
            px[x, y] = (r, g, b, 255)
img.save(PNG_OUT, optimize=True)
size = os.path.getsize(PNG_OUT)
print(f"✅ 抠图完成: {PNG_OUT} ({size/1024:.1f} KB)")

# 检查抠图结果
img2 = Image.open(PNG_OUT).convert("RGBA")
alpha = img2.split()[-1]
bbox = alpha.getbbox()
print(f"   主体包围盒: {bbox}  宽={bbox[2]-bbox[0]} 高={bbox[3]-bbox[1]}")

# ── 2) 测算 i-projector / i-pencil 包围盒 ────────────────────────────
def bbox_of_paths(svg_block):
    """从内联 svg 片段里提取所有 path/rect/circle 的包围盒"""
    minx, miny, maxx, maxy = 1e9, 1e9, -1e9, -1e9

    def upd(x, y):
        nonlocal minx, miny, maxx, maxy
        minx = min(minx, x); miny = min(miny, y)
        maxx = max(maxx, x); maxy = max(maxy, y)

    # rect: x,y,w,h
    for m in re.finditer(r'<rect[^>]*x="([\d\.\-]+)"\s+y="([\d\.\-]+)"\s+width="([\d\.]+)"\s+height="([\d\.]+)"', svg_block):
        x, y, w, h = map(float, m.groups())
        upd(x, y); upd(x+w, y+h)

    # circle: cx,cy,r
    for m in re.finditer(r'<circle[^>]*cx="([\d\.\-]+)"\s+cy="([\d\.\-]+)"\s+r="([\d\.]+)"', svg_block):
        cx, cy, r = map(float, m.groups())
        upd(cx-r, cy-r); upd(cx+r, cy+r)

    # path: 简单处理——用 path d 中的数字估算（不精确）
    # 我们手动列出关键 path 的 M/L 端点
    for m in re.finditer(r'<path[^>]*d="([^"]+)"', svg_block):
        d = m.group(1)
        nums = re.findall(r'-?[\d]+\.?\d*', d)
        if len(nums) < 4:
            continue
        # 两两配对作为 (x, y) 端点估算
        coords = [float(n) for n in nums]
        for i in range(0, len(coords) - 1, 2):
            upd(coords[i], coords[i+1])
    return (minx, miny, maxx, maxy)

# 当前 sprite 块
current_sprite = """
<symbol id="i-projector" viewBox="0 0 24 24">
  <g transform="translate(-1 1)">
    <circle cx="8" cy="5.2" r="2.9"/><circle cx="8" cy="5.2" r="0.9"/>
    <rect x="3.6" y="9.4" width="11.2" height="8.2" rx="1.6"/>
    <path d="M14.8 11.4 L18.6 10.2 L18.6 16.8 L14.8 15.6 Z"/>
    <path d="M19.6 11.6 L22.4 10.2 M19.6 15.4 L22.4 16.8"/>
    <path d="M5.8 17.6 V19.6 M12.6 17.6 V19.6"/>
  </g>
</symbol>
<symbol id="i-pencil" viewBox="0 0 24 24">
  <g transform="translate(0 1.3)">
    <rect x="2.6" y="3.8" width="9.8" height="14.4" rx="1.5"/>
    <path d="M5 7.8 H10 M5 11.2 H10 M5 14.6 H8"/>
    <g transform="rotate(15 17.4 12)">
      <rect x="16.2" y="2.6" width="2.6" height="2.3" rx="0.7"/>
      <rect x="16.4" y="4.7" width="2.2" height="10.6"/>
      <path d="M16.4 15.3 L18.6 15.3 L17.5 18.6 Z"/>
    </g>
  </g>
</symbol>
"""

# 测算每个 symbol 当前的包围盒（含 g transform）
def calc_with_transform(block, tx, ty):
    # 简化：直接算 g 内子元素包围盒，加 transform 平移
    inner = re.sub(r'<g\s+transform="[^"]+">\s*', '', block, count=1)
    inner = re.sub(r'\s*</g>\s*$', '', inner, count=1)
    # 对 path 内的 rotate / translate 再做手动处理太复杂
    # 这里给一个粗略值：取内层 rect/circle/path 数字 max/min
    return bbox_of_paths(inner)

for sym in ['i-projector', 'i-pencil']:
    # 提取单个 symbol 块
    m = re.search(rf'<symbol id="{sym}"[^>]*>(.*?)</symbol>', current_sprite, re.DOTALL)
    block = m.group(1)
    # 提取 g transform
    m2 = re.search(r'<g\s+transform="translate\(\s*([\d\.\-]+)\s+([\d\.\-]+)\s*\)"', block)
    if m2:
        tx, ty = float(m2.group(1)), float(m2.group(2))
    else:
        tx, ty = 0, 0
    inner = re.sub(r'<g\s+transform="translate\([^)]+\)">\s*', '', block, count=1)
    inner = re.sub(r'\s*</g>\s*$', '', inner, count=1)
    bb = bbox_of_paths(inner)
    cx = (bb[0] + bb[2]) / 2 + tx
    cy = (bb[1] + bb[3]) / 2 + ty
    print(f"{sym}: 包围盒 {bb}  中心({cx:.2f},{cy:.2f})  目标 (12,12)  差(Δx={12-cx:+.2f}, Δy={12-cy:+.2f})")
