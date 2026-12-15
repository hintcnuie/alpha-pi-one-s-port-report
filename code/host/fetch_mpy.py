#!/usr/bin/env python3
"""从板上把 .mpy 二进制按 base64 分块拉到本机（标记分隔版）。"""
import sys, os, base64, time, re
sys.path.insert(0, os.path.dirname(__file__))
import mp_serial as m

fd = m.open_port()

def ex(code, t=2.5):
    os.write(fd, b"\x03\x03"); m.drain(fd, 0.25)
    os.write(fd, b"\x01"); time.sleep(0.15); m.drain(fd, 0.15)
    m._write_all(fd, code)
    os.write(fd, b"\x04"); time.sleep(0.1)
    out = m.drain(fd, t)
    os.write(fd, b"\x02")
    time.sleep(0.1); m.drain(fd, 0.15)
    return out

def get_bin(name, chunk=384):
    size = int(re.search(r"SIZE=(\d+)", ex("import os;print('SIZE='+str(os.stat(" + repr(name) + ")[6]))")).group(1))
    print("fetch", name, size, "bytes")
    parts = []
    for off in range(0, size, chunk):
        code = ("import ubinascii\n"
                "f=open(" + repr(name) + ",'rb');f.seek(" + str(off) + ");d=f.read(" + str(chunk) + ");f.close()\n"
                "print('<<<'+ubinascii.b2a_base64(d).decode().strip()+'>>>')\n")
        out = ex(code, 1.8)
        mm = re.search(r"<<<([A-Za-z0-9+/=]+)>>>", out)
        if not mm:
            print("  no marker at", off, repr(out[:120])); return None
        raw = base64.b64decode(mm.group(1))
        exp = min(chunk, size - off)
        if len(raw) != exp:
            print("  short at", off, len(raw), "!=", exp); return None
        parts.append(raw)
    return b"".join(parts)

os.makedirs("firmware_bin", exist_ok=True)
for name in ["controlBoard.mpy", "basic.mpy", "actuator.mpy", "sensor.mpy"]:
    data = get_bin(name)
    if data:
        open("firmware_bin/" + name, "wb").write(data)
        print("  saved", len(data), "bytes")
os.close(fd)
