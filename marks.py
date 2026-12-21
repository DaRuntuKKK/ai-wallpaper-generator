# -*- coding: utf-8 -*-
"""统一的 AI 品牌标记：同一套笔画粗细与光学尺寸，各自取符号特征"""
import math
import numpy as np
from PIL import Image, ImageDraw

STROKE = 3.4
BOX = 46          # 统一外框，实际绘制在 46x46 内


def _bez(p0, p1, p2, n=18):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = map(lambda p: np.array(p, float), (p0, p1, p2))
    return p0 * (1 - t) ** 2 + p1 * 2 * (1 - t) * t + p2 * t ** 2


def mark_claude(d, cx, cy, c, s=1.0):
    """放射星芒：8 条射线，长短交错"""
    R, r = 21 * s, 8.0 * s
    for i in range(8):
        a = math.radians(i * 45 - 90)
        rr = R if i % 2 == 0 else R * 0.66
        d.line([cx + r * math.cos(a), cy + r * math.sin(a),
                cx + rr * math.cos(a), cy + rr * math.sin(a)],
               fill=c, width=int(STROKE * 1.15 * s), joint='curve')
        d.ellipse([cx + rr * math.cos(a) - STROKE * s / 2, cy + rr * math.sin(a) - STROKE * s / 2,
                   cx + rr * math.cos(a) + STROKE * s / 2, cy + rr * math.sin(a) + STROKE * s / 2], fill=c)


def mark_deepseek(d, cx, cy, c, s=1.0):
    """浪：两道错位弧线，呼应深海/鲸群"""
    w = int(STROKE * 1.15 * s)
    for dy, amp in ((-7.5, 8.5), (5.5, 8.5)):
        a = np.linspace(0, 1, 60)
        pts = [(cx + (x - 0.5) * 37 * s, cy + dy * s - amp * s * math.sin(x * math.pi)) for x in a]
        d.line(pts, fill=c, width=w, joint='curve')


def mark_chatgpt(d, cx, cy, c, s=1.0):
    """六角结：两个错位 30° 的六边形"""
    w = int(STROKE * s)
    for R, off in ((18.5, 0), (10.6, 30)):
        pts = [(cx + R * s * math.cos(math.radians(60 * i - 90 + off)),
                cy + R * s * math.sin(math.radians(60 * i - 90 + off))) for i in range(7)]
        d.line(pts, fill=c, width=w, joint='curve')


def mark_gemini(d, cx, cy, c, s=1.0):
    """四角星（内凹星形）"""
    t = np.linspace(0, 2 * math.pi, 200)
    A = 20.5 * s
    pts = [(cx + A * math.cos(x) ** 3, cy + A * math.sin(x) ** 3) for x in t]
    d.polygon(pts, fill=c)


def mark_glm(d, cx, cy, c, s=1.0):
    """Z 字标"""
    w = int(STROKE * 1.15 * s)
    k = 15 * s
    d.line([(cx - k, cy - k), (cx + k, cy - k), (cx - k, cy + k), (cx + k, cy + k)],
           fill=c, width=w, joint='curve')


def mark_grok(d, cx, cy, c, s=1.0):
    """斜杠 X：一长一短两道切口"""
    w = int(STROKE * 1.2 * s)
    k = 15 * s
    d.line([(cx - k, cy + k), (cx + k, cy - k)], fill=c, width=w)
    d.line([(cx - k, cy - k), (cx + 4.5 * s, cy + 4.5 * s)], fill=c, width=w)


def mark_kimi(d, cx, cy, c, s=1.0):
    """月牙：大圆减偏移小圆"""
    R = 19 * s
    off = 9.5 * s
    a = np.linspace(math.radians(-68), math.radians(68), 90)
    outer = [(cx + R * math.cos(t), cy + R * math.sin(t)) for t in a]
    r = R * 0.94
    inner = [(cx + off + r * math.cos(t), cy + r * math.sin(t)) for t in a[::-1]]
    d.polygon(outer + inner, fill=c)


def mark_qwen(d, cx, cy, c, s=1.0):
    """Q 字标：圆环 + 斜尾"""
    w = int(STROKE * 1.1 * s)
    R = 16 * s
    d.arc([cx - R, cy - R, cx + R, cy + R], start=-40, end=320, fill=c, width=w)
    d.line([(cx + 7 * s, cy + 7 * s), (cx + 17 * s, cy + 17 * s)], fill=c, width=w)


MARKS = {
    'claude': mark_claude, 'deepseek': mark_deepseek, 'chatgpt': mark_chatgpt,
    'gemini': mark_gemini, 'glm': mark_glm, 'grok': mark_grok,
    'kimi': mark_kimi, 'qwen': mark_qwen,
}


def draw_mark(img, name, x, y, color, size=BOX):
    """在 (x,y) 左上角画 46x46 的标记"""
    lay = Image.new('RGBA', (size + 8, size + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    MARKS[name](d, (size + 8) / 2, (size + 8) / 2, color, size / 46.0)
    img.alpha_composite(lay, (int(x) - 4, int(y) - 4))
