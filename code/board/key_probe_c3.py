# AlphaPi C3 限时按键采集：60 秒、10Hz，跑完自动退出，不常驻。
# 权威读法（反编译确认）：cb.Update() 后 status_list[0:3] = A/B/C
import controlBoard as cb, time

LOG = 'keystore.txt'
f = open(LOG, 'a')
f.write('=== PROBE START 60s (10Hz) ===\n')
f.flush()

cb.Update()
prev = tuple(cb.status_list[0:3])
f.write('INIT A%d B%d C%d\n' % prev)
f.flush()
print('START', prev)

t0 = time.ticks_ms()
n = 0
changed = 0
while time.ticks_diff(time.ticks_ms(), t0) < 60000:
    cb.Update()
    cur = tuple(cb.status_list[0:3])
    if cur != prev:
        changed += 1
        line = 'KEYS A%d B%d C%d @%dms' % (
            cur[0], cur[1], cur[2], time.ticks_diff(time.ticks_ms(), t0))
        f.write(line + '\n')
        f.flush()
        print(line)
        prev = cur
    n += 1
    time.sleep_ms(100)

f.write('=== PROBE END polls=%d changes=%d ===\n' % (n, changed))
f.close()
print('DONE polls=%d changes=%d' % (n, changed))
