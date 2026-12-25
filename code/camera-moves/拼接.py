#!/usr/bin/env python3
"""拼接.py 输出.mp4 —— 各段画面直接拼（不重压），声音用每段的 voice.wav + sfx.wav 无损拼好，再两遍 loudnorm 到 −14 LUFS（占位素材没声音，就不调响度）。"""
import json, os, re, subprocess, sys
import numpy as np, wave
HERE = os.path.dirname(os.path.abspath(__file__)); FF, FP = "ffmpeg", "ffprobe"
P = ["片头"] + [f"Y{i}" for i in range(1, 12)]; SR = 48000
def rd(f):
    with wave.open(f) as w: return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2) / 32768.0
aud, tot = [], 0
with open(os.path.join(HERE, "list.txt"), "w") as fh:
    for p in P:
        d = os.path.join(HERE, "parts", p); n = int(subprocess.check_output([FP, "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", d + "/out.mp4"]).decode().strip().strip(","))
        L = n * SR // 30; x = np.zeros((L, 2))
        for f in ("voice.wav", "sfx.wav"): y = rd(f"{d}/{f}")[:L]; x[:len(y)] += y
        aud.append(x); print(p, "起点", round(tot / 30, 2), "帧", n); tot += n; fh.write(f"file '{d}/out.mp4'\n")
mix = np.concatenate(aud)
with wave.open(HERE + "/mix.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
N = "loudnorm=I=-14:TP=-1.5:LRA=11"
r = subprocess.run([FF, "-hide_banner", "-i", HERE + "/mix.wav", "-af", N + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(re.findall(r"\{[^{}]*\}", r)[-1])
af = "anull" if "inf" in j["input_i"] else N + f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", HERE + "/list.txt", "-i", HERE + "/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[1]], check=True)
print("总长", tot / 30, "原响度", j["input_i"])
