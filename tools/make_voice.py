#!/usr/bin/env python3
"""把一句话做成 Alpha Pi 板子认得的"声音卡片"（.dat）。

用法：
    python tools/make_voice.py "你好呀，欢迎欢迎" welcome --voice girl_jie --upload

流程（与 kids-science/02-小学生的上板说明书.md 7.3 节一致）：
  1. 请本机 TTS Gateway 把文字念出来 -> audio/<name>_24k.wav (24kHz/16bit/mono)
  2. ffmpeg 重采样成 22050Hz / 单声道 / 8bit unsigned 裸 PCM -> audio/<name>_raw.u8
  3. 以 128 为中心做音量增益（8bit unsigned 静音=0x80）
  4. 手工拼 46 字节 WAV 头 -> audio/<name>.dat
     格式与板载原装 hello.dat 逐字节一致：
       fmt chunk=18, audiofmt=1, ch=1, rate=22050, byterate=22050,
       blockalign=1, bits=8(unsigned), cbSize=0, data@偏移46, 无 LIST chunk
  5. --upload 时调用 code/host/upload_file.py 把 .dat 传到板子根目录
"""
import argparse
import os
import struct
import subprocess
import sys
import urllib.request
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "audio")
RATE = 22050
HEAD = 46


def fetch_tts(text, voice, tts, out_wav):
    body = json.dumps({"text": text, "voice": voice}).encode("utf-8")
    req = urllib.request.Request(
        tts.rstrip("/") + "/tts",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    with open(out_wav, "wb") as f:
        f.write(data)
    return len(data)


def to_raw_u8(wav, raw):
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", wav,
         "-ar", str(RATE), "-ac", "1", "-f", "u8", raw],
        check=True,
    )
    return open(raw, "rb").read()


def build_dat(pcm, gain, out_dat):
    if gain != 1.0:
        pcm = bytes(max(0, min(255, int(128 + (b - 128) * gain))) for b in pcm)
    n = len(pcm)
    # RIFF(12) + fmt 头(8) + fmt 数据(16) + cbSize(2) + data 头(8) = 46
    header = (
        struct.pack("<4sI4s", b"RIFF", 36 + n, b"WAVE")
        + struct.pack("<4sI", b"fmt ", 18)
        + struct.pack("<HHIIHH", 1, 1, RATE, RATE, 1, 8)
        + struct.pack("<H", 0)
        + struct.pack("<4sI", b"data", n)
    )
    assert len(header) == HEAD, len(header)
    with open(out_dat, "wb") as f:
        f.write(header)
        f.write(pcm)
    lo, hi = min(pcm), max(pcm)
    return n, lo, hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text", help="要念的话，例如 你好呀，欢迎欢迎")
    ap.add_argument("name", help="卡片名（不含扩展名），例如 welcome")
    ap.add_argument("--voice", default="girl_jie", help="音色 id，见 GET /voices")
    ap.add_argument("--gain", type=float, default=1.4, help="音量倍数，默认 1.4")
    ap.add_argument("--tts", default="http://192.168.50.42:8080", help="TTS 服务地址")
    ap.add_argument("--upload", action="store_true", help="生成后上传到板子")
    a = ap.parse_args()

    os.makedirs(AUDIO, exist_ok=True)
    wav = os.path.join(AUDIO, a.name + "_24k.wav")
    raw = os.path.join(AUDIO, a.name + "_raw.u8")
    dat = os.path.join(AUDIO, a.name + ".dat")

    print("1) TTS 合成：%r / %s" % (a.text, a.voice))
    print("   -> %s (%d 字节)" % (wav, fetch_tts(a.text, a.voice, a.tts, wav)))
    print("2) 转 22050Hz / mono / 8bit unsigned")
    pcm = to_raw_u8(wav, raw)
    print("3) 增益 x%.2f，拼 46 字节头" % a.gain)
    n, lo, hi = build_dat(pcm, a.gain, dat)
    print("   -> %s (%d 字节, %.2f 秒, 振幅 %d~%d)" % (dat, HEAD + n, n / RATE, lo, hi))

    if a.upload:
        print("4) 上传到板子 %s.dat" % a.name)
        rc = subprocess.run(
            [sys.executable, os.path.join(ROOT, "code/host/upload_file.py"),
             dat, a.name + ".dat"], cwd=ROOT
        ).returncode
        if rc != 0:
            print("上传失败", rc)
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
