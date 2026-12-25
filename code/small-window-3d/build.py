#!/usr/bin/env python3
"""小窗讲解 · 立体版（F 的升级）：品牌底纹 + 卡片斜放叠放、左右慢转 + 镜头推近 + 人缩成小窗。
用法：先在 code/ 里跑一次 python3 占位素材.py，再 python3 build.py 深色|暖纸 [混排|交替]，会生成 index.html、voice.wav、sfx.wav。
素材：clips/20.mp4 口播片段；xh.jpg 主卡片的截图；hn.jpg 后面虚化的卡片；tb_icon.png、tb_text.png 底纹里的标志和字，换成你自己的品牌。"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, "..", "shared")          # 纸纹、音效、拼音效的脚本
GRAIN = open(os.path.join(SHARED, "grain.txt"), encoding="utf-8").read().strip()
FF, FP = "ffmpeg", "ffprobe"
THEME = sys.argv[1] if len(sys.argv) > 1 else "深色"
D = round(float(subprocess.check_output([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(HERE, "clips/20.mp4")]).decode()) - 0.02, 3)

# 字幕：从 9.10 秒起，1.1 倍速
SRT = os.path.join(HERE, "字幕", "13.srt")
def ts(s): h, m, rest = s.split(":"); sec, ms = rest.split(","); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
S0, S1 = 9.10, 20.15
CUES = []
for blk in open(SRT, encoding="utf-8").read().strip().split("\n\n"):
    ln = blk.strip().split("\n"); a, b = [ts(x.strip()) for x in ln[1].split("-->")]
    if b <= S0 + 0.05 or a >= S1 - 0.05: continue
    CUES.append([round(max(0, (a - S0) / 1.1), 3), round((min(b, S1) - S0) / 1.1, 3), ln[2].strip()])
HL = {"作为一个FDE": "FDE", "已经交付十几个案例的公司来说": "十几个案例", "我们公司内部的评选标准": "评选标准", "进行一些提效和降本增效": "降本增效"}
subs = ""
for i, (a, b, t) in enumerate(CUES):
    w = HL.get(t); h = t.replace(w, f'<span class="hl">{w}</span>', 1) if w else t
    subs += f'<div class="cue" id="c{i}">{h}</div>'

dark = THEME == "深色"
BG = ("radial-gradient(120% 70% at 80% 10%, rgba(255,210,63,.10) 0%, rgba(255,210,63,0) 55%), radial-gradient(90% 60% at 10% 95%, rgba(95,130,255,.10) 0%, rgba(95,130,255,0) 60%), linear-gradient(180deg, #121826 0%, #0B0F18 60%, #07090E 100%)"
      if dark else f"radial-gradient(110% 70% at 80% 8%, rgba(255,210,63,.20) 0%, rgba(255,210,63,0) 55%), {GRAIN}, linear-gradient(180deg, #EFE8DA 0%, #E6DDCB 100%)")
PAT = "rgba(245,239,227,.055)" if dark else "rgba(142,106,44,.10)"
VIG = "radial-gradient(85% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)" if dark else "radial-gradient(85% 70% at 50% 45%, rgba(0,0,0,0) 60%, rgba(60,40,10,.18) 100%)"
CARD_SH = "0 50px 110px rgba(0,0,0,.6), 0 6px 18px rgba(0,0,0,.35)" if dark else "0 40px 90px rgba(60,40,10,.30), 0 4px 14px rgba(60,40,10,.18)"
LAB_BG, LAB_FG = ("rgba(245,239,227,.10)", "#F5EFE3") if dark else ("rgba(27,26,24,.06)", "#1B1A18")
LAB_B = "color:var(--y);" if dark else "color:var(--ink); background:var(--y); padding:2px 10px; border-radius:6px;"
DW = sys.argv[2] if len(sys.argv) > 2 else "混排"     # 底纹：混排 | 交替
LOGO = '<span class="lk"><img class="pic" src="tb_icon.png" alt=""><img class="ptx" src="tb_text.png" alt=""></span>'; RUI = '<span class="pru">NAME</span>'
def prow(i):
    if DW == "交替": items = (LOGO * 3) if i % 2 == 0 else (RUI * 9)
    elif DW == "混排": items = (LOGO + RUI) * 3 if i % 2 == 0 else (RUI + LOGO) * 3
    else: items = "　".join(["栏目名"] * 9)
    return f'<div class="pr" style="top:{i * 165}px;left:{-200 if i % 2 else -20}px">{items}</div>'
pattern = "".join(prow(i) for i in range(26))

CSS = f"""
@font-face {{ font-family:"Songti SC"; src:local("STSongti-SC-Black"), local("Songti SC Black"); font-weight:900; }}
@font-face {{ font-family:"Hiragino Sans GB"; src:local("HiraginoSansGB-W6"), local("Hiragino Sans GB W6"); font-weight:600; }}
@font-face {{ font-family:"Hiragino Sans GB"; src:local("HiraginoSansGB-W3"), local("Hiragino Sans GB W3"); font-weight:400; }}
@font-face {{ font-family:"Didot"; src:local("Didot-Bold"), local("Didot Bold"); font-weight:700; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
body {{ font-family:"Hiragino Sans GB",sans-serif; }}
:root {{ --cream:#F5EFE3; --ink:#1B1A18; --bronze:#8E6A2C; --y:#FFD23F; --red:#D8432E; }}
.serif {{ font-family:"Songti SC",serif; font-weight:900; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:{BG}; }}
#pat {{ position:absolute; left:-300px; top:-500px; width:1800px; height:3200px; transform-origin:900px 1600px; }}
.pr {{ position:absolute; white-space:nowrap; font-family:"Songti SC"; font-weight:900; font-size:86px; line-height:1; color:{PAT}; letter-spacing:.04em; }}
#vig {{ position:absolute; inset:0; background:{VIG}; }}
.pr {{ display:flex; align-items:center; }}
.lk {{ display:inline-flex; align-items:center; gap:28px; margin:0 90px; opacity:{.07 if dark else .10}; {"" if dark else "filter:invert(1) sepia(1) saturate(2) hue-rotate(5deg);"} }}
.pic {{ height:80px; width:auto; }} .ptx {{ height:64px; width:auto; }}
.pru {{ font-family:Didot,serif; font-weight:700; font-size:96px; line-height:1; margin:0 90px; color:{'rgba(245,239,227,.075)' if dark else 'rgba(142,106,44,.13)'}; letter-spacing:.02em; }}
#stage {{ position:absolute; inset:0; perspective:1700px; perspective-origin:540px 700px; }}
.card3 {{ position:absolute; left:0; top:0; transform-origin:0 0; }}
#hn {{ width:640px; height:357px; filter:blur(4px); opacity:0; visibility:hidden; }}
#hnf {{ border-radius:14px; box-shadow:{CARD_SH}; }}
.brw {{ position:absolute; inset:0; }} .face {{ position:absolute; inset:0; overflow:hidden; }}
#hn img {{ display:block; width:100%; height:100%; object-fit:cover; }}
#xh {{ width:880px; height:711px; opacity:0; visibility:hidden; }}
#xhf {{ border-radius:18px; background:#fff; box-shadow:{CARD_SH}; }}
#xh img {{ display:block; width:880px; height:711px; }}
.hb {{ position:absolute; background:#FFD23F; mix-blend-mode:multiply; border-radius:4px; transform-origin:0 50%; transform:scaleX(0); }}
#pj {{ width:760px; height:560px; opacity:0; visibility:hidden; }}
#pjf {{ border-radius:24px; background:{GRAIN}, var(--cream); box-shadow:{CARD_SH}; padding:42px 50px; color:var(--ink); }}
#pj .k {{ display:flex; align-items:center; gap:14px; font-size:30px; letter-spacing:.2em; color:var(--bronze); font-weight:600; }}
#pj .k::before {{ content:""; width:44px; height:8px; border-radius:4px; background:var(--y); }}
#pj .t {{ font-size:112px; line-height:1.1; margin-top:14px; }}
#pj .q {{ font-size:54px; line-height:1.3; margin-top:26px; color:#3A352E; }}
#pj .chips {{ display:flex; gap:16px; margin-top:26px; }}
.chip {{ padding:10px 28px; border-radius:40px; font-size:44px; font-weight:600; background:var(--y); color:var(--ink); box-shadow:0 10px 24px rgba(0,0,0,.18); opacity:0; visibility:hidden; }}
.chip.ink {{ background:var(--ink); color:var(--y); }}
#pipw {{ position:absolute; left:0; top:0; width:300px; height:520px; transform-origin:0 0; }}
#pip {{ position:absolute; inset:0; border-radius:24px; overflow:hidden; background:#000; box-shadow:0 0 0 6px var(--cream), 0 30px 70px rgba(0,0,0,.45); }}
#pipv {{ position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:0 0; }}
#pipv video {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
.lab {{ position:absolute; display:flex; align-items:center; gap:12px; padding:12px 22px; border-radius:14px; background:{LAB_BG}; color:{LAB_FG}; font-size:32px; font-weight:600; letter-spacing:.04em; opacity:0; visibility:hidden; backdrop-filter:blur(6px); }}
.lab i {{ width:14px; height:14px; border-radius:50%; background:var(--red); }}
.lab b {{ {LAB_B} font-weight:600; }}
#subs {{ position:absolute; left:0; right:0; top:1488px; height:90px; z-index:40; }}
.cue {{ position:absolute; left:30px; right:30px; top:0; text-align:center; font-size:56px; font-weight:600; letter-spacing:.02em; color:#fff; opacity:0; visibility:hidden; white-space:nowrap;
  text-shadow: 3px 0 0 #121212, -3px 0 0 #121212, 0 3px 0 #121212, 0 -3px 0 #121212, 2px 2px 0 #121212, -2px 2px 0 #121212, 2px -2px 0 #121212, -2px -2px 0 #121212, 0 7px 14px rgba(0,0,0,.5); }}
.cue .hl {{ color:var(--y); }}
"""

# 主卡片截图（1479×1195）缩到 880 宽，比例 0.595；两处划重点（截图坐标 → 卡片坐标）
K = 880 / 1479
def hb(id_, x0, y0, x1, y1): return f'<i class="hb" id="{id_}" style="left:{x0*K:.0f}px;top:{y0*K:.0f}px;width:{(x1-x0)*K:.0f}px;height:{(y1-y0)*K:.0f}px"></i>'
HB = (hb("hb1", 40, 566, 470, 614) + hb("hb2a", 889, 744, 1252, 792) + hb("hb2b", 40, 790, 108, 838)
      + hb("hb3", 250, 836, 594, 884))

BODY = f"""<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="pat">{pattern}</div>
  <div id="stage">
    <div class="card3" id="hn"><div class="brw" id="hnb"><div class="face" id="hnf"><img src="hn.jpg" alt=""></div></div></div>
    <div class="card3" id="xh"><div class="brw" id="xhb"><div class="face" id="xhf"><img src="xh.jpg" alt="">{HB}</div></div></div>
    <div class="card3" id="pj"><div class="brw" id="pjb"><div class="face" id="pjf"><div class="k">我们公司内部的</div><div class="t serif">评选标准</div>
      <div class="q serif">这个 AI，到底能不能<br>帮你公司——</div>
      <div class="chips"><span class="chip" id="cp1">提效</span><span class="chip ink" id="cp2">降本增效</span></div></div></div></div>
    <div class="card3" id="pipw"><div id="pip"><div id="pipv">
      <video id="a-roll" class="clip" src="clips/20.mp4" muted playsinline data-start="0" data-duration="{D}" data-track-index="1"></video></div></div></div>
  </div>
  <div class="lab" id="lb1" style="left:400px;top:1175px"><i></i>来源 · 日期</div>
  <div class="lab" id="lb2" style="left:400px;top:1265px">真实案例：<b>案例名字</b></div>
  <div class="lab" id="lb3" style="left:400px;top:1000px"><i></i>怎么判断这个 AI</div>
  <div id="vig"></div>
  <div id="subs">{subs}</div>
  <audio id="voice" src="voice.wav" data-start="0" data-duration="{D}" data-volume="1"></audio>
  <audio id="sfx" src="sfx.wav" data-start="0" data-duration="{D}" data-volume="1"></audio>
</div>"""

JS = """
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const D = __D__;
// 底纹：整片斜 -12°，慢慢往左上飘（视差的最后一层）
gsap.set("#pat", { rotation: -12 });
tl.fromTo("#pat", { x: 0, y: 0 }, { x: -140, y: -60, duration: D, ease: "none" }, 0);
// 卡片的初始位置（transform-origin 0 0，x/y 是左上角）
gsap.set("#hn", { x: 400, y: 150, rotationY: 20, rotationX: 6, scale: 0.92 });
gsap.set("#xh", { x: 100, y: 190 });
gsap.set("#pj", { x: 200, y: 300 });
gsap.set("#pipw", { x: 56, y: 950, rotationY: 9 });
gsap.set("#pipv", { scale: 300 / 1080, y: -6 });
// 小窗轻轻浮动、跟着卡片反方向微转
// 0：两张报道转着进来，后面那张虚化
tl.fromTo("#hn", { autoAlpha: 0, x: 620 }, { autoAlpha: 0.5, x: 400, duration: 0.8, ease: "power3.out" }, 0.0);
tl.to("#hn", { x: 360, y: 130, rotationY: 26, duration: D - 0.8, ease: "none" }, 0.8);
tl.fromTo("#xh", { autoAlpha: 0, x: 520, rotationY: -48, rotationX: 10, rotationZ: -2, scale: 0.9 },
         { autoAlpha: 1, x: 100, rotationY: -16, rotationX: 7, rotationZ: -1.5, scale: 1, duration: 0.75, ease: "power3.out" }, 0.05);
tl.fromTo("#lb1", { autoAlpha: 0, x: 30 }, { autoAlpha: 1, x: 0, duration: 0.4, ease: "power3.out" }, 0.35);
// 0.65「作为一个 FDE」：镜头推到那一句，卡片转正一点
tl.to("#xh", { x: 140, y: -300, scale: 1.95, rotationY: -7, rotationX: 3, rotationZ: -0.6, duration: 0.9, ease: "power3.inOut" }, 0.55);
tl.fromTo("#hb1", { scaleX: 0 }, { scaleX: 1, duration: 0.45, ease: "power2.out" }, 1.25);
// 1.91「已经交付十几个案例」：平移到案例那段
tl.to("#xh", { x: -230, y: -420, scale: 1.7, rotationY: -11, rotationX: 4, duration: 0.85, ease: "power3.inOut" }, 1.85);
tl.fromTo("#hb2a", { scaleX: 0 }, { scaleX: 1, duration: 0.35, ease: "power2.out" }, 2.55);
tl.fromTo("#hb2b", { scaleX: 0 }, { scaleX: 1, duration: 0.15, ease: "power2.out" }, 2.9);
tl.fromTo("#hb3", { scaleX: 0 }, { scaleX: 1, duration: 0.35, ease: "power2.out" }, 3.0);
tl.to("#lb1", { autoAlpha: 0, duration: 0.3 }, 2.3);
tl.fromTo("#lb2", { autoAlpha: 0, x: 30 }, { autoAlpha: 1, x: 0, duration: 0.4, ease: "power3.out" }, 2.6);
// 3.58「我们公司内部的评选标准」：报道退到后面，新卡片从右边转进来，压在报道上
tl.to("#lb2", { autoAlpha: 0, duration: 0.3 }, 3.4);
tl.to("#xh", { x: 40, y: 120, scale: 0.62, rotationY: -26, rotationX: 6, rotationZ: -2, filter: "blur(3px)", autoAlpha: 0.55, duration: 0.8, ease: "power3.inOut" }, 3.45);
tl.to("#hn", { autoAlpha: 0.25, duration: 0.6 }, 3.45);
tl.fromTo("#pj", { autoAlpha: 0, x: 640, rotationY: 50, rotationX: 4, scale: 0.9 },
         { autoAlpha: 1, x: 200, rotationY: 10, rotationX: 4, scale: 1, duration: 0.8, ease: "power3.out" }, 3.6);
// 之后新卡片左右慢转（rotationY 10° → -6°），这就是「左右转」
tl.to("#pj", { rotationY: -6, x: 160, duration: D - 4.6, ease: "sine.inOut" }, 4.45);
tl.fromTo("#lb3", { autoAlpha: 0, x: 30 }, { autoAlpha: 1, x: 0, duration: 0.4, ease: "power3.out" }, 5.85);
tl.fromTo("#cp1", { autoAlpha: 0, scale: 0.5 }, { autoAlpha: 1, scale: 1, duration: 0.42, ease: "back.out(2.2)" }, 8.55);
tl.fromTo("#cp2", { autoAlpha: 0, scale: 0.5 }, { autoAlpha: 1, scale: 1, duration: 0.42, ease: "back.out(2.2)" }, 9.0);
// 呼吸感：每样东西都极轻地浮、转、缩放，周期错开，镜头停住时画面也是活的
function breathe(sel, from, to, period, t0) {
  t0 = t0 || 0; const half = period / 2, n = Math.ceil((D - t0) / half) + 1;
  tl.fromTo(sel, from, Object.assign({}, to, { duration: half, ease: "sine.inOut", yoyo: true, repeat: n }), t0);
}
breathe("#xhb", { y: -5 }, { y: 5 }, 2.9); breathe("#xhb", { rotation: 0.5 }, { rotation: -0.5 }, 4.3); breathe("#xhb", { scale: 0.995 }, { scale: 1.008 }, 5.1);
breathe("#hnb", { y: 6 }, { y: -6 }, 4.6); breathe("#hnb", { rotation: -0.6 }, { rotation: 0.6 }, 5.3);
breathe("#pjb", { y: -5 }, { y: 5 }, 3.1); breathe("#pjb", { rotation: -0.5 }, { rotation: 0.5 }, 3.8); breathe("#pjb", { scale: 1.006 }, { scale: 0.996 }, 4.4);
breathe("#pip", { y: 4 }, { y: -6 }, 3.3); breathe("#pip", { rotation: 0.6 }, { rotation: -0.6 }, 4.1);
breathe("#lb1", { y: -3 }, { y: 3 }, 2.6); breathe("#lb2", { y: 3 }, { y: -3 }, 2.9); breathe("#lb3", { y: -3 }, { y: 3 }, 3.3);
breathe(".chips", { y: 3 }, { y: -3 }, 2.4);
// 字幕
const CUES = __CUES__;
CUES.forEach(function (c, i) { tl.set("#c" + i, { autoAlpha: 1 }, c[0]); tl.set("#c" + i, { autoAlpha: 0 }, c[1] - 0.001); });
tl.set({}, {}, D);
window.__timelines["main"] = tl;
""".replace("__D__", str(D)).replace("__CUES__", json.dumps([[a, b] for a, b, _ in CUES]))

PAGE = f"""<!doctype html><html lang="zh-CN" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{CSS}</style></head><body>{BODY}<script>{JS}</script></body></html>"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(PAGE)
ids = re.findall(r'id="([^"]+)"', PAGE); assert len(ids) == len(set(ids)), "重复 id"
# 人声：直接用片段原声；音效：换卡、弹标签、划重点
subprocess.run([FF, "-v", "error", "-y", "-i", os.path.join(HERE, "clips/20.mp4"), "-vn", "-ac", "2", "-ar", "48000", os.path.join(HERE, "voice.wav")], check=True)
EV = {"嗖": [0.05, 0.55, 1.85, 3.45], "啵": [0.35, 2.6, 3.6, 5.85, 8.55, 9.0], "哒": [1.25, 2.55, 3.0]}
json.dump(EV, open(os.path.join(HERE, "事件.json"), "w", encoding="utf-8"), ensure_ascii=False)
subprocess.run([sys.executable, os.path.join(SHARED, "音效轨.py"), os.path.join(HERE, "事件.json"), str(D), "-o", os.path.join(HERE, "sfx.wav")], check=True, capture_output=True)
print(THEME, "时长", D, "字幕", len(CUES))
