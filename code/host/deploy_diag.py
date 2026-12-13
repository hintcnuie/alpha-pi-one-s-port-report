#!/usr/bin/env python3
import os, sys, time, base64, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_serial
HERE = os.path.dirname(os.path.abspath(__file__))

fd = mp_serial.open_port()
time.sleep(0.5)
mp_serial.drain(fd, 0.5)
mp_serial.repl(fd, "\x03", 0.6)

content = open(os.path.join(HERE, "diag.py"), "rb").read()
print("推送诊断 main.py：", len(content), "字节")
print(mp_serial.put_file(fd, "main.py", content).strip())

mp_serial.repl(fd, "import machine; machine.reset()", 1.0)
time.sleep(2.5)
out = mp_serial.drain(fd, 2.0)
print("== 开机输出 ==")
print(out)

m = re.search(r"Exception:?\s*([A-Za-z0-9+/=\s]+)", out)
if m:
    rep = base64.b64decode(re.sub(r"\s+", "", m.group(1))).decode("utf-8", "replace")
    print("== 诊断报告 ==")
    print(rep)
os.close(fd)
