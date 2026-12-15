# AlphaPi C3 安全待机 main.py（无人值守用，绝不调用 Update）
# 反编译已证明按键机制：Update()->status_list[0:3]=A/B/C，按下=1。
# 因持续 Update() 会累积卡死协处理器，此处不轮询，保持板子可用。
# 需要按键实测时，有人在场的短时窗口运行 key_test.py。
import time
print("AlphaPi C3 standby; keys: Update()->status_list[0:3] A/B/C")
while True:
    time.sleep(1)
