# -*- coding: utf-8 -*-
"""实测：把间隔临时改成几秒，轮询当前壁纸路径，看轮换顺序与范围；测完恢复 24 小时。"""

import ctypes
import time
import os
from set_slideshow import (
    guid, vcall, release, CLSID_DesktopWallpaper, IID_IDesktopWallpaper,
)

ole32 = ctypes.windll.ole32
ole32.CoInitialize(None)


def geom():
    dw = ctypes.c_void_p()
    hr = ole32.CoCreateInstance(
        ctypes.byref(guid(CLSID_DesktopWallpaper)), None, 4,
        ctypes.byref(guid(IID_IDesktopWallpaper)), ctypes.byref(dw)
    )
    assert hr == 0, hex(hr & 0xFFFFFFFF)
    return dw


def current(dw):
    p = ctypes.c_wchar_p()
    hr = vcall(dw, 4, ctypes.c_long, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_wchar_p))(
        dw, None, ctypes.byref(p)
    )
    if hr != 0 or not p.value:
        return "?"
    return os.path.basename(p.value)


def set_tick(dw, ms):
    return vcall(dw, 14, ctypes.c_long, ctypes.c_int, ctypes.c_uint)(dw, 0, ms)


def main():
    dw = geom()
    set_tick(dw, 2000)
    seen = []
    t0 = time.time()
    while time.time() - t0 < 42:
        n = current(dw)
        if not seen or seen[-1] != n:
            seen.append(n)
        time.sleep(0.8)
    for i, n in enumerate(seen):
        print(i, n)
    set_tick(dw, 86400000)
    print("restored tick = 24h")
    release(dw)


if __name__ == "__main__":
    main()
