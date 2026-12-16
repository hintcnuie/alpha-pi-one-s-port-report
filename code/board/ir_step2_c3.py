# Alpha Pi Zero —— 第 3 课 第 2 步：接上 RGB 彩灯板，让它有规律地闪烁
# 接线：P1 接红外模块（GPIO 5），P2 接 RGB 彩灯板（GPIO 4）
# 玩法：保留第 1 步读红外的代码，再添几行让 14 颗彩灯一闪一闪。
import time
import sensor
import actuator
from basic import DataStruct

IR_PIN = "5"        # P1 口：红外模块
RGB_PIN = "4"       # P2 口：RGB 彩灯板

# ↓↓↓ 下面这些是第 2 步新加的 ↓↓↓
actuator.InitNP(DataStruct(RGB_PIN))         # 认一认 P2 口上的 14 颗彩灯
actuator.SetBrightness(DataStruct("60"))     # 亮度 0～100


def clear():
    # 把 14 颗灯全部熄灭（程序里 0～13，对应板上的 1～14 号）
    for i in range(14):
        actuator.setPixelColor(DataStruct(str(i)), DataStruct(0))


while True:
    v = sensor.read_infrared_sensor(DataStruct(IR_PIN))   # 第 1 步的代码：还在读红外
    print(v)

    actuator.ShowRainbow()      # 新加：亮起一整圈彩虹
    time.sleep_ms(500)          # 等半秒
    clear()                     # 新加：全部熄灭
    time.sleep_ms(500)          # 再等半秒 —— 一闪一闪，很有规律
