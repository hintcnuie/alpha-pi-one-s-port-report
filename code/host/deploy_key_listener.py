#!/usr/bin/env python3
# 串口部署：把板端按键监听程序 key_listener.py 推到板子 flash 的 main.py
import os, sys, time, base64, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_serial

HERE = os.path.dirname(os.path.abspath(__file__))

fd = mp_serial.open_port()
time.sleep(0.5)
mp_serial.drain(fd, 0.5)
mp_serial.repl(fd, "\x03", 0.6)

# 清掉旧的按键记录文件
mp_serial.raw_exec(fd, "import os\nos.remove('lastkey.txt')\n", 1.0)

content = open(os.path.join(HERE, "..", "board", "key_listener.py"), "rb").read()
print("推送按键监听 main.py：", len(content), "字节")
print(mp_serial.put_file(fd, "main.py", content).strip())

mp_serial.repl(fd, "import machine; machine.reset()", 1.0)
time.sleep(2.5)
out = mp_serial.drain(fd, 2.0)
print("== 开机输出 ==")
print(out)

os.close(fd)
