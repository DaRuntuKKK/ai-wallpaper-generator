# -*- coding: utf-8 -*-
"""每天自动换一张壁纸（AI 娘化系列）。

状态记录在同目录的 _壁纸状态.json 中：
  - 同一天内重复运行只会重新应用当天那张，不会多切一张；
  - 到了新的一天，自动顺延到下一张，循环往复。
手动指定：python _每日轮换.py --next   强制切到下一张
"""

import ctypes
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

ORDER = [
    "wall-claude.png",
    "wall-chatgpt.png",
    "wall-gemini.png",
    "wall-deepseek.png",
    "wall-qwen.png",
    "wall-kimi.png",
    "wall-glm.png",
    "wall-grok.png",
]

STATE = os.path.join(HERE, "_壁纸状态.json")

SPI_SETDESKWALLPAPER = 0x0014
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDWININICHANGE = 0x02


def apply_wallpaper(path):
    user32 = ctypes.windll.user32
    user32.SystemParametersInfoW.argtypes = [
        ctypes.c_uint, ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_uint
    ]
    user32.SystemParametersInfoW.restype = ctypes.c_bool
    return bool(
        user32.SystemParametersInfoW(
            SPI_SETDESKWALLPAPER, 0, path,
            SPIF_UPDATEINIFILE | SPIF_SENDWININICHANGE,
        )
    )


def main():
    today = datetime.date.today().isoformat()
    force_next = "--next" in sys.argv

    state = {}
    if os.path.exists(STATE):
        try:
            with open(STATE, "r", encoding="utf-8") as fh:
                state = json.load(fh)
        except Exception:
            state = {}

    idx = state.get("idx")
    if not isinstance(idx, int):
        idx = 0
    elif force_next or state.get("date") != today:
        idx = (idx + 1) % len(ORDER)

    path = os.path.join(HERE, ORDER[idx])
    if not os.path.exists(path):
        # 文件夹被改名/移动时，按现有图片重新排一遍
        ORDER[:] = sorted(
            n for n in os.listdir(HERE)
            if n.startswith("wall-") and n.lower().endswith(".png")
        )
        idx = idx % max(len(ORDER), 1)
        path = os.path.join(HERE, ORDER[idx])

    ok = apply_wallpaper(path)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump({"idx": idx, "date": today, "last": ORDER[idx]}, fh, ensure_ascii=False)
    print(("OK" if ok else "FAIL"), today, ORDER[idx])


if __name__ == "__main__":
    main()
