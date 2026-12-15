#!/usr/bin/env python3
"""One S 按键物理闭环验证：20 秒内以 20Hz 读 isPressed，记录按下的键。
用法：先运行本脚本，然后在 20 秒内依次按下 A/B/C/D 各几次。
注意：只读 isPressed，不调用 initPy1()，避免冲撞协处理器。"""
import os, sys, time, re, base64
sys.path.insert(0, os.path.dirname(__file__))
import mp_serial as m

m.PORT = "/dev/cu.usbmodemAlphaPi_ONES2"
fd = m.open_port()

def ex(code, t=1.5):
    os.write(fd, b"\x03\x03"); m.drain(fd, 0.2)
    os.write(fd, b"\x01"); time.sleep(0.1); m.drain(fd, 0.1)
    m._write_all(fd, code)
    os.write(fd, b"\x04"); time.sleep(0.06)
    out = m.drain(fd, t)
    os.write(fd, b"\x02"); time.sleep(0.06); m.drain(fd, 0.06)
    return out

def b64(expr, t=1.5):
    code = ("import ubinascii as u\n_d=%s\n"
            "raise Exception('B64:'+u.b2a_base64(_d if isinstance(_d,bytes) else str(_d).encode()).decode())\n" % expr)
    out = ex(code, t)
    mt = re.search(r"B64:([A-Za-z0-9+/=]+)", out)
    return (base64.b64decode(mt.group(1)).decode() if mt else None)

# 确认厂方模块已加载（开机态）
loaded = b64("repr('forNewPy1_241113' in __import__('sys').modules)")
print("厂方模块已加载:", loaded)

print("\n>>> 现在开始 20 秒采集，请依次按下 A / B / C / D 各几次 <<<\n")
seen = set()
deadline = time.time() + 20
poll = 0
while time.time() < deadline:
    val = b64("repr([isPressed(x) for x in 'ABCD'])", 0.9)
    poll += 1
    if val:
        # 形如 "[1, 0, 0, 0]"
        try:
            states = eval(val)
            for ch, on in zip("ABCD", states):
                if on:
                    if ch not in seen:
                        seen.add(ch)
                        print("  检测到按键:", ch, "  (%d次轮询)" % poll, flush=True)
        except Exception:
            pass

print("\n采集结束：轮询 %d 次，检测到按键 %s" % (poll, sorted(seen) if seen else "无"))
if seen:
    print("✅ 按键物理闭环成功：isPressed 能读到 A/B/C/D 的按下。")
else:
    print("⚠️ 未检测到按键：可能没在采集窗口内按键，或按键通道异常。")
os.close(fd)
