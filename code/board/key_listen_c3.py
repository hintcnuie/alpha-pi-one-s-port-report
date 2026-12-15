# AlphaPi C3 按键长期监听器
# 反编译 controlBoard.Update() 证实按键直连 GPIO，按下=1，经 Update 写入 status_list[0:3]
#   status_list[0]=A, [1]=B, [2]=C
# 以 20Hz 安全轮询（避免 demo07 的 125Hz 导致协处理器队列溢出卡死），
# 记录每次按键变化到 keystore.txt，方便无人值守后回读验证。
import time
import controlBoard as cb

LOG = "keystore.txt"

def log(msg):
    try:
        f = open(LOG, "a")
        f.write(msg + "\n")
        f.close()
    except Exception:
        pass

def read_keys():
    cb.Update()
    return tuple(cb.status_list[i] for i in range(3))

log("=== LISTEN START === prev=%s" % (str(read_keys()),))
prev = read_keys()
changed = 0
# 运行约 12 小时后自动停止（20Hz × 3600 × 12），避免无限占用
for _ in range(20 * 3600 * 12):
    time.sleep_ms(50)
    try:
        cur = read_keys()
    except Exception as e:
        log("ERR " + str(e))
        break
    if cur != prev:
        log("KEYS A%d B%d C%d" % cur)
        prev = cur
        changed += 1
log("=== LISTEN END changed=%d ===" % changed)
