# A/B/C 按键测试（基于反编译 controlBoard.Update 的正确读法）
# 反编译证实：Update() 里
#   status_list[0] = keys['A'].value()
#   status_list[1] = keys['B'].value()
#   status_list[2] = keys['C'].value()
# 即按键直连 GPIO，按下=1，经 Update() 刷新进 status_list。
# 用 getStatus(DataStruct('0'/'1'/'2')) 或 status_list[0:3] 读取。
#
# 注意：Update() 调用过快（>200Hz）会让协处理器队列溢出、串口假死。
# 这里限速 50ms（20Hz），并短按几次后自动停止，避免无人值守时卡死。
import time
import controlBoard as cb
from basic import DataStruct

# 不抢占 main.py 的显示，只在有按键时把状态写文件 + 串口打印
LOG = "keytest.txt"

def log(msg):
    try:
        f = open(LOG, "a")
        f.write(msg + "\n")
        f.close()
    except Exception:
        pass
    print(msg)

log("KEYTEST START")

def read_keys():
    cb.Update()
    # 用 status_list 前 3 位（A/B/C）；getStatus 等价
    return tuple(cb.status_list[i] for i in range(3))

prev = read_keys()
log("baseline=" + str(prev))
count = 0
for _ in range(200):            # 最多约 10 秒后自动退出，安全第一
    time.sleep_ms(50)
    cur = read_keys()
    if cur != prev:
        log("KEYS A%d B%d C%d" % cur)
        prev = cur
        count += 1
    if count >= 20:             # 记录 20 次变化后停止
        break
log("KEYTEST DONE")
