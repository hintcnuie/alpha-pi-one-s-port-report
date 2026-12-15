#!/usr/bin/env python3
# 可复用 MicroPython 串口助手（AlphaPi Zero / One S，自动探测端口）
import os, termios, time, sys, ast

import glob as _glob

def _detect_port():
    # 端口名会随固件/系统变化。若同时插着多块板，按优先级选择，避免误刷/误连。
    # 需要操作 Mini 时，可在调用方显式设置 m.PORT = "/dev/cu.usbmodemAlphaPi_MINI2"。
    for pat in (
        "/dev/cu.usbmodemAlphaPi_ONES2*",
        "/dev/cu.usbmodemAlphaPi2*",
        "/dev/cu.usbmodemAlphaPi_MINI2*",
        "/dev/cu.usbmodemAlphaPi*",
        "/dev/cu.usbmodem*",
    ):
        hits = sorted(_glob.glob(pat))
        if hits:
            return hits[0]
    return "/dev/cu.usbmodemAlphaPi_ONES2"

PORT = _detect_port()

def open_port():
    fd = os.open(PORT, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    a = termios.tcgetattr(fd)
    a[0] = 0; a[1] = 0
    a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
    a[3] = 0
    a[4] = termios.B115200; a[5] = termios.B115200
    termios.tcsetattr(fd, termios.TCSANOW, a)
    return fd

def drain(fd, t=0.8):
    b = b""; e = time.time() + t
    while time.time() < e:
        try:
            c = os.read(fd, 4096)
            if c: b += c
        except OSError:
            pass
        time.sleep(0.04)
    return b.decode("utf-8", "replace")

def repl(fd, cmd, t=1.2):
    os.write(fd, cmd.encode() + b"\r")
    return drain(fd, t)

def _write_all(fd, data):
    if isinstance(data, str):
        data = data.encode()
    i = 0
    while i < len(data):
        try:
            n = os.write(fd, data[i:])
            i += n
        except OSError:
            time.sleep(0.02)


def raw_exec(fd, code, t=1.5):
    # 进 raw REPL 执行一段代码，返回 stdout/err 文本
    os.write(fd, b"\x03\x03")
    drain(fd, 0.3)
    os.write(fd, b"\x01")
    time.sleep(0.2)
    drain(fd, 0.2)
    _write_all(fd, code)
    os.write(fd, b"\x04")
    out = drain(fd, t)
    os.write(fd, b"\x02")
    drain(fd, 0.2)
    return out

def put_file(fd, name, content):
    # 用 repr 安全写文件
    if isinstance(content, str):
        content = content.encode("utf-8")
    rep = repr(content)
    code = "import os\nf=open(%r,'wb'); f.write(%s); f.close()\nprint('OK', len(%s))\n" % (name, rep, rep)
    return raw_exec(fd, code, 1.5)

def get_file(fd, name):
    code = "print(open(%r,'rb').read().decode('utf-8'))\n" % name
    return raw_exec(fd, code, 1.5)

if __name__ == "__main__":
    fd = open_port()
    print("== print 回读测试 ==")
    print(raw_exec(fd, "print(1+1)\n"))
    print("== hal 目录 ==")
    print(raw_exec(fd, "import hal\nprint([x for x in dir(hal) if not x.startswith('__')])\n"))
    os.close(fd)

def probe2():
    fd = open_port()
    print("== 异常消息回读 ==")
    print(raw_exec(fd, "raise Exception('BACKUP_MARKER_123')\n"))
    print("== help(hal) ==")
    print(repl(fd, "help(hal)", 1.5))
    os.close(fd)
