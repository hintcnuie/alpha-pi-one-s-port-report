# One S 按键记录员：板子自己以 20Hz 记录按键到 keystore_ones.txt，60 秒后自动结束。
# 部署后请依次按 A/B/C/D 各几次；结束后主机读 keystore_ones.txt 即知结果。
# 只调用 isPressed（厂方封装），绝不在循环里重复 initPy1()。
from forNewPy1_241113 import *
initPy1()

LOG = "keystore_ones.txt"
f = open(LOG, "w")
f.write("=== ONE S KEY PROBE 60s (20Hz) ===\n")
f.flush()

prev = [0, 0, 0, 0]
import time
t0 = time.ticks_ms()
n = 0
while time.ticks_diff(time.ticks_ms(), t0) < 60000:
    cur = [isPressed(x) for x in "ABCD"]
    for i in range(4):
        if cur[i] != prev[i]:
            f.write("%s=%d @%dms\n" % ("ABCD"[i], cur[i], time.ticks_diff(time.ticks_ms(), t0)))
            f.flush()
    prev = cur
    n += 1
    time.sleep_ms(50)

f.write("=== END polls=%d ===\n" % n)
f.close()
