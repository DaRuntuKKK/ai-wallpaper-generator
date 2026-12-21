# -*- coding: utf-8 -*-
"""注册「每天换一张壁纸」的 Windows 计划任务。"""

import os
import subprocess
import tempfile

FOLDER = r"C:\Users\45579\Desktop\AI娘壁纸"
SCRIPT = os.path.join(FOLDER, "_每日轮换.py")
PYTHONW = r"C:\Users\45579\.workbuddy\binaries\python\versions\3.13.12\pythonw.exe"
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
      <Arguments>"{script}"</Arguments>
    </Exec>
  </Actions>
</Task>
""".format(pythonw=PYTHONW, script=SCRIPT)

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
