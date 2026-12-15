#!/usr/bin/env python3
"""把指定板端脚本部署为 One S 的 main.py 并复位。
用法：python code/host/deploy_ones.py code/board/hello_display_ones.py
特性：部署前先把原 main.py 备份到 code/备份/one_s_main_before_<时间戳>.py。
One S 的 print() 不回传，回读统一走 base64 异常通道。
"""
import sys, os, time, re, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mp_serial as m

m.PORT = "/dev/cu.usbmodemAlphaPi_ONES2"
HERE = os.path.dirname(os.path.abspath(__file__))

fd = m.open_port()

def ex(code, t=2.5):
    os.write(fd, b"\x03\x03"); m.drain(fd, 0.3)
    os.write(fd, b"\x01"); time.sleep(0.15); m.drain(fd, 0.15)
    m._write_all(fd, code)
    os.write(fd, b"\x04"); time.sleep(0.1)
    out = m.drain(fd, t)
    os.write(fd, b"\x02"); time.sleep(0.1); m.drain(fd, 0.1)
    return out

def b64read(expr, t=2.0):
    code = ("import ubinascii as u\n_d=%s\n"
            "raise Exception('B64:'+u.b2a_base64(_d if isinstance(_d,bytes) else str(_d).encode()).decode())\n" % expr)
    out = ex(code, t)
    mt = re.search(r"B64:([A-Za-z0-9+/=]+)", out)
    return base64.b64decode(mt.group(1)) if mt else None

# 1) 备份当前 main.py
old = b64read("open('main.py','rb').read()")
if old:
    bakdir = os.path.join(HERE, "..", "备份")
    os.makedirs(bakdir, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    bak = os.path.join(bakdir, "one_s_main_before_%s.py" % stamp)
    open(bak, "wb").write(old)
    print("已备份原 main.py ->", os.path.basename(bak), len(old), "字节")
else:
    print("警告：原 main.py 备份失败（仍继续部署）")

# 2) 写入新 main.py
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "board", "hello_display_ones.py")
src = os.path.abspath(src)
content = open(src, encoding="utf-8").read()
print("部署", os.path.basename(src), "-> main.py", len(content), "字符")

code = "f=open('main.py','w')\nf.write(%r)\nf.close()\n" % content
ex(code, 2.0)

# 回读确认
back = b64read("open('main.py','rb').read()")
print("回读校验:", "OK" if (back and back.decode('utf-8') == content) else "MISMATCH")

# 3) 复位
ex("import machine;machine.reset()", 2.0)
print("已复位，请看屏幕。")
os.close(fd)
