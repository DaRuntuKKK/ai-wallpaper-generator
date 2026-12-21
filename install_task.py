# -*- coding: utf-8 -*-
"""注册「每天换一张壁纸」的 Windows 计划任务。

壁纸目录与解释器默认取项目配置（config.py），可用环境变量覆盖：
  AI_WALLPAPER_DIR  壁纸目录
  AI_PYTHONW        无窗口解释器路径
无需管理员权限；若被系统拦截，请用管理员身份运行本脚本。
"""

import os
import subprocess
import tempfile

from config import BASE, WALL_DIR, PYTHONW

FOLDER = WALL_DIR
SCRIPT = os.path.join(BASE, "_每日轮换.py")
DIR_ARG = "--dir \"{}\"".format(FOLDER)
TASK_NAME = "AI娘壁纸-每日更换"

XML = """<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>每天自动把桌面壁纸换成下一张 AI 娘化壁纸（8 张循环）。</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>2026-11-24T08:00:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>
    <LogonTrigger>
      <Enabled>true</Enabled>
      <Delay>PT1M</Delay>
    </LogonTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT5M</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{pythonw}</Command>
      <Arguments>"{script}" {dir_arg}</Arguments>
    </Exec>
  </Actions>
</Task>
""".format(pythonw=PYTHONW, script=SCRIPT, dir_arg=DIR_ARG)

tmp = os.path.join(tempfile.gettempdir(), "aiwall_task.xml")
with open(tmp, "w", encoding="utf-16") as fh:
    fh.write(XML)

for args in (
    ["schtasks", "/Create", "/TN", TASK_NAME, "/XML", tmp, "/F"],
    ["schtasks", "/Query", "/TN", TASK_NAME, "/V", "/FO", "LIST"],
):
    print("$", " ".join(args))
    p = subprocess.run(args, capture_output=True)
    out = (p.stdout + p.stderr).decode("mbcs", "replace")
    print(out.strip()[:1200])
    print("exit", p.returncode, "\n")
