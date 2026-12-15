#!/usr/bin/env python3
"""在板上限时运行 key_probe_c3.py（60 秒），期间请按 A/B/C。"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import mp_serial as m

fd = m.open_port()
src = os.path.join(os.path.dirname(__file__), '..', 'board', 'key_probe_c3.py')
code = open(src, encoding='utf-8').read()
print('=== 启动 60 秒按键采集，现在请按 A/B/C ===', flush=True)
out = m.raw_exec(fd, code, 70)
print(out)
os.close(fd)
