# Alpha Pi One S 第 1 课：让彩色屏幕显示 HELLO
# 只做显示，不读按键、不放声音。适合第一次接触 One S。
# 关键：One S 的 print() 不会回传到电脑，所以程序里不靠 print 判断成功，
#       直接看屏幕即可。

from forNewPy1_241113 import *   # 厂方提供的"工具箱"
initPy1()                        # 开机第一步：叫醒屏幕和协处理器

# 屏幕是 160x128（横着用）。清成蓝色当背景。
tft.fill(0x0000FF)               # 蓝色（早期实测验证过的 RGB565 写法）

# 在屏幕中间写上 HELLO。
# 注意：只能用 showStringWithXY，不能用底层的 tft.text（会死机）。
# 坐标要用整数，不能有小数点。
showStringWithXY(55, 55, "HELLO")

# 保持程序不结束，否则屏幕可能一闪而过。
while True:
    time.sleep_ms(500)
