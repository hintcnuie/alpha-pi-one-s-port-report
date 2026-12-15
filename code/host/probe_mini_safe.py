#!/usr/bin/env python3
"""Alpha Pi Mini 只读探针。

目的：在不确定 Mini 厂方 API 的情况下，先安全地看清板子里有什么。
只执行只读查询：版本、文件系统、常见模块名、以 read/motor/key 等开头的函数。

不会：写文件、刷机、启动电机、调用 Update()、调用 init*() 初始化协处理器。

用法：
    conda activate alphapi
    python code/host/probe_mini_safe.py

若端口不是默认值，可修改 PORT 常量。
"""
import os
import sys
import time
import base64
import re

sys.path.insert(0, os.path.dirname(__file__))
import mp_serial as m

PORT = "/dev/cu.usbmodemAlphaPi_MINI2"
m.PORT = PORT


def raw_exec(fd, code, timeout=2.0):
    """进入 raw REPL 执行代码，返回原始文本。"""
    os.write(fd, b"\x03\x03")
    m.drain(fd, 0.25)
    os.write(fd, b"\x01")
    time.sleep(0.15)
    m.drain(fd, 0.15)
    m._write_all(fd, code)
    os.write(fd, b"\x04")
    time.sleep(0.1)
    out = m.drain(fd, timeout)
    os.write(fd, b"\x02")
    time.sleep(0.1)
    return out


def b64_read(fd, expr, timeout=3.0):
    """通过异常携带 base64 回读，避免 print 被固件重定向。"""
    code = (
        "import ubinascii as u\n"
        "_d=%s\n"
        "raise Exception('B64:'+u.b2a_base64("
        "_d if isinstance(_d,bytes) else str(_d).encode()).decode())\n" % expr
    )
    out = raw_exec(fd, code, timeout)
    match = re.search(r"B64:([A-Za-z0-9+/=]+)", out)
    if not match:
        return None, out
    return base64.b64decode(match.group(1)), out


def show(label, fd, expr, timeout=3.0):
    data, raw = b64_read(fd, expr, timeout)
    print("\n== %s ==" % label)
    if data is not None:
        print(data.decode("utf-8", "replace"))
    else:
        print("[无回读] 原始输出：", repr(raw[:600]))


def main():
    print("PORT =", PORT)
    fd = m.open_port()
    try:
        # 建立一个稳定的回读通道；若 print 正常，这段也能看到。
        out = raw_exec(fd, "print('MINI_PROBE_OK', 1+1)\n", 1.5)
        print("print 回读：", repr(out))

        show("系统信息", fd,
             "(__import__('sys').version, __import__('machine').freq(), "
             "__import__('gc').mem_free())")
        show("根目录", fd, "__import__('os').listdir('/')")

        # 只报告模块是否存在，不导入未知模块，避免触发副作用。
        show("常见模块是否存在", fd,
             "[(n, n in __import__('sys').modules) for n in "
             "('sensor','controlBoard','actuator','basic','forNewPy1_241113')]")

        # 逐个尝试导入常见模块并列出相关名字。导入本身在标准 MicroPython 中无副作用，
        # 但若某模块有开机自检副作用，可通过下面的 KNOWN_MODULES 裁剪列表。
        KNOWN_MODULES = ("sensor", "controlBoard", "actuator", "basic")
        keywords = ("read", "motor", "key", "button", "infrared", "track",
                    "led", "light", "sound", "play", "pwm", "pin")
        for name in KNOWN_MODULES:
            expr = (
                "(lambda m: [n for n in dir(m) "
                "if any(k in n.lower() for k in %r)])(__import__('%s'))"
                % (list(keywords), name)
            )
            show("模块 %s 的相关名字" % name, fd, expr, timeout=4.0)
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
