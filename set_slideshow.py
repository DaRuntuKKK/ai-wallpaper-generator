# -*- coding: utf-8 -*-
"""用 IDesktopWallpaper COM 把某个文件夹设成 Windows 原生「幻灯片放映」壁纸。"""

import ctypes
import ctypes.wintypes as wt

ole32 = ctypes.oledll.ole32
shell32 = ctypes.oledll.shell32

CLSID_DesktopWallpaper = "{C2CF3110-460E-4FC1-B9D0-8A1C0C9CC4BD}"
IID_IDesktopWallpaper = "{B92B56A9-8B55-4E14-9A89-0199BBB6F93B}"
IID_IShellItem = "{43826D1E-E718-42EE-BC55-A1E261C37BFE}"
IID_IShellItemArray = "{B63EA76D-1F85-456F-A19C-48159EFA858B}"


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wt.DWORD),
        ("Data2", wt.WORD),
        ("Data3", wt.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


def guid(text):
    g = GUID()
    ole32.CLSIDFromString(ctypes.c_wchar_p(text), ctypes.byref(g))
    return g


def vcall(ptr, index, restype, *argtypes):
    vtable = ctypes.cast(ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    proto = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)
    return proto(vtable[index])


def release(ptr):
    vcall(ptr, 2, ctypes.c_ulong)(ptr)


def main(folder, tick_ms=86400000, shuffle=False):
    ole32.CoInitialize(None)

    psi = ctypes.c_void_p()
    hr = shell32.SHCreateItemFromParsingName(
        ctypes.c_wchar_p(folder), None, ctypes.byref(guid(IID_IShellItem)), ctypes.byref(psi)
    )
    print("IShellItem hr=0x%08X" % (hr & 0xFFFFFFFF))

    psia = ctypes.c_void_p()
    hr = shell32.SHCreateShellItemArrayFromShellItem(
        psi, ctypes.byref(guid(IID_IShellItemArray)), ctypes.byref(psia)
    )
    print("IShellItemArray hr=0x%08X" % (hr & 0xFFFFFFFF))

    dw = ctypes.c_void_p()
    hr = ole32.CoCreateInstance(
        ctypes.byref(guid(CLSID_DesktopWallpaper)), None, 4,  # CLSCTX_LOCAL_SERVER
        ctypes.byref(guid(IID_IDesktopWallpaper)), ctypes.byref(dw)
    )
    print("IDesktopWallpaper hr=0x%08X" % (hr & 0xFFFFFFFF))
    if dw:
        # 12 = SetSlideshow(IShellItemArray*)
        hr = vcall(dw, 12, ctypes.c_long, ctypes.c_void_p)(dw, psia)
        print("SetSlideshow hr=0x%08X" % (hr & 0xFFFFFFFF))
        # 14 = SetSlideshowOptions(DESKTOP_SLIDESHOW_OPTIONS, UINT tick_ms)
        hr = vcall(dw, 14, ctypes.c_long, ctypes.c_int, ctypes.c_uint)(
            dw, 1 if shuffle else 0, tick_ms
        )
        print("SetSlideshowOptions hr=0x%08X" % (hr & 0xFFFFFFFF))
        # 18 = Enable(BOOL)
        hr = vcall(dw, 18, ctypes.c_long, ctypes.c_int)(dw, 1)
        print("Enable hr=0x%08X" % (hr & 0xFFFFFFFF))
        release(dw)
    if psia:
        release(psia)
    if psi:
        release(psi)


if __name__ == "__main__":
    import sys
    from config import WALL_DIR
    main(sys.argv[1] if len(sys.argv) > 1 else WALL_DIR)
