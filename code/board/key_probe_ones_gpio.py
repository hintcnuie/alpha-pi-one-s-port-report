# One S 按键诊断：同时记录厂方 isPressed 与 key1..4 的 GPIO 电平，60 秒 20Hz。
# 请在运行后 60 秒内依次按 A/B/C/D 各几次。
from forNewPy1_241113 import *
initPy1()
import time

LOG = "keystore_ones_gpio.txt"
f = open(LOG, "w")
f.write("=== GPIO+isPressed PROBE 60s ===\n")
f.flush()

prev = (0, 0, 0, 0, 0, 0, 0, 0)
def snap():
    # key1..4 直读 GPIO；isPressed 读厂方状态
    gpio = (key1.value(), key2.value(), key3.value(), key4.value())
    ip = (isPressed("A"), isPressed("B"), isPressed("C"), isPressed("D"))
    return gpio + ip

prev = snap()
f.write("INIT gpio=%s isp=%s\n" % (str(prev[:4]), str(prev[4:])))
f.flush()

t0 = time.ticks_ms()
n = 0
while time.ticks_diff(time.ticks_ms(), t0) < 60000:
    cur = snap()
    if cur != prev:
        f.write("gpio=%s isp=%s @%dms\n" % (
            str(cur[:4]), str(cur[4:]), time.ticks_diff(time.ticks_ms(), t0)))
        f.flush()
    prev = cur
    n += 1
    time.sleep_ms(50)

f.write("=== END polls=%d ===\n" % n)
f.close()
