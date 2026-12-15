#!/usr/bin/env python3
"""One S V1.8 轻量探测：固件 banner、版本、文件系统、回读通道、引脚映射。
只做安全操作，不调用可能触发协处理器无应答的按键函数。"""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import mp_serial as m

m.PORT = "/dev/cu.usbmodemAlphaPi_ONES2"
fd = m.open_port()

def ex(code, t=2.0):
    os.write(fd, b"\x03\x03"); m.drain(fd, 0.25)
    os.write(fd, b"\x01"); time.sleep(0.15); m.drain(fd, 0.15)
    m._write_all(fd, code)
    os.write(fd, b"\x04"); time.sleep(0.1)
    out = m.drain(fd, t)
    os.write(fd, b"\x02"); time.sleep(0.1)
    return out

def b64read(expr, t=2.0):
    """通过异常携带 base64 回读（One S 的 print 被重定向）。"""
    code = ("import ubinascii as u\n"
            "_d=%s\n"
            "raise Exception('B64:'+u.b2a_base64(_d if isinstance(_d,bytes) else str(_d).encode()).decode())\n" % expr)
    out = ex(code, t)
    # 抓取 traceback 里的 B64: 段
    import re, base64
    mt = re.search(r"B64:([A-Za-z0-9+/=]+)", out)
    if not mt:
        return None, out
    return base64.b64decode(mt.group(1)), out

print("PORT =", m.PORT)
print("\n=== 1) raw REPL print 回读测试 ===")
print(repr(ex("print('PING', 1+1)\n", 1.5)))

print("\n=== 2) sys.version / platform ===")
print(repr(ex("import sys\nprint(sys.version)\nimport machine\nprint(machine.freq())\n", 2.0)))

print("\n=== 3) 文件系统 os.listdir('/')（base64 通道）===")
data, raw = b64read("__import__('os').listdir('/')")
print("data =", data)
if data is None:
    print("raw =", repr(raw[:800]))

print("\n=== 4) main.py 大小与开头（base64 通道）===")
data, raw = b64read("open('main.py','rb').read()[:600]")
print("data =", data[:600] if data else None)

print("\n=== 5) hal 映射（base64 通道）===")
data, raw = b64read("repr((getattr(__import__('hal'),'gpio_map',None), getattr(__import__('hal'),'key_map',None)))")
print("data =", data)

os.close(fd)
print("\nDONE")
