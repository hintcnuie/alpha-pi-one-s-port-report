#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
给 ESP32-C3 Super Mini 一键设置 Wi-Fi（板子跑 MicroPython 时使用）。

用法（在项目根目录的终端里）：
    python3 tools/wifi_setup.py
    python3 tools/wifi_setup.py --port /dev/cu.usbmodem143201

运行后按提示输入 Wi-Fi 名称、Wi-Fi 密码（密码不回显），脚本会通过 USB 串口
直接在板子上执行 network.WLAN(...).connect(...)，然后打印连接结果与对时结果。

密码只活在这一个进程的内存里：
  - 不写任何文件、不生成密文、不进 git、不进命令历史；
  - 不作为命令行参数传给别的程序（直接写串口，进程列表里也看不到）；
  - 连上后立刻从变量里删掉，进程一结束就彻底消失。

小知识：ESP32 芯片自己会把最后一次成功的 Wi-Fi 凭据存在板子的 NVS 里，
这是"板子记住 Wi-Fi"的硬件行为；本脚本不会在电脑或代码里存密码。
"""

import getpass
import glob
import sys
import time

import serial

DEFAULT_SSID = "CocoLink"
BAUDRATE = 115200

PORT_PATTERNS = [
    "/dev/cu.usbmodem*",        # ESP32-C3 原生 USB Serial/JTAG（本机就是它）
    "/dev/cu.wchusbserial*",    # CH340 / CH343 等 USB 转串口
    "/dev/cu.usbserial*",       # FT232 等
    "/dev/cu.SLAB_USBtoUART*",  # CP210x
    "/dev/ttyACM*",
    "/dev/ttyUSB*",
]

# 在板子上跑的 MicroPython 代码。{ssid}/{pw} 会被替换成安全的字符串字面量。
# 注意：这个固件不支持 sta.status('reasons')，只能读 sta.status() 的数值。
BOARD_CODE = """\
import network, time
_ssid = {ssid}
_pw = {pw}
sta = network.WLAN(network.STA_IF)
sta.active(True)
_codes = {{}}
for _n in dir(network):
    if _n.startswith('STAT_'):
        _codes[getattr(network, _n)] = _n
if not sta.isconnected():
    try:
        sta.disconnect()
    except Exception:
        pass
    sta.connect(_ssid, _pw)
    _last = None
    for _i in range(100):
        if sta.isconnected():
            break
        _st = sta.status()
        if _st != 1001 and _st != _last:
            print('WIFI_STATE', _st, _codes.get(_st, 'ESP_IDF_REASON'))
        _last = _st
        time.sleep_ms(250)
print('WIFI_CONNECTED', sta.isconnected())
if sta.isconnected():
    print('WIFI_IP', sta.ifconfig()[0])
    try:
        print('WIFI_RSSI', sta.status('rssi'))
    except Exception:
        pass
    try:
        import ntptime
        ntptime.settime()
        print('NTP_OK', time.localtime())
    except Exception as _e:
        print('NTP_FAIL', _e)
else:
    print('WIFI_STATUS', sta.status(), _codes.get(sta.status(), 'ESP_IDF_REASON'))
    try:
        sta.disconnect()
    except Exception:
        pass
    time.sleep_ms(1200)
    try:
        _r = sta.scan()
        print('SCAN_COUNT', len(_r))
        for _x in _r:
            print('SCAN_AP', _x[0], _x[2], _x[3], _x[4])
    except Exception as _e:
        print('SCAN_FAIL', _e)
