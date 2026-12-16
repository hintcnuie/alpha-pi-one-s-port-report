# Alpha Pi Zero —— 第 3 课 第 1 步：认识"人体感应模块"
# 接线：只插红外模块到 P1 口（GPIO 5）
# 玩法：先选好端口，运行后看红外模块亮起来；在黑色半球前挥挥手，
#       电脑上打印的数字会从 0 跳到 1。
import time
import sensor
from basic import DataStruct

IR_PIN = "5"        # ← 选好端口：P1 口就是 5 号脚（P2 是 4 号）

while True:
    v = sensor.read_infrared_sensor(DataStruct(IR_PIN))   # 读一次红外：0=没人，1=有人
    print(v)                                            # 把结果打在电脑上看
    time.sleep_ms(200)                                  # 歇 0.2 秒，再读一次
