#!/usr/bin/env python3
"""按时间点把默认音效拼成一条音效轨（48k 立体声 wav），给 HyperFrames 的 <audio> 用。
音效在旁边的 `音效/`：每个文件的开头就是事件时刻（「嗖」最响处在开头 0.25 秒后，对准窗口滑到一半），
按原样叠加就是对好的音量（叠在 −14 LUFS 的人声上，手机外放听着刚好）。
用法：python3 音效轨.py 事件.json 时长秒 -o sfx.wav [--倍速 1.1] [--音量 0]
  事件.json：{"嗖": [6.2, 11.58], "啵": [0.2, 2.08], "纸": [6.62], "哒": [9.95], "咚": [5.1], "叮": [3.3]}
  时间写成片时间轴上的秒数；整片加速时写原速时间、加 --倍速，脚本把时间除以倍速（音效本身不加速）。
  --音量：整体加减多少 dB，默认 0。"""
import argparse, json, os, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
FILES = {"嗖": "嗖_换版式", "啵": "啵_卡片弹出", "纸": "纸_照片落下", "哒": "哒_列表划线", "咚": "咚_大字砸下", "叮": "叮_闪光"}
ap = argparse.ArgumentParser(); ap.add_argument("events"); ap.add_argument("dur", type=float); ap.add_argument("-o", dest="out", required=True)
ap.add_argument("--倍速", dest="speed", type=float, default=1.0); ap.add_argument("--音量", dest="gain", type=float, default=0.0)
a = ap.parse_args()
def load(k):
    with wave.open(os.path.join(HERE, "音效", FILES[k] + ".wav")) as w:
        assert w.getframerate() == SR and w.getnchannels() == 2
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2) / 32768.0
ev = json.load(open(a.events, encoding="utf-8")); n = int(round(a.dur * SR)); mix = np.zeros((n + SR, 2)); cnt = 0
for k, ts in ev.items():
    if k not in FILES: raise SystemExit(f"没有这类音效：{k}（可用：{'、'.join(FILES)}）")
    x = load(k)
    for t in ts:
        i = int(round(t / a.speed * SR)); j = min(n + SR, i + len(x)); mix[i:j] += x[: j - i]; cnt += 1
mix = mix[:n] * 10 ** (a.gain / 20); pk = np.abs(mix).max()
with wave.open(a.out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print(f"{cnt} 个音效 → {a.out}（{a.dur:.2f} 秒，峰值 {20*np.log10(pk+1e-12):.1f} dBFS）")
