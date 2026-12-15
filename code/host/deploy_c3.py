#!/usr/bin/env python3
"""把指定板端脚本部署为 main.py 并复位（AlphaPi C3 版）。"""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
import mp_serial as m

fd = m.open_port()

def ex(code, t=2.5):
    os.write(fd, b"\x03\x03"); m.drain(fd, 0.25)
    os.write(fd, b"\x01"); time.sleep(0.15); m.drain(fd, 0.15)
    m._write_all(fd, code)
    os.write(fd, b"\x04"); time.sleep(0.1)
    out = m.drain(fd, t)
    os.write(fd, b"\x02"); time.sleep(0.1)
    return out

src = sys.argv[1] if len(sys.argv) > 1 else "../board/key_listen_c3.py"
src = os.path.abspath(src)
content = open(src, encoding="utf-8").read()
print("deploy", os.path.basename(src), "-> main.py", len(content), "chars")
for _ in range(3):
    os.write(fd, b"\x03"); time.sleep(0.1)
m.drain(fd, 0.4)
# repr 安全写入（覆盖 main.py）
code = "f=open('main.py','w')\nf.write(%r)\nf.close()\nprint('WROTE',len(open('main.py').read()))" % content
print("write:", repr(ex(code, 2.5)))
# 复位让新 main.py 生效
print("reset:", repr(ex("import machine;machine.reset()", 2.0)))
os.close(fd)
