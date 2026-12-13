#!/usr/bin/env python3
import os, sys, time, base64, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_serial
HERE = os.path.dirname(os.path.abspath(__file__))

fd = mp_serial.open_port()
time.sleep(0.5)
mp_serial.drain(fd, 0.5)
mp_serial.repl(fd, "\x03", 0.6)

# 备份当前 main.py
cur = mp_serial.raw_exec(fd,
    "import ubinascii\nraise Exception(ubinascii.b2a_base64(open('main.py','rb').read()).decode())\n", 1.2)
m = re.search(r"Exception:?\s*([A-Za-z0-9+/=\s]+)", cur)
if m:
    data = base64.b64decode(re.sub(r"\s+", "", m.group(1)))
    open(os.path.join(HERE, "..", "备份", "main.py"), "wb").write(data)
    print("备份当前 main.py：", len(data), "字节")

content = open(os.path.join(HERE, "main_game.py"), "rb").read()
print("推送游戏 main.py：", len(content), "字节")
print(mp_serial.put_file(fd, "main.py", content).strip())

mp_serial.repl(fd, "import machine; machine.reset()", 1.0)
time.sleep(3.0)
out = mp_serial.drain(fd, 2.0)
print("== 开机输出 ==")
print(out)
print("Guru Meditation 次数：", out.count("Guru Meditation"))
os.close(fd)
