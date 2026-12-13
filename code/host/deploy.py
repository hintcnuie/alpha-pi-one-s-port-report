#!/usr/bin/env python3
# 串口部署：把指定板端 .py 推到板子 flash 的 main.py（先备份现有 main.py）
import os, sys, time, base64, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_serial

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "self_test.py")
BAK = os.path.join(HERE, "..", "备份")
os.makedirs(BAK, exist_ok=True)

fd = mp_serial.open_port()

# 备份当前 main.py（若还没备份过）
def read_exception(code):
    out = mp_serial.raw_exec(fd, code, 1.5)
    m = re.search(r"Exception:?\s*([A-Za-z0-9+/=\s]+)", out)
    if not m:
        return None
    return base64.b64decode(re.sub(r"\s+", "", m.group(1)))

cur = read_exception("import ubinascii\nraise Exception(ubinascii.b2a_base64(open('main.py','rb').read()).decode())\n")
if cur is not None:
    bp = os.path.join(BAK, "main.py")
    open(bp, "wb").write(cur)
    print("备份现有 main.py：", len(cur), "字节")

content = open(SRC, "rb").read()
print("推送自检程序：", len(content), "字节")
res = mp_serial.put_file(fd, "main.py", content)
print("写入返回：", res.strip())

# 复位板子运行新程序
mp_serial.repl(fd, "import machine; machine.reset()", 1.0)
time.sleep(2.0)
boot = mp_serial.drain(fd, 1.5)
print("== 复位后串口输出 ==")
print(boot)
os.close(fd)
