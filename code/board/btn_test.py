# 按键测试：上排 K1..K4 直读引脚，下排 A..D 走 isPressed
from forNewPy1_241113 import *
import st7789, time

initPy1()
tft.fill(st7789.BLACK)

while True:
    v = [key1.value(), key2.value(), key3.value(), key4.value()]
    w = [isPressed("A"), isPressed("B"), isPressed("C"), isPressed("D")]
    tft.fill(st7789.BLACK)
    showStringWithXY(4, 4, "KEY TEST")
    showStringWithXY(4, 22, "K1:%d K2:%d" % (v[0], v[1]))
    showStringWithXY(4, 38, "K3:%d K4:%d" % (v[2], v[3]))
    showStringWithXY(4, 60, "A:%d B:%d" % (w[0], w[1]))
    showStringWithXY(4, 76, "C:%d D:%d" % (w[2], w[3]))
    time.sleep_ms(100)
