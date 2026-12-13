#!/usr/bin/env python3
# 串口部署：把原厂课程参考程序推到板子 flash 的 main.py（A/B 对照用）
import os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_serial

HERE = os.path.dirname(os.path.abspath(__file__))
fd = mp_serial.open_port()
time.sleep(0.5)
mp_serial.drain(fd, 0.5)
mp_serial.repl(fd, "\x03", 0.6)

data = open(os.path.join(HERE, "..", "firmware", "course-main-reference.py"), "rb").read()
print("push", len(data), "bytes")
print(mp_serial.put_file(fd, "main.py", data).strip())

mp_serial.repl(fd, "import machine; machine.reset()", 1.0)
time.sleep(2.0)
print(mp_serial.drain(fd, 1.5))
os.close(fd)
