# -*- coding: utf-8 -*-
"""每天自动换一张壁纸（AI 娘化系列）。

壁纸目录默认取项目内 out/（config.WALL_DIR），可用 --dir 指定别处。
状态记录在项目目录的 _壁纸状态.json 中：
  - 同一天内重复运行只会重新应用当天那张，不会多切一张；
  - 到了新的一天，自动顺延到下一张，循环往复。

用法：
  python _每日轮换.py                # 用默认壁纸目录
  python _每日轮换.py --dir D:\壁纸   # 指定壁纸目录
  python _每日轮换.py --next          # 强制切到下一张
也可用环境变量 AI_WALLPAPER_DIR 指定壁纸目录。
"""

import ctypes
import datetime
import json
import os
import sys

from config import BASE, WALL_DIR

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

STATE = os.path.join(BASE, "_壁纸状态.json")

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


def parse_dir():
    """从 --dir 参数取壁纸目录；未指定则用 config 的 WALL_DIR。"""
    if "--dir" in sys.argv:
        i = sys.argv.index("--dir")
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return WALL_DIR


def main():
    today = datetime.date.today().isoformat()
    force_next = "--next" in sys.argv
    wall_dir = parse_dir()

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

    path = os.path.join(wall_dir, ORDER[idx])
    if not os.path.exists(path):
        # 文件夹被改名/移动时，按现有图片重新排一遍
        ORDER[:] = sorted(
            n for n in os.listdir(wall_dir)
            if n.startswith("wall-") and n.lower().endswith(".png")
        )
        idx = idx % max(len(ORDER), 1)
        path = os.path.join(wall_dir, ORDER[idx])

    ok = apply_wallpaper(path)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump({"idx": idx, "date": today, "last": ORDER[idx]}, fh, ensure_ascii=False)
    print(("OK" if ok else "FAIL"), today, ORDER[idx])


if __name__ == "__main__":
    main()
