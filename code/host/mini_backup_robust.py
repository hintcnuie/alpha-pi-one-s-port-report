#!/usr/bin/env python3
"""
稳健分块备份 Alpha Pi Mini 的 4MB Flash。

背景：esptool 自带的 read_flash 在一次性读取大块时，USB CDC 偶发丢字节
（expected 0x1000 but received 0xffd），导致整片读取失败。
本脚本改为逐块（默认 0x1000）读取，每块独立发 READ_FLASH 命令、独立 MD5 校验，
某块失败就重试该块，成功才向前推进。全部成功后拼接成完整镜像并打印 SHA256。

用法（在项目 conda 环境 alphapi 内）:
    python code/host/mini_backup_robust.py --port /dev/cu.usbmodemAlphaPi_MINI2 \
        --size 0x400000 --out alphapi_mini_full_4MB_backup.bin

注意：只读操作，不会写入/擦除 Flash。
"""
import argparse
import hashlib
import struct
import sys
import time

from esptool import loader, targets
from esptool.loader import FatalError
from esptool.util import hexify


def parse_int(s: str) -> int:
    return int(s, 0)


def read_one_block(esp, offset: int, block_size: int) -> bytes:
    """读取单个块并做 MD5 校验；失败抛异常。"""
    # READ_FLASH 命令格式与 ESPLoader.read_flash 一致：
    #   struct.pack('<IIII', offset, length, sector_size, 64)
    # 关键：READ_FLASH 的 sector_size 参数对这块板的原生 USB 极其敏感。
    # esptool 默认用 FLASH_SECTOR_SIZE=0x1000，会导致每块稳定丢字节（0xffd）
    # 并让芯片假死。实测 sector_size=0x40 时传输完全可靠（digest 校验通过）。
    sector_size = 0x40
    esp.check_command(
        "read flash block",
        esp.ESP_CMDS["READ_FLASH"],
        struct.pack("<IIII", offset, block_size, sector_size, 64),
    )
    data = b""
    while len(data) < block_size:
        esp._port.timeout = 5
        p = esp.read()
        data += p
        if len(data) < block_size and len(p) < sector_size:
            raise FatalError(
                "short frame: expected %#x got %#x" % (sector_size, len(p))
            )
        esp.write(struct.pack("<I", len(data)))
    if len(data) != block_size:
        raise FatalError("block length mismatch: %d" % len(data))
    digest_frame = esp.read()
    if len(digest_frame) != 16:
        raise FatalError("bad digest frame: %s" % hexify(digest_frame))
    expected = hexify(digest_frame).upper()
    actual = hashlib.md5(data).hexdigest().upper()
    if expected != actual:
        raise FatalError("digest mismatch exp=%s got=%s" % (expected, actual))
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="/dev/cu.usbmodemAlphaPi_MINI2")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--size", type=parse_int, default=0x400000)
    ap.add_argument("--block", type=parse_int, default=0x1000)
    ap.add_argument("--out", default="alphapi_mini_full_4MB_backup.bin")
    ap.add_argument("--retries", type=int, default=8)
    args = ap.parse_args()

    print("connecting to %s @ %d ..." % (args.port, args.baud))
    esp = targets.ESP32C3ROM(args.port, args.baud, trace_enabled=False)
    esp.connect(mode="default-reset", attempts=10, detecting=False)
    print("chip: %s" % esp.CHIP_NAME)
    # upload stub explicitly (or reuse a healthy one)
    try:
        from esptool.cmds import run_stub

        esp = run_stub(esp)
        print("stub running")
    except Exception as e:
        print("run_stub raised (may already be running): %s" % e, file=sys.stderr)

    total = args.size
    bs = args.block
    nblocks = (total + bs - 1) // bs
    out = bytearray(total)
    t0 = time.time()
    for i in range(nblocks):
        off = i * bs
        cur = min(bs, total - off)
        ok = False
        for attempt in range(1, args.retries + 1):
            try:
                blk = read_one_block(esp, off, cur)
                out[off : off + cur] = blk
                ok = True
                break
            except Exception as e:
                print("  block %04d @%#08x attempt %d failed: %s" % (i, off, attempt, e),
                      file=sys.stderr)
                time.sleep(0.05)
        if not ok:
            print("FAILED to read block %d @%#x after %d retries; aborting." %
                  (i, off, args.retries), file=sys.stderr)
            sys.exit(2)
        if i % 16 == 0 or i == nblocks - 1:
            print("read %d/%d blocks (%d%%)" % (i + 1, nblocks, (i + 1) * 100 // nblocks))

    with open(args.out, "wb") as f:
        f.write(out)
    sha = hashlib.sha256(out).hexdigest()
    print("WROTE %s (%d bytes)" % (args.out, len(out)))
    print("SHA256 %s" % sha)
    print("elapsed %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
