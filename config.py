# -*- coding: utf-8 -*-
"""集中配置：壁纸目录与 Python 解释器路径。

默认全部相对本项目：壁纸目录 = 项目内 out/（make_wall.py 的生成产物），
Python 解释器 = 当前运行的解释器。这样 clone 下来即可用，无需改任何路径。

若要部署到别处（例如桌面目录），有两种方式，均无需改源码：
  1. 环境变量：AI_WALLPAPER_DIR / AI_PYTHONW
  2. 命令行参数：给 _每日轮换.py 传 --dir <路径>（见该脚本说明）
"""

import os
import sys

# 项目根目录（本文件所在目录）
BASE = os.path.dirname(os.path.abspath(__file__))


def _default_pythonw():
    """取当前解释器的 pythonw.exe；找不到就退回当前解释器。"""
    if getattr(sys, "frozen", False):
        return sys.executable
    exe = sys.executable
    if exe.lower().endswith("pythonw.exe"):
        return exe
    candidate = os.path.join(os.path.dirname(exe), "pythonw.exe")
    return candidate if os.path.exists(candidate) else exe


# 壁纸目录：环境变量 > 项目内 out/
WALL_DIR = os.environ.get("AI_WALLPAPER_DIR") or os.path.join(BASE, "out")

# 无窗口解释器：环境变量 > 当前解释器对应的 pythonw
PYTHONW = os.environ.get("AI_PYTHONW") or _default_pythonw()
