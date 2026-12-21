# -*- coding: utf-8 -*-
"""把桌面壁纸设为 Windows 原生「幻灯片放映」：显式指定 8 张图，间隔 24 小时循环。"""

import ctypes
import ctypes.wintypes as wt
import os
import sys

from set_slideshow import (
    guid, vcall, release, GUID,
    CLSID_DesktopWallpaper, IID_IDesktopWallpaper, IID_IShellItemArray,
)
from config import WALL_DIR

FOLDER = WALL_DIR
if "--dir" in sys.argv:
    i = sys.argv.index("--dir")
    if i + 1 < len(sys.argv):
        FOLDER = sys.argv[i + 1]
ORDER = [
    "wall-claude.png", "wall-chatgpt.png", "wall-gemini.png", "wall-deepseek.png",
    "wall-qwen.png", "wall-kimi.png", "wall-glm.png", "wall-grok.png",
]
TICK_MS = 24 * 60 * 60 * 1000

shell32 = ctypes.windll.shell32
ole32 = ctypes.windll.ole32
ole32.CoInitialize(None)

pidls = []
paths = []
for name in ORDER:
    p = os.path.join(FOLDER, name)
    if not os.path.exists(p):
        print("missing:", p)
        continue
    pidl = ctypes.c_void_p()
    attrs = wt.ULONG()
    hr = shell32.SHParseDisplayName(
        ctypes.c_wchar_p(p), None, ctypes.byref(pidl), 0, ctypes.byref(attrs)
    )
    if hr != 0:
        print("parse fail 0x%08X" % (hr & 0xFFFFFFFF), p)
        continue
    pidls.append(pidl)
    paths.append(p)

print("parsed", len(pidls), "items")
arr_pidls = (ctypes.c_void_p * len(pidls))(*[p.value for p in pidls])

sia = ctypes.c_void_p()
hr = shell32.SHCreateShellItemArrayFromIDLists(
    len(pidls), arr_pidls, ctypes.byref(guid(IID_IShellItemArray)), ctypes.byref(sia)
)
print("IShellItemArray hr=0x%08X" % (hr & 0xFFFFFFFF))

dw = ctypes.c_void_p()
hr = ole32.CoCreateInstance(
    ctypes.byref(guid(CLSID_DesktopWallpaper)), None, 4,
    ctypes.byref(guid(IID_IDesktopWallpaper)), ctypes.byref(dw)
)
print("IDesktopWallpaper hr=0x%08X" % (hr & 0xFFFFFFFF))

hr = vcall(dw, 12, ctypes.c_long, ctypes.c_void_p)(dw, sia)
print("SetSlideshow hr=0x%08X" % (hr & 0xFFFFFFFF))
hr = vcall(dw, 14, ctypes.c_long, ctypes.c_int, ctypes.c_uint)(dw, 0, TICK_MS)
print("SetSlideshowOptions hr=0x%08X  tick=%d ms" % (hr & 0xFFFFFFFF, TICK_MS))

n = ctypes.c_uint()
got = ctypes.c_void_p()
vcall(dw, 13, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(dw, ctypes.byref(got))
if got:
    vcall(got, 7, ctypes.c_long, ctypes.POINTER(ctypes.c_uint))(got, ctypes.byref(n))
    release(got)
st = ctypes.c_int()
vcall(dw, 17, ctypes.c_long, ctypes.POINTER(ctypes.c_int))(dw, ctypes.byref(st))
tick = ctypes.c_uint()
opt = ctypes.c_int()
vcall(dw, 15, ctypes.c_long, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_uint))(
    dw, ctypes.byref(opt), ctypes.byref(tick)
)
print("verify: items=%d status=%d tick=%d" % (n.value, st.value, tick.value))

release(dw)
if sia:
    release(sia)
for p in pidls:
    ole32.CoTaskMemFree(p)
