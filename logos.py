# -*- coding: utf-8 -*-
"""官方品牌图标：按墨迹包围盒归一化保证视觉体量一致，并按品牌色上色"""
import os
import numpy as np
from PIL import Image, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(BASE, 'logo')

# 品牌色。有色品牌用官方色；OpenAI / xAI / 月之暗面 / 智谱 的标识本身就是黑白单色，
# 在深色背景上按规范使用反白版本。
COLORS = {
    'claude':   (0xD9, 0x77, 0x57),   # Anthropic 珊瑚橙
    'deepseek': (0x57, 0x86, 0xFE),   # 鲸鱼蓝
    'gemini':   (0x8E, 0x75, 0xB2),   # Google Gemini 紫
    'qwen':     (0x61, 0x5C, 0xED),   # 通义千问紫
    'chatgpt':  (0xFA, 0xFB, 0xFF),   # OpenAI 黑白规范，深底反白
    'grok':     (0xF2, 0xF3, 0xF7),   # xAI 黑白规范
    'kimi':     (0xEF, 0xED, 0xF8),   # 月之暗面黑白规范，带极淡紫
    'glm':      (0xE9, 0xEF, 0xFA),   # 智谱黑白规范，带极淡蓝
}

# 各图标的光学微调（等墨迹尺寸下，笔画细的显得轻，实心的显得重）
OPTICAL = {
    'claude':   1.19,
    'deepseek': 1.07,
    'chatgpt':  1.02,
    'gemini':   1.00,
    'glm':      1.02,
    'grok':     1.02,
    'kimi':     0.89,
    'qwen':     1.02,
}

_cache = {}


def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _adapt(color, bg, need=92.0):
    """背景与品牌色明度太接近时，沿同色相向白提亮，直到能"站"出来"""
    if bg is None:
        return color
    lb = _lum(bg)
    if _lum(color) - lb >= need:
        return color
    t = 0.0
    while t < 0.34:
        c = tuple(min(255.0, c0 + (255.0 - c0) * t) for c0 in color)
        if _lum(c) - lb >= need:
            return tuple(int(round(v)) for v in c)
        t += 0.02
    return tuple(int(round(min(255.0, c0 + (255.0 - c0) * 0.34))) for c0 in color)


def _load(key):
    if key in _cache:
        return _cache[key]
    im = Image.open(os.path.join(DIR, f'{key}.png')).convert('RGBA')
    a = np.array(im)[..., 3]
    ys, xs = np.where(a > 8)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    _cache[key] = im
    return im


# 需要多亮才够跳。橙/紫这类与背景同色系的品牌，阈值单独抬高
NEED = {
    'claude': 108.0,   # 背景本身就是暖橙棕，同色相需要更强的明度差
}


def _tinted(key, bg=None):
    """把单色白图标替换成品牌色，形状完全不变；bg 用于明度自适应"""
    c = _adapt(COLORS.get(key, (255, 255, 255)), bg, NEED.get(key, 92.0))
    ck = f'{key}:{c}'
    if ck in _cache:
        return _cache[ck]
    im = _load(key)
    a = np.array(im)
    out = np.zeros_like(a)
    out[..., 0], out[..., 1], out[..., 2] = c
    out[..., 3] = a[..., 3]
    res = Image.fromarray(out, 'RGBA')
    _cache[ck] = res
    return res


def logo_ink_size(key, ink):
    """把墨迹最长边缩放到 ink * OPTICAL[key] 后返回对应尺寸"""
    im = _load(key)
    k = ink * OPTICAL.get(key, 1.0) / max(im.size)
    return im.size[0] * k, im.size[1] * k


def draw_logo(img, key, cx, cy, ink, alpha=240, bg=None):
    """以 (cx,cy) 为墨迹中心，最长边缩放到 ink 像素后合成到 img"""
    raw = COLORS.get(key, (255, 255, 255))
    need = NEED.get(key, 92.0)
    adapted = _adapt(raw, bg, need)
    shadow = abs(_lum(adapted) - _lum(raw)) > 6      # 被提亮过 → 背景同色系，需要一点暗衬分离

    im = _tinted(key, bg)
    k = ink * OPTICAL.get(key, 1.0) / max(im.size)
    w, h = max(int(round(im.size[0] * k)), 1), max(int(round(im.size[1] * k)), 1)
    im = im.resize((w, h), Image.LANCZOS)
    x, y = int(round(cx - w / 2)), int(round(cy - h / 2))

    if shadow:
        sh = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
        dark = Image.new('RGBA', (w, h), (14, 8, 6, 0))
        dark.putalpha(im.getchannel('A').point(lambda v: int(v * 0.50)))
        sh.alpha_composite(dark, (8, 10))
        sh = sh.filter(ImageFilter.GaussianBlur(3.2))
        img.alpha_composite(sh, (x - 8, y - 8))

    if alpha < 255:
        a = np.array(im)
        a[..., 3] = (a[..., 3].astype(np.float32) * alpha / 255.0).astype(np.uint8)
        im = Image.fromarray(a, 'RGBA')
    img.alpha_composite(im, (x, y))
