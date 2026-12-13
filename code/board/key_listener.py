# 按键诊断 v7：纯净上拉输入，直读 13/12/11/10，双边沿追加记录
from machine import Pin
import time

PINS = [13, 12, 11, 10]
ps = [Pin(p, Pin.IN, Pin.PULL_UP) for p in PINS]
last = {"s": ""}

def snap():
    return " ".join("k%d=%d" % (i + 1, x.value()) for i, x in enumerate(ps))

while True:
    s = snap()
    if s != last["s"]:
        f = open("lastkey.txt", "a")
        f.write(s + "\n")
        f.close()
        last["s"] = s
    time.sleep_ms(20)
