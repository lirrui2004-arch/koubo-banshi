#!/usr/bin/env python3
"""生成占位素材：用一个剪影代替真人口播，让几个工程不用真素材也能跑起来。
要有 ffmpeg，还要装：pip install pillow numpy
用法：在 code/ 里跑 python3 占位素材.py。已经放好的文件不会被盖掉，所以可以先换上自己的素材，再跑一次补齐剩下的。"""
import os, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(HERE, ".tmp"); os.makedirs(TMP, exist_ok=True)
FONTS = ["/System/Library/Fonts/Hiragino Sans GB.ttc", "C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/msyh.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"]
def font(size):
    for f in FONTS:
        if os.path.exists(f): return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)
def path(p):
    p = os.path.join(HERE, p); os.makedirs(os.path.dirname(p), exist_ok=True); return p

# 剪影：近景，脸占画面大半，和真素材的取景差不多
S = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
d.ellipse((-60, 1500, 1140, 2700), fill=(92, 104, 128, 255)); d.rounded_rectangle((430, 1250, 650, 1620), 60, fill=(196, 168, 148, 255))
d.ellipse((250, 520, 830, 1360), fill=(214, 186, 166, 255)); d.pieslice((228, 420, 852, 1200), 180, 360, fill=(58, 52, 50, 255))
for x in (420, 660): d.ellipse((x - 26, 900, x + 26, 952), fill=(58, 52, 50, 255))
d.rounded_rectangle((450, 1150, 630, 1186), 18, fill=(176, 96, 92, 255))
S.save(os.path.join(TMP, "person.png"))
B = Image.new("RGB", (1080, 1920), (222, 216, 204)); d = ImageDraw.Draw(B); d.rectangle((760, 0, 1080, 1920), fill=(204, 206, 210))
d.text((540, 1790), "这里换成你的口播画面", font=font(48), fill=(120, 112, 100), anchor="mm"); B.paste(S, (0, 0), S); B.save(os.path.join(TMP, "full.png"))

def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
def video(p, sec, img="full.png"):
    if not os.path.exists(path(p)):
        ff("-loop", "1", "-framerate", "30", "-i", os.path.join(TMP, img), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(sec),
           "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", path(p)); print("做好", p)
def cutout(p, sec):
    if not os.path.exists(path(p)):
        ff("-loop", "1", "-framerate", "30", "-i", os.path.join(TMP, "person.png"), "-t", str(sec), "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "34",
           "-deadline", "realtime", "-cpu-used", "8", "-auto-alt-ref", "0", path(p)); print("做好", p)
def photo(p, w, h, text, lines=False):
    if os.path.exists(path(p)): return
    im = Image.new("RGB", (w, h), (252, 251, 248) if lines else (150, 160, 176)); d = ImageDraw.Draw(im)
    if lines:
        d.text((40, 36), text, font=font(44), fill=(30, 30, 30))
        for i, y in enumerate(range(150, h - 60, 56)): d.rounded_rectangle((40, y, w - (60 if i % 4 else 420), y + 22), 8, fill=(206, 203, 196))
    else: d.text((w / 2, h / 2), text, font=font(round(h / 9)), fill=(255, 255, 255), anchor="mm")
    im.save(path(p), quality=88); print("做好", p)
def brand(folder):
    p = path(folder + "/tb_icon.png")
    if not os.path.exists(p):
        im = Image.new("RGBA", (211, 378), (255, 255, 255, 0)); ImageDraw.Draw(im).polygon([(105, 70), (205, 130), (205, 250), (105, 310), (5, 250), (5, 130)], outline=(255, 255, 255, 255), width=20); im.save(p)
    p = path(folder + "/tb_text.png")
    if not os.path.exists(p):
        f = font(118); w = int(f.getlength("YOUR BRAND")) + 8; im = Image.new("RGBA", (w, 122), (255, 255, 255, 0)); ImageDraw.Draw(im).text((4, 61), "YOUR BRAND", font=f, fill=(255, 255, 255, 255), anchor="lm"); im.save(p)

LEN = {"01": 5.989, "02": 5.944, "03": 4.623, "04": 4.666, "05f": 4.267, "06": 5.798, "07": 4.113, "08": 5.927, "09": 4.754, "10": 6.484, "11": 4.564, "12": 6.119}
job = []
job += [(video, "layouts-a-h/aroll_x1.1.mp4", 73.8), (video, "layout-c/aroll.mp4", 107.5), (video, "layout-c/salon.mp4", 6.1), (video, "small-window-3d/clips/20.mp4", 10.063)]
job += [(video, f"layouts-i-n/clips/{k}.mp4", s) for k, s in LEN.items()] + [(video, "layouts-i-n/clips/12b.mp4", LEN["12"])]
job += [(cutout, f"layouts-i-n/clips/{k}_cut.webm", LEN[k]) for k in ("01", "02", "03", "04", "05f", "07")]
job += [(video, f"camera-moves/clips/{k}.mp4", LEN[k]) for k in ("01", "02", "04", "06", "07", "08", "09", "10", "11", "12")] + [(video, "camera-moves/clips/20a.mp4", 3.6)]
with ThreadPoolExecutor(3) as ex: list(ex.map(lambda j: j[0](*j[1:]), job))
photo("layouts-a-h/p_award.jpg", 1440, 816, "你的照片 1"); photo("layouts-a-h/p_group.jpg", 1000, 462, "你的照片 2")
for i in (1, 2, 3): photo(f"layout-c/photo-{i}.jpg", 1300, 900, f"你的照片 {i}")
photo("small-window-3d/xh.jpg", 1478, 1194, "你的截图：主卡片", True); photo("small-window-3d/hn.jpg", 1179, 657, "你的截图：后面虚化的", True)
photo("camera-moves/p11.jpg", 1300, 975, "你的照片 1"); photo("camera-moves/p12.jpg", 1300, 975, "你的照片 2"); photo("camera-moves/xh.jpg", 1478, 1194, "你的截图", True)
brand("small-window-3d"); brand("camera-moves")
print("占位素材齐了")
