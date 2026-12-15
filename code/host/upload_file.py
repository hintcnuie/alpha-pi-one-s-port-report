#!/usr/bin/env python3
"""稳健分块上传本地文件到板子文件系统（避免大 raw REPL 写入冲垮串口）。

用法: python3 code/host/upload_file.py <本地路径> <板上文件名>
每块 base64 编码后追加写入临时文件，逐块等待确认标记，最后改名。
"""
import sys, os, time, base64
sys.path.insert(0, os.path.dirname(__file__))
import mp_serial as m

CHUNK = 512  # 每块原始字节数（base64 后约 684 字符）


def drain_until(fd, marker, timeout=3.0):
    """读到 marker 即返回，不必等满 timeout。"""
    buf = b""
    end = time.time() + timeout
    while time.time() < end:
        try:
            c = os.read(fd, 4096)
            if c:
                buf += c
                if marker.encode() in buf:
                    return buf.decode("utf-8", "replace")
        except OSError:
            pass
        time.sleep(0.01)
    return buf.decode("utf-8", "replace")


def raw_block(fd, code, marker, timeout=3.0):
    os.write(fd, b"\x03\x03"); m.drain(fd, 0.15)
    os.write(fd, b"\x01"); time.sleep(0.08); m.drain(fd, 0.08)
    m._write_all(fd, code)
    os.write(fd, b"\x04"); time.sleep(0.05)
    out = drain_until(fd, marker, timeout)
    os.write(fd, b"\x02"); time.sleep(0.02)
    return out


def main():
    local, remote = sys.argv[1], sys.argv[2]
    data = open(local, "rb").read()
    fd = m.open_port()

    # 打断当前程序
    for _ in range(3):
        os.write(fd, b"\x03"); time.sleep(0.08)
    m.drain(fd, 0.2)

    tmp = remote + ".part"
    raw_block(fd, "f=open(%r,'wb');f.close();print('INIT')" % tmp, "INIT", 1.5)

    total = (len(data) + CHUNK - 1) // CHUNK
    t0 = time.time()
    for i in range(total):
        chunk = data[i * CHUNK:(i + 1) * CHUNK]
        b64 = base64.b64encode(chunk).decode()
        code = ("import ubinascii\n"
                "f=open(%r,'ab')\n"
                "f.write(ubinascii.a2b_base64(%r))\n"
                "f.close()\n"
                "print('OK%d')\n" % (tmp, b64, i))
        out = raw_block(fd, code, "OK%d" % i, 3.0)
        if "OK%d" % i not in out:
            print("CHUNK %d FAILED: %r" % (i, out[:200]))
            os.close(fd)
            return False
        if i % 20 == 0 or i == total - 1:
            print("chunk %d/%d (%.0fs)" % (i + 1, total, time.time() - t0), flush=True)

    # 校验大小并改名
    code = ("import os\n"
            "sz=os.stat(%r)[6]\n"
            "print('SIZE',sz)\n"
            "os.rename(%r,%r)\n"
            "print('RENAMED')\n" % (tmp, tmp, remote))
    out = raw_block(fd, code, "RENAMED", 2.5)
    print("final:", repr(out))
    print("expected size:", len(data), "elapsed: %.0fs" % (time.time() - t0))
    os.close(fd)
    return ("SIZE %d" % len(data)) in out


if __name__ == "__main__":
    ok = main()
    sys.exit(0 if ok else 1)