"""

# status() 数值的含义（ESP32 端口：1000/1001/1010 是 MicroPython 状态，
# 2xx 是 ESP-IDF 的断开原因，2 是 WIFI_REASON_AUTH_EXPIRE）。
STATUS_HINTS = {
    2: "认证超时（AUTH_EXPIRE）——多半是密码或加密方式没被路由器接受",
    200: "AP 信号太弱/丢包（BEACON_TIMEOUT）",
    201: "找不到这个 Wi-Fi 名称（NO_AP_FOUND）",
    202: "密码错误（WRONG_PASSWORD）",
    203: "关联失败（ASSOC_FAIL）",
    204: "握手超时（HANDSHAKE_TIMEOUT）——多为密码或加密方式不匹配",
    210: "找不到安全设置兼容的 AP",
    211: "AP 不满足认证模式阈值",
    212: "AP 不满足信号强度阈值",
    1000: "空闲，没有在连接（STAT_IDLE）",
    1001: "仍在反复重连、没拿到 IP（STAT_CONNECTING）",
    1010: "已连上并拿到 IP（STAT_GOT_IP）",
}
AUTH_NAMES = {
    0: "开放", 1: "WEP", 2: "WPA", 3: "WPA2", 4: "WPA/WPA2",
    5: "WPA3", 6: "WPA2/WPA3", 7: "WAPI",
}


def find_ports():
    """列出看起来像开发板的串口（蓝牙、打印机等不会被匹配到）。"""
    ports = []
    for pat in PORT_PATTERNS:
        for p in sorted(glob.glob(pat)):
            if p not in ports:
                ports.append(p)
    return ports


def mp_str(s):
    """把字符串变成 MicroPython 源码里的字符串字面量。

    中文等 UTF-8 字符要原样放进代码（实测 ap.config(ssid="C3-小课堂") 可用）；
    不能用 '\\xNN' 逐字节拼 —— MicroPython 会把 \\xNN 当 Unicode 码点再编码成
    UTF-8，中文会被二次编码成乱码。只转义引号、反斜杠和 ASCII 控制字符。
    """
    out = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == "'":
            out.append("\\'")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append("\\x%02x" % ord(ch))
        else:
            out.append(ch)
    return "'" + "".join(out) + "'"


def raw_repl(port, code, timeout=60):
    """进 raw REPL 执行一段代码，返回 (stdout_bytes, stderr_bytes)。"""
    ser = serial.Serial(port, BAUDRATE, timeout=0.2)
    try:
        # 先中断板子上可能正在跑的程序，再进 raw REPL
        ser.write(b"\r\x03\x03")
        time.sleep(0.2)
        ser.reset_input_buffer()
        ser.write(b"\r\x01")
        time.sleep(0.3)
        enter = ser.read(300)
        if b"raw REPL" not in enter:
            raise RuntimeError("没能进入 raw REPL，板子回应：%r" % enter)

        # raw REPL 不回显输入的代码，密码不会出现在屏幕上
        ser.write(code.encode("utf-8") + b"\x04")
        buf = b""
        deadline = time.time() + timeout
        while time.time() < deadline:
            chunk = ser.read(1024)
            if chunk:
                buf += chunk
            if b"\x04>" in buf:
                break
        if b"\x04>" not in buf:
            raise RuntimeError("板子没有返回结果（超时），收到：%r" % buf[:200])

        body = buf.split(b"\x04>", 1)[0]
        if body.startswith(b"OK"):
            body = body[2:]
        parts = body.split(b"\x04")
        return parts[0], parts[1] if len(parts) > 1 else b""
    finally:
        # Ctrl-B 回到友好 REPL，板子恢复到可以照常用 screen / REPL 的状态
        try:
            ser.write(b"\r\x02")
            time.sleep(0.2)
        finally:
            ser.close()


def scrub(data, pw):
    """万一板子报错打印了源码，也不能把密码漏到屏幕上。"""
    for secret in (pw.encode("utf-8"), mp_str(pw).encode("utf-8")):
        if secret:
            data = data.replace(secret, "<已隐藏>".encode("utf-8"))
    return data


def main():
    argv = sys.argv[1:]
    port = None
    if "--port" in argv:
        i = argv.index("--port")
        if i + 1 >= len(argv):
            print("--port 后面要跟串口路径", file=sys.stderr)
            return 1
        port = argv[i + 1]

    if port is None:
        ports = find_ports()
        if not ports:
            print("没找到串口。确认板子已用 USB 线插上，或手动指定："
                  "python3 tools/wifi_setup.py --port /dev/cu.usbmodem143201", file=sys.stderr)
            return 1
        print("找到串口：")
        for i, p in enumerate(ports, 1):
            print("  [%d] %s" % (i, p))
        if len(ports) == 1:
            port = ports[0]
        else:
            ans = input("用哪一个？直接回车选 [1]：").strip()
            try:
                port = ports[int(ans) - 1] if ans else ports[0]
            except (ValueError, IndexError):
                print("选择无效", file=sys.stderr)
                return 1
    print("使用串口：%s\n" % port)

    try:
        ssid = input("Wi-Fi 名称（直接回车用 %s）：" % DEFAULT_SSID).strip() or DEFAULT_SSID
        pw = getpass.getpass("Wi-Fi 密码（输入时屏幕不显示）：")
    except (EOFError, KeyboardInterrupt):
        print("\n已取消。", file=sys.stderr)
        return 1
    if not pw:
        print("密码为空，已取消。", file=sys.stderr)
        return 1

    print("\n正在让板子联网，最多等 25 秒……")
    code = BOARD_CODE.format(ssid=mp_str(ssid), pw=mp_str(pw))
    try:
        out, err = raw_repl(port, code)
        # 脱敏要在密码还在内存里时做完
        out, err = scrub(out, pw), scrub(err, pw)
    except Exception as e:
        print("串口通信失败：%s" % e, file=sys.stderr)
        return 1
    finally:
        # 密码用完即弃：不写文件、不打印、不留变量
        del pw, code

    text = (out + err).decode("utf-8", "replace").strip()
    print("\n--- 板子返回 ---")
    if text:
        print(text)
    print("--- 返回结束 ---")

    if "WIFI_CONNECTED True" in text:
        ip = ""
        for line in text.splitlines():
            if line.startswith("WIFI_IP "):
                ip = line.split(" ", 1)[1].strip()
        print("\n✅ 联网成功！IP：%s" % (ip or "（未读到）"))
        if "NTP_OK" in text:
            print("✅ 已顺手联网对时（ntptime.settime 通过）")
        else:
            print("（对时没成功，不影响联网；可以稍后再试）")
        return 0

    status_code = None
    aps = []
    states = []
    for line in text.splitlines():
        if line.startswith("WIFI_STATUS "):
            try:
                status_code = int(line.split()[1])
            except (ValueError, IndexError):
                pass
        elif line.startswith("WIFI_STATE ") and line not in states:
            states.append(line)
        elif line.startswith("SCAN_AP "):
            p = line.split()
            try:
                name = p[1]
                if name.startswith("b'") and name.endswith("'"):
                    name = name[2:-1]
                auth = AUTH_NAMES.get(int(p[4]), "auth" + p[4])
                aps.append("   • %s  ch%s  %s dBm  %s" % (name, p[2], p[3], auth))
            except (ValueError, IndexError):
                pass

    print("\n❌ 没连上。")
    if status_code is not None:
        print("状态码 %s：%s" % (status_code, STATUS_HINTS.get(status_code, "未收录的状态")))
    if states:
        print("等待期间出现过的状态：%s" % "; ".join(states))
    if aps:
        print("板子现在能看到的 Wi-Fi：")
        print("\n".join(aps))
    if any("STAT_WRONG_PASSWORD" in s for s in states):
        print("\n板上明确报过 STAT_WRONG_PASSWORD（202）：密码不对，重新敲一次基本就好。")
    elif status_code == 1001:
        print("\n板子一直在重连（1001=STAT_CONNECTING），最常见原因是密码没被路由器接受。")
    elif status_code in (2, 202, 204):
        print("\n认证/握手失败，基本可以锁定在密码或加密方式上。")
    elif status_code in (200, 201, 210, 211, 212):
        print("\nAP 可见性问题：核对名称、距离与路由器的 2.4GHz/安全设置。")

    print("\n建议按顺序检查：")
    print("   1) 密码：输入时屏幕不显示，最容易打错；粘贴时别带空格或换行，再跑一次慢慢敲；")
    print("   2) 名称：和手机连的是不是同一个（上面列出了板子看到的 Wi-Fi）；")
    print("   3) 路由器：2.4GHz、WPA2，没开 MAC 过滤或「仅 WPA3」；")
    print("   4) 串口：python3 tools/wifi_setup.py --port /dev/cu.usbmodem143201")
    print("\n（脚本已让板子 disconnect()，不会一直在后台重试。）")
    return 1


if __name__ == "__main__":
    sys.exit(main())
