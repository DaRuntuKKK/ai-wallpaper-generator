# -*- coding: utf-8 -*-
"""AI 娘化立绘桌面壁纸生成器  1920x1080"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
from logos import draw_logo

W, H = 1920, 1080
BASE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(BASE, 'src'), os.path.join(BASE, 'out')
WINDIR = os.environ.get('WINDIR', r'C:\Windows')
FONTS = os.path.join(WINDIR, 'Fonts')
FONT_L = os.path.join(FONTS, 'segoeuil.ttf')
FONT_CN = os.path.join(FONTS, 'Dengl.ttf')
FONT_LB = os.path.join(FONTS, 'bahnschrift.ttf')
FONT_UI = os.path.join(BASE, 'fonts', 'Inter-var.ttf')

CAST = {
    # 拉丁名（按各家官方字标的大小写写法）/ 厂商 / 中文名 / 副标 / 主色(h,s,v)
    'claude':   ('Claude',   'ANTHROPIC',       '橙毛大小姐 · 小C', '理工系　规矩最多',  (0.075, 0.84, 0.68)),
    'deepseek': ('DeepSeek', '深度求索',         '鲸鱼娘 · 大肥鱼',  '夜港　摸鱼中',      (0.622, 0.78, 0.70)),
    'chatgpt':  ('ChatGPT',  'OPENAI',          '白龙娘',          '银鳞　稳稳接住你',  (0.752, 0.52, 0.60)),
    'gemini':   ('Gemini',   'GOOGLE DEEPMIND', '猫耳双子',         '四色光　常常降智',  (0.712, 0.66, 0.68)),
    'glm':      ('GLM',      '智谱 AI',          '狐狸娘',          '黑书　规矩很多',    (0.597, 0.40, 0.64)),
    'grok':     ('Grok',     'XAI',             '哥特斧娘',         '黑红　口无遮拦',    (0.966, 0.76, 0.66)),
    'kimi':     ('Kimi',     '月之暗面',         '月光少女',         '长文　慢慢读',      (0.812, 0.30, 0.50)),
    'qwen':     ('Qwen',     '阿里通义',         '古风折扇',         '蓝白　开源劳模',    (0.550, 0.66, 0.68)),
}


def ui_font(size, weight=550):
    """Inter 可变字体：光学尺寸取 Display 档，字重按需"""
    ft = ImageFont.truetype(FONT_UI, size)
    try:
        ft.set_variation_by_axes([32, weight])
    except Exception:
        pass
    return ft


def _blur_u8(ch, r):
    return np.array(Image.fromarray(np.clip(ch, 0, 255).astype(np.uint8), 'L')
                    .filter(ImageFilter.GaussianBlur(r))).astype(np.float32)


def _norm_fill(rgb, valid, radius):
    """归一化卷积：只用有效像素做模糊，得到空洞处的邻域色估计"""
    v = valid.astype(np.float32)
    den = _blur_u8(v * 255.0, radius) / 255.0
    out = rgb.copy()
    for i in range(3):
        num = _blur_u8(rgb[..., i] * v, radius)
        out[..., i] = num / np.maximum(den * 255.0, 1e-3)
    return out


# ---------- 抠底 ----------
def cut_white(path):
    cache = os.path.join(BASE, 'cache')
    os.makedirs(cache, exist_ok=True)
    cp = os.path.join(cache, os.path.basename(path).replace('.webp', '.png'))
    if os.path.exists(cp) and os.path.getmtime(cp) > os.path.getmtime(path):
        im = Image.open(cp).convert('RGBA')
        return im, 0.0, 0
    im = Image.open(path).convert('RGB')
    L = im.convert('L')
    ff = L.copy()
    w, h = L.size
    for s in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1),
              (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if L.getpixel(s) > 236:
            ImageDraw.floodfill(ff, s, 1, thresh=16)
    outer = np.array(ff) == 1

    arr = np.array(im).astype(np.float32)
    mn = arr.min(2)
    mx = arr.max(2)
    chroma = mx - mn
    pure = (mn > 246) & (chroma < 10) & ~outer        # 纯白：候选背景缝隙

    sat = np.where(mx > 0, chroma / np.maximum(mx, 1e-6), 0)
    lum = arr.mean(2)

    # "发丝度"：够彩或够暗 → 是画出来的头发/线稿。覆盖深发与浅发
    chromax = (chroma > 26) | (lum < 168)

    lab, n = ndimage.label(pure, structure=np.ones((3, 3), bool))
    holes = np.zeros_like(pure)
    if n:
        sizes = np.bincount(lab.ravel(), minlength=n + 1)
        objs = ndimage.find_objects(lab)
        dt = ndimage.distance_transform_edt(pure)        # 内切半径 → 判断"细条"还是"大面"
        k = np.ones((11, 11), bool)
        sel = []
        for i in range(1, n + 1):
            s = sizes[i]
            if s < 45:
                continue
            sl = objs[i - 1]
            y0, y1 = max(sl[0].start - 8, 0), min(sl[0].stop + 8, pure.shape[0])
            x0, x1 = max(sl[1].start - 8, 0), min(sl[1].stop + 8, pure.shape[1])
            sub = lab[y0:y1, x0:x1] == i
            # 外圈：排除所有纯白（否则会跨过细发丝摸到隔壁白区，把"发丝度"拉低）
            ring = ndimage.binary_dilation(sub, k) & ~sub & ~pure[y0:y1, x0:x1]
            if ring.sum() < 22:
                continue
            hh = float(chromax[y0:y1, x0:x1][ring].mean())
            cl = float(chroma[y0:y1, x0:x1][ring].mean())
            ll = float(lum[y0:y1, x0:x1][ring].mean())
            r = float(dt[y0:y1, x0:x1][sub].max())
            # 外圈整体明显比纯白暗 → 这是被头发/线稿围住的背景气室；
            # 白色衣料的外圈亮度在 190-240，不会被误判。超大纯白块视为衣料保留。
            if hh > 0.38 and ll < 185 and s <= 40000 and not (r >= 15 and ll > 175):
                sel.append(i)
        if sel:
            holes = np.isin(lab, sel)

    # 顺着近白像素把缝隙向外长 1-2px，吃掉抗锯齿留下的白边
    pale = (mn > 215) & (chroma < 26)
    grow = ndimage.binary_dilation(holes, np.ones((5, 5), bool)) & pale & ~outer
    holes = holes | grow

    # 边缘去色：缝隙/轮廓附近 3px 内用邻域色替换，消除残留白雾
    valid = ~(outer | holes)
    est = _norm_fill(arr, valid, 12)
    dist = ndimage.distance_transform_edt(valid)     # 距离最近的透明像素
    w = np.clip(1.0 - dist / 3.4, 0, 1) * valid * 0.92
    rgb = arr * (1 - w[..., None]) + est * w[..., None]
    rgb[outer | holes] = 0

    a = np.where(outer | holes, 0, 255).astype(np.uint8)
    alpha = Image.fromarray(a, 'L').filter(ImageFilter.MinFilter(3))
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.7))

    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    out.putalpha(alpha)
    out.save(cp)
    return out, float(outer.mean()), int(holes.sum())


# ---------- 主色 ----------
def _rgb2hsv(c):
    r, g, b = c
    mx, mn = max(c), min(c)
    d = mx - mn
    if d == 0: hh = 0
    elif mx == r: hh = ((g - b) / d) % 6
    elif mx == g: hh = (b - r) / d + 2
    else: hh = (r - g) / d + 4
    return hh / 6.0, (0 if mx == 0 else d / mx), mx


def _hsv2rgb(h, s, v):
    i = int(h * 6) % 6
    f = h * 6 - int(h * 6)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    return np.array([(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i])


def theme_color(rgba):
    px = np.array(rgba).astype(np.float32) / 255.0
    al, rgb = px[..., 3], px[..., :3]
    mx, mn = rgb.max(2), rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    m = (al > 0.85) & (sat > 0.40) & (mx > 0.20) & (mx < 0.99)
    if m.sum() < 500:
        m = (al > 0.85) & (sat > 0.18)
    hue = np.array(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV'))[..., 0].astype(np.float32)
    hist, _ = np.histogram(hue[m], bins=36, range=(0, 256))
    k = hist.argmax()
    center = k * 256 / 36 + 3.55
    d = np.abs(((hue - center + 128) % 256) - 128)
    sel = m & (d < 26)
    col = rgb[sel].mean(0) if sel.sum() > 300 else rgb[m].mean(0)
    hh, ss, vv = _rgb2hsv(col)
    return _hsv2rgb(hh, float(np.clip(ss * 1.10, 0.55, 0.92)), float(np.clip(vv * 1.10, 0.68, 0.90))), hh


# ---------- 背景 ----------
def build_bg(t, cx, cy):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = xx / W, yy / H
    t = t[None, None, :]

    f = np.clip(0.46 * nx + 0.54 * (1 - ny), 0, 1)[..., None]
    img = t * (0.17 + 0.90 * f ** 1.25)

    glow = np.exp(-(((xx - cx) ** 2) / (2 * 700.0 ** 2) + ((yy - cy) ** 2) / (2 * 640.0 ** 2)))
    img += t * (0.26 * glow[..., None])

    cg = np.exp(-(((xx - 60) ** 2) / (2 * 820.0 ** 2) + ((yy + 40) ** 2) / (2 * 520.0 ** 2)))
    sheet = t * 0.55 + 0.45
    img += sheet * (0.075 * cg[..., None])

    zone = np.clip(1.0 - (xx - 30) / 800.0, 0, 1)[..., None]
    img *= (1.0 - 0.13 * zone ** 1.5)

    bot = np.clip((yy - 940) / 140.0, 0, 1)[..., None]
    img *= (1.0 - 0.10 * bot)

    vx, vy = (nx - 0.5) * 2, (ny - 0.5) * 2
    img *= np.clip(1.14 - 0.20 * (0.5 * vx ** 2 + vy ** 2), 0, 1)[..., None]

    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGB')


def add_grain(img, amount=1.8):
    a = np.array(img).astype(np.float32)
    a += np.random.normal(0, amount, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')


def add_dots(img, step=30, alpha=6):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(step // 2, H, step):
        for x in range(step // 2, W, step):
            d.point((x, y), fill=(255, 255, 255, alpha))
    return Image.alpha_composite(img.convert('RGBA'), ov)


# ---------- 文字 ----------
def font(path, size):
    return ImageFont.truetype(path, size)


# PIL 的 BASIC layout 不做 kerning，个别字对会偏挤，这里手工补
KERN = {
    ('p', 'S'): 2.6,     # DeepSeek 的 p|S
    ('e', 'S'): 0.8,
}


def tracked(d, xy, text, f, fill, tracking=0.0, align='left'):
    ws = [d.textlength(c, font=f) for c in text]
    total = sum(ws) + tracking * (len(text) - 1) + sum(
        KERN.get(pair, 0.0) for pair in zip(text, text[1:]))
    x = xy[0] - total if align == 'right' else xy[0]
    prev = ''
    for c, w in zip(text, ws):
        if prev:
            x += KERN.get(prev + c, 0.0)
        d.text((x, xy[1]), c, font=f, fill=fill)
        x += w + tracking
        prev = c
    return total


# ---------- 合成 ----------
def render(key, char_h=1020, variant='poster'):
    latin, vendor, cn, note, hsv = CAST[key]
    rgba, leak, holepx = cut_white(os.path.join(SRC, f'{key}-full.webp'))
    theme = _hsv2rgb(*hsv)

    # 按人物实际包围盒归一化，而不是按画布高度（否则带巨斧/特效的角色会显小）
    bbox = rgba.getchannel('A').point(lambda v: 255 if v > 14 else 0).getbbox()
    fig = rgba.crop(bbox)
    ratio = char_h / fig.size[1]
    cw, ch = int(fig.size[0] * ratio), char_h
    px = int(W * 0.66 - cw / 2)
    py = H - ch + 26
    head_x, head_y = px + cw * 0.5, py + ch * 0.46

    bg = build_bg(theme, head_x, head_y)
    person = fig.resize((cw, ch), Image.LANCZOS)

    # 投影
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.paste(Image.new('RGBA', (cw, ch), (6, 4, 10, 150)), (px + 5, py + 8),
             person.getchannel('A').filter(ImageFilter.GaussianBlur(18)))
    bg = Image.alpha_composite(bg.convert('RGBA'), sh)

    # 窄轮廓光
    rim_c = tuple((np.clip(theme * 1.05 + 0.06, 0, 1) * 255).astype(np.uint8)) + (78,)
    ra = person.getchannel('A').filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    rl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rl.paste(Image.new('RGBA', (cw, ch), rim_c), (px, py), ra)
    bg = Image.alpha_composite(bg, rl)
    bg.paste(person, (px, py), person)

    # 底部压暗
    g = Image.new('L', (1, H), 0)
    for y in range(H):
        g.putpixel((0, y), int(95 * max(0.0, (y - 820) / 260.0) ** 1.7))
    shade = Image.new('RGBA', (W, H), (4, 3, 8, 255))
    shade.putalpha(g.resize((W, H)))
    bg = Image.alpha_composite(bg, shade)

    bg = add_dots(bg, 30, 6)
    img = add_grain(bg.convert('RGB'), 1.8).convert('RGBA')

    # 文字层：只保留品牌标记 + 模型名
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    if variant == 'logo':
        ink, gap, nsize, lx, ny = 68, 26, 74, 126, 812
        f_name = ui_font(nsize, 550)
        tx = lx + ink + gap
        cb = d.textbbox((tx, ny), 'H', font=f_name)          # 用大写 H 的中线定图标中心
        track = 1.6 if latin.isupper() else 0.6              # 全缩写名给一点额外字距
        tracked(d, (tx, ny), latin, f_name, (255, 255, 255, 244), tracking=track)
        # 取图标落位的背景色，让品牌色按背景明度自适应
        icx, icy = lx + ink / 2, (cb[1] + cb[3]) / 2
        bgc = np.array(img.crop((int(icx - ink / 2), int(icy - ink / 2),
                                 int(icx + ink / 2), int(icy + ink / 2)))
                       ).reshape(-1, 4)[:, :3].mean(0)
        draw_logo(ov, key, icx, icy, ink, alpha=245, bg=tuple(bgc))

    img = Image.alpha_composite(img, ov).convert('RGB')

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f'wall-{key}{"" if variant == "logo" else "-clean"}.png')
    img.save(p)
    print(f'{key:9s} theme={np.round(theme*255).astype(int)} -> {os.path.basename(p)}')
    return p


if __name__ == '__main__':
    args = sys.argv[1:]
    keys = [a for a in args if a in CAST] or list(CAST)
    for k in keys:
        render(k, variant='logo')
        render(k, variant='clean')
