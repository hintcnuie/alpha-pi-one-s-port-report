#!/usr/bin/env python3
"""One S 按键通道探测：验证 initPy1() 后协处理器是否应答、isPressed 是否卡死。
只做短时调用，每次加超时保护，避免整体假死。"""
import os, sys, time, re, base64
sys.path.insert(0, os.path.dirname(__file__))
import mp_serial as m

m.PORT = "/dev/cu.usbmodemAlphaPi_ONES2"
fd = m.open_port()

def ex(code, t=2.5):
    os.write(fd, b"\x03\x03"); m.drain(fd, 0.3)
    os.write(fd, b"\x01"); time.sleep(0.15); m.drain(fd, 0.15)
    m._write_all(fd, code)
    os.write(fd, b"\x04"); time.sleep(0.1)
    out = m.drain(fd, t)
    os.write(fd, b"\x02"); time.sleep(0.1); m.drain(fd, 0.1)
    return out

def b64read(expr, t=2.5):
    code = ("import ubinascii as u\n"
            "_d=%s\n"
            "raise Exception('B64:'+u.b2a_base64(_d if isinstance(_d,bytes) else str(_d).encode()).decode())\n" % expr)
    out = ex(code, t)
    mt = re.search(r"B64:([A-Za-z0-9+/=]+)", out)
    if not mt:
        return None, out
    return base64.b64decode(mt.group(1)), out

print("=== A) 不 init，直接 isPressed 是否存在 ===")
data, raw = b64read("repr(hasattr(__import__('forNewPy1_241113'),'isPressed'))")
print("  has isPressed:", data, "(raw tail:", repr(raw[-120:]) + ")")

print("\n=== B) initPy1() 是否成功（回读一个标记）===")
out = ex("from forNewPy1_241113 import *\ninitPy1()\nprint('INIT_OK')\n", 3.0)
# print 不回传，用异常确认执行到了
out2 = ex("raise Exception('INIT_REACHED')\n", 1.5)
print("  init 执行后仍能通信:", "INIT_REACHED" in out2, repr(out2[-150:]))

print("\n=== C) 四种按键原语是否可读（短时）===")
for label, expr in [
    ("isPressed(A)", "repr(isPressed('A'))"),
    ("key1..4 值", "repr((key1.value(),key2.value(),key3.value(),key4.value()))"),
    ("get_key 存在", "repr(hasattr(__import__('controlBoardOneS'),'get_key'))"),
]:
    data, raw = b64read(expr, 2.0)
    print("  %-16s -> %s %s" % (label, data, ("(no reply)" if data is None else "")))

os.close(fd)
print("\nDONE")
