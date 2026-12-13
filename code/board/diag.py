# 综合探针：绘图 + 按键 + 蜂鸣器直驱（不调用 tft.text / lightOn）
from forNewPy1_241113 import *
import st7789, machine, time

initPy1()
tft.fill(st7789.BLACK)
tft.fill_rect(2, 2, 30, 12, st7789.BLUE)
tft.fill_circle(20, 24, 6, st7789.YELLOW)
showStringWithXY(4, 4, "hi")
a = isPressed("A")
b = isPressed("B")
p = machine.PWM(machine.Pin(21), freq=1000, duty=512)
time.sleep_ms(120)
p.deinit()
raise Exception("ok A=%s B=%s" % (repr(a), repr(b)))
