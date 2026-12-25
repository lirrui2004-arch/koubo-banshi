#!/usr/bin/env python3
"""视频人像抠像：RobustVideoMatting 管边缘和发丝，MediaPipe 人像分割（头发、皮肤、衣服）管「哪里算人」，
两者相乘：RVM 多抠进来的门框、窗帘被 MediaPipe 卡掉，MediaPipe 粗糙的边由 RVM 的细边代替。
出 VP9 透明视频（yuva420p）。人身上用原片像素（和同一条原片叠在一起没有色差），半透明边缘用 RVM 算出的前景色。
要装：pip install numpy onnxruntime mediapipe opencv-contrib-python
模型放在 models/：rvm_mobilenetv3_fp32.onnx（GitHub PeterL1n/RobustVideoMatting 的 v1.0.0）、selfie_multiclass.tflite（MediaPipe 官网 Image Segmenter 页面的 SelfieMulticlass）。
用法：python3 matte.py 输入.mp4 输出.webm [--ds 0.25] [--预览 10,60]（把这几帧叠在黄底上存成 jpg）"""
import argparse, os, subprocess, time, json
import numpy as np, onnxruntime as ort, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--ds", type=float, default=0.25); ap.add_argument("--预览", dest="prev", default="")
ap.add_argument("--信任区", dest="trust", default="", help="x0,y0,x1,y1：这块只用 RVM（手里拿着杯子之类，MediaPipe 只抠一半会变成残影）")
a = ap.parse_args()
MODELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
FF, FP = "ffmpeg", "ffprobe"
info = json.loads(subprocess.check_output([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", a.inp]))["streams"][0]
W, H, R = info["width"], info["height"], info["r_frame_rate"]; fps = eval(R)
sess = ort.InferenceSession(os.path.join(MODELS, "rvm_mobilenetv3_fp32.onnx"), providers=ort.get_available_providers())
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=os.path.join(MODELS, "selfie_multiclass.tflite")),
    output_confidence_masks=True, running_mode=vision.RunningMode.VIDEO))
dec = subprocess.Popen([FF, "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", R, "-i", "-",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "20", "-row-mt", "1",
                        "-deadline", "good", "-cpu-used", "4", "-auto-alt-ref", "0", a.out], stdin=subprocess.PIPE)
prev = {int(x) for x in a.prev.split(",") if x.strip()}
rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4; dsr = np.array([a.ds], np.float32)
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)); g_prev = None; n = 0; t0 = time.time()
TR = None
if a.trust:
    x0, y0, x1, y1 = [int(v) for v in a.trust.split(',')]; TR = np.zeros((H, W), np.float32); TR[y0:y1, x0:x1] = 1
    TR = cv2.GaussianBlur(TR, (0, 0), 25)
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    src = (fr.astype(np.float32) / 255.).transpose(2, 0, 1)[None]
    fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dsr})
    al = np.clip(pha[0, 0], 0, 1); fg = np.clip(fgr[0].transpose(1, 2, 0), 0, 1)
    res = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr)), int(n * 1000 / fps))
    cm = res.confidence_masks   # 0 背景 1 头发 2 身体皮肤 3 脸 4 衣服 5 其他（杯子之类的配饰，不算人）
    p = sum(cm[i].numpy_view().reshape(H, W).astype(np.float32) for i in (1, 2, 3, 4))
    p = cv2.ximgproc.guidedFilter(guide=fr, src=p, radius=6, eps=1e-3)
    g = np.clip((p - 0.3) / 0.3, 0, 1)
    g = cv2.GaussianBlur(cv2.dilate(g, K), (0, 0), 3)          # 往外放一点，别把 RVM 抠出来的发丝切掉
    if g_prev is not None: g = 0.65 * g + 0.35 * g_prev        # 前后帧平滑，边缘不闪
    g_prev = g
    if TR is not None: g = np.maximum(g, TR)
    A = al * g
    rgb = np.where((A > 0.97)[..., None], fr, (fg * 255 + .5).astype(np.uint8))
    enc.stdin.write(np.dstack([rgb, (A * 255 + .5).astype(np.uint8)]).tobytes())
    if n in prev:
        y = np.empty_like(fr); y[:] = (255, 210, 63)
        comp = (rgb * A[..., None] + y * (1 - A[..., None])).astype(np.uint8)
        cv2.imwrite(os.path.splitext(a.out)[0] + f"_预览{n}.jpg", cv2.cvtColor(cv2.resize(comp, (W // 2, H // 2)), cv2.COLOR_RGB2BGR))
    n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(f"{n} 帧，{time.time() - t0:.1f} 秒，{n / (time.time() - t0):.1f} 帧/秒 → {a.out}")
