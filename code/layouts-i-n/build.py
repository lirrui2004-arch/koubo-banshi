#!/usr/bin/env python3
"""12 种新版式的演示片：I～N 六种常用的，加六种备选（02 流动字墙、03 活封面、04 出框、05 定格贴纸、06 3D 转身、11 镂空大字）。
代码里还用小样的编号：01＝I 字在人身后，07＝J 扇形卡片，08＝K 3D 翻牌，09＝L 拉远揭示，10＝M 横向长卷，12＝N 翻页。
每一种都是单独一段，前面有「===== 01 字在人身后 =====」这样的分隔线，要用哪种就拿哪一段。
用法：先在 code/ 里跑一次 python3 占位素材.py，再 python3 build.py，会生成 index.html、voice.wav、sfx.wav。
素材：clips/NN.mp4 是口播片段；clips/NN_cut.webm 是抠好的人像（透明背景），用 matte.py 抠。"""
import json, os, re, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, "..", "shared")          # 纸纹、音效、拼音效的脚本
GRAIN = open(os.path.join(SHARED, "grain.txt"), encoding="utf-8").read().strip()
GRAIN_URI = re.match(r'url\("(.*)"\)', GRAIN).group(1)
FF, FP = "ffmpeg", "ffprobe"
SP = 1.1
def dur(f): return float(subprocess.check_output([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(HERE, f)]).decode())

SRT = {k: os.path.join(HERE, "字幕", k + ".srt") for k in ("13", "14", "15", "17")}      # 每段用哪条字幕，看下面 DEMOS 的 ep
def ts(s): h, m, rest = s.split(":"); sec, ms = rest.split(","); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
def cues(ep, s0, s1):
    out = []
    for blk in open(SRT[ep], encoding="utf-8").read().strip().split("\n\n"):
        ln = blk.strip().split("\n"); a, b = [ts(x.strip()) for x in ln[1].split("-->")]
        if b <= s0 + 0.05 or a >= s1 - 0.05: continue
        t = re.sub(r"[，。？！,.?!]+$", "", ln[2].strip()).replace("，", " ")
        out.append([max(0.0, (a - s0) / SP), (min(b, s1) - s0) / SP, t])
    return out

GROUPS = ["第一类 · 让人跳出方框", "第二类 · 把画面立起来", "第三类 · 让镜头动起来"]
# 编号、名字、专业叫法、适合、类别、期、粗剪起止（原速）、素材、标黄的词
DEMOS = [
 dict(k="01", name="字在人身后", term="前后景穿插（人物遮挡文字）", use="抛出一个关键词、新概念", g=0, ep="15", s=(0.00, 6.55), clip="01.mp4", hl=["数据员"]),
 dict(k="02", name="流动字墙", term="动态背景 · 跑马灯", use="列举一堆说法，再一句话反转", g=0, ep="14", s=(0.00, 6.50), clip="02.mp4", hl=["但实际上"]),
 dict(k="03", name="活封面", term="抠像换背景 · 杂志封面式", use="开头亮相、抛出问题", g=0, ep="13", s=(0.00, 5.06), clip="03.mp4", hl=["到底能帮他们做什么"]),
 dict(k="04", name="出框", term="破框 / 出画效果", use="讲「我们」「我」有底气的时候", g=0, ep="14", s=(18.50, 23.60), clip="04.mp4", hl=["从最开始"]),
 dict(k="05", name="定格贴纸", term="定格 + 描边抠像", use="结尾金句、反转、记忆点", g=0, ep="13", s=(42.86, 45.90), clip="05f.mp4", hl=["第一个切入点"]),
 dict(k="06", name="3D 转身", term="空间旋转（3D 透视）", use="A 和 B 一对比", g=1, ep="17", s=(0.00, 6.35), clip="06.mp4", hl=["短视频代运营"]),
 dict(k="07", name="扇形卡片", term="扇形展开 · 卡片环绕", use="一口气列 3～5 个词", g=1, ep="13", s=(35.30, 39.80), clip="07.mp4", hl=["最繁琐", "最容易出错", "最复杂", "最重复"]),
 dict(k="08", name="3D 翻牌", term="3D 翻转", use="先问后答、揭晓答案", g=1, ep="14", s=(13.00, 19.50), clip="08.mp4", hl=["已经轮不着你了"]),
 dict(k="09", name="拉远揭示", term="拉远镜头 / 揭示镜头", use="从讲话切到讲道理", g=2, ep="15", s=(6.60, 11.80), clip="09.mp4", hl=["需要有人维护"]),
 dict(k="10", name="横向长卷", term="横移（摇镜）", use="讲步骤、讲流程", g=2, ep="17", s=(15.10, 22.20), clip="10.mp4", hl=["筛选", "带来价值"]),
 dict(k="11", name="镂空大字", term="文字蒙版转场", use="一个数字、一个词 + 顺势转场", g=2, ep="13", s=(20.15, 25.15), clip="11.mp4", hl=["100个实习生理论"]),
 dict(k="12", name="翻页", term="翻页转场", use="话题一转：「但是……」", g=2, ep="15", s=(14.95, 21.65), clip="12.mp4", hl=["但是"]),
]
INTRO, CARD = 2.6, 1.9
t = INTRO
for d in DEMOS:
    d["C"] = t; d["T"] = t + CARD; d["D"] = round(dur("clips/" + d["clip"]) - 0.02, 3); t = d["T"] + d["D"]
TOTAL = round(t + 0.15, 3)

# ---------------- 字幕 ----------------
SUBS, CUE_T = [], []
for d in DEMOS:
    for a, b, txt in cues(d["ep"], *d["s"]):
        if d["k"] == "05": b = b if b < d["D"] - 1.6 else d["D"] - 1.45   # 定格那 1.5 秒不挂字幕
        h = txt
        for w in d["hl"]:
            if w in h: h = h.replace(w, f'<span class="hl">{w}</span>', 1)
        i = len(CUE_T); SUBS.append(f'<div class="cue" id="c{i}">{h}</div>'); CUE_T.append([round(d["T"] + a, 3), round(d["T"] + b, 3)])

def sparkles(prefix, pts): return "".join(f'<i class="spk" id="{prefix}{i}" style="left:{x:.0f}px;top:{y:.0f}px;width:{s}px;height:{s}px"></i>' for i, (x, y, s) in enumerate(pts))
def vid(id_, src, d, tr, cls="fv"):
    return f'<video id="{id_}" class="{cls}" src="clips/{src}" muted playsinline data-start="{d["T"]}" data-duration="{d["D"]}" data-track-index="{tr}"></video>'
TR = iter(range(1, 99))

CSS = r"""
@font-face { font-family:"Songti SC"; src:local("STSongti-SC-Black"), local("Songti SC Black"); font-weight:900; }
@font-face { font-family:"Hiragino Sans GB"; src:local("HiraginoSansGB-W6"), local("Hiragino Sans GB W6"); font-weight:600; }
@font-face { font-family:"Hiragino Sans GB"; src:local("HiraginoSansGB-W3"), local("Hiragino Sans GB W3"); font-weight:400; }
@font-face { font-family:"Didot"; src:local("Didot-Bold"), local("Didot Bold"); font-weight:700; }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
body { font-family:"Hiragino Sans GB",sans-serif; }
:root { --cream:#F5EFE3; --ink:#1B1A18; --bronze:#8E6A2C; --y:#FFD23F; --red:#D8432E; --navy:#0D1420; --paper:#EAE2D2; --grey:#7A7266; }
.serif { font-family:"Songti SC",serif; font-weight:900; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; background:var(--paper); }
.scene { position:absolute; inset:0; overflow:hidden; opacity:0; visibility:hidden; }
.paperbg { position:absolute; inset:0; background:GRAIN, var(--paper); }
.fv { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
.lay { position:absolute; left:0; top:0; width:1080px; height:1920px; }
.o { position:absolute; opacity:0; visibility:hidden; }
.hid { opacity:0; visibility:hidden; }
.kicker { display:flex; align-items:center; gap:14px; font-size:28px; letter-spacing:.22em; color:var(--bronze); font-weight:600; }
.kicker::before { content:""; width:40px; height:7px; border-radius:4px; background:var(--y); }
.mkw { position:relative; display:inline-block; z-index:0; isolation:isolate; }
.mkw .mk { position:absolute; left:-4px; right:-4px; bottom:8px; height:26px; background:var(--y); z-index:-1; transform-origin:0 50%; transform:scaleX(0); border-radius:4px; }
.tag { padding:10px 24px; border-radius:10px; font-size:40px; font-weight:600; white-space:nowrap; }
.tag.red { background:var(--red); color:#fff; box-shadow:0 12px 30px rgba(0,0,0,.25); }
.tag.yel { background:var(--y); color:var(--ink); box-shadow:0 12px 30px rgba(0,0,0,.22); }
.tag.ink { background:var(--ink); color:var(--y); box-shadow:0 12px 30px rgba(0,0,0,.25); }
.spk { position:absolute; z-index:6; background:var(--y); clip-path:polygon(50% 0,61% 39%,100% 50%,61% 61%,50% 100%,39% 61%,0 50%,39% 39%); opacity:0; visibility:hidden; }
.fadeS { -webkit-mask-image:linear-gradient(to right, transparent 0, #000 8%, #000 92%, transparent 100%); mask-image:linear-gradient(to right, transparent 0, #000 8%, #000 92%, transparent 100%); }
.fadeSB { -webkit-mask-image:linear-gradient(to right, transparent 0, #000 9%, #000 91%, transparent 100%), linear-gradient(to bottom, #000 0, #000 80%, transparent 97%);
  -webkit-mask-composite:source-in; mask-image:linear-gradient(to right, transparent 0, #000 9%, #000 91%, transparent 100%), linear-gradient(to bottom, #000 0, #000 80%, transparent 97%); mask-composite:intersect; }
.win { position:absolute; overflow:hidden; background:#000; box-shadow:0 0 0 6px var(--cream), 0 26px 60px rgba(0,0,0,.30); }
.wv { position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:0 0; }
/* 片头 */
#intro .ik { position:absolute; left:0; right:0; top:470px; text-align:center; font-size:30px; letter-spacing:.3em; color:var(--bronze); font-weight:600; }
#intro .it { position:absolute; left:0; right:0; top:530px; text-align:center; font-size:150px; line-height:1.1; color:var(--ink); }
#intro .in { position:absolute; left:0; right:0; top:720px; text-align:center; color:var(--ink); }
#intro .in b { font-family:Didot,serif; font-size:230px; line-height:1; }
#intro .in span { font-size:64px; font-weight:600; margin-left:10px; }
#intro .is { position:absolute; left:0; right:0; top:1000px; text-align:center; font-size:36px; color:var(--grey); }
#intro .ig { position:absolute; left:250px; top:1110px; }
#intro .ig div { font-size:40px; font-weight:600; color:var(--ink); margin-bottom:22px; display:flex; align-items:baseline; gap:24px; }
#intro .ig b { font-family:Didot,serif; font-size:36px; color:var(--bronze); width:110px; }
/* 标题卡 */
.tc .tg { position:absolute; left:90px; top:500px; font-size:30px; letter-spacing:.2em; color:var(--bronze); font-weight:600; }
.tc .tn { position:absolute; left:80px; top:560px; font-family:Didot,serif; font-weight:700; font-size:240px; line-height:1; color:var(--ink); }
.tc .tt { position:absolute; left:84px; top:830px; font-size:128px; line-height:1.1; color:var(--ink); white-space:nowrap; }
.tc .tb { position:absolute; left:90px; top:1010px; width:140px; height:12px; border-radius:6px; background:var(--y); transform-origin:0 50%; }
.tc .tr1 { position:absolute; left:90px; top:1062px; display:flex; align-items:baseline; gap:22px; }
.tc .tr2 { position:absolute; left:90px; top:1140px; display:flex; align-items:baseline; gap:22px; }
.tc .tl { font-size:30px; color:var(--bronze); font-weight:600; letter-spacing:.1em; width:170px; white-space:nowrap; }
.tc .tv { font-size:46px; color:var(--ink); font-weight:600; }
.tc .tv2 { font-size:40px; color:#4A453E; }
.tc .ts { position:absolute; left:90px; top:1250px; font-size:28px; color:var(--grey); letter-spacing:.06em; }
/* 字幕 */
#subs { position:absolute; left:0; right:0; top:1480px; height:90px; z-index:40; }
.cue { position:absolute; left:30px; right:30px; top:0; text-align:center; font-size:56px; font-weight:600; letter-spacing:.02em; color:#fff; opacity:0; visibility:hidden; white-space:nowrap;
  text-shadow: 3px 0 0 #121212, -3px 0 0 #121212, 0 3px 0 #121212, 0 -3px 0 #121212, 2px 2px 0 #121212, -2px 2px 0 #121212, 2px -2px 0 #121212, -2px -2px 0 #121212, 0 7px 14px rgba(0,0,0,.5); }
.cue .hl { color:var(--y); }
"""

JS_HEAD = r"""
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
function scene(sel, t0, t1) { tl.set(sel, { autoAlpha: 1 }, t0); tl.set(sel, { autoAlpha: 0 }, t1); }
function show(sel, t, d) { tl.to(sel, { autoAlpha: 1, duration: d || 0.4 }, t); }
function hide(sel, t, d) { tl.to(sel, { autoAlpha: 0, duration: d || 0.35 }, t); }
function inn(sel, t, d) { tl.fromTo(sel, { autoAlpha: 0, y: 36 }, { autoAlpha: 1, y: 0, duration: d || 0.55, ease: "power3.out" }, t); }
function fade(sel, t, d) { tl.fromTo(sel, { autoAlpha: 0 }, { autoAlpha: 1, duration: d || 0.4, ease: "power1.out" }, t); }
function out(sel, t, d) { tl.to(sel, { autoAlpha: 0, y: -18, duration: d || 0.32, ease: "power2.in" }, t); }
function pop(sel, t, rot) { tl.fromTo(sel, { autoAlpha: 0, scale: 0.55, rotation: (rot || 0) - 8 }, { autoAlpha: 1, scale: 1, rotation: rot || 0, duration: 0.42, ease: "back.out(2.2)" }, t); }
function slam(sel, t) { tl.fromTo(sel, { autoAlpha: 0, scale: 1.9 }, { autoAlpha: 1, scale: 1, duration: 0.26, ease: "power4.in" }, t); }
function mark(sel, t) { tl.fromTo(sel, { scaleX: 0 }, { scaleX: 1, duration: 0.42, ease: "power2.out" }, t); }
function twinkle(prefix, n, t) { for (let i = 0; i < n; i++) { const tt = t + i * 0.12; tl.fromTo("#" + prefix + i, { autoAlpha: 0, scale: 0.2, rotation: -40 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 0.35, ease: "back.out(3)" }, tt); tl.to("#" + prefix + i, { autoAlpha: 0, scale: 0.3, duration: 0.4 }, tt + 0.6); } }
"""

HTML, JS = [], []
SFX = {"嗖": [], "啵": [], "纸": [], "哒": [], "咚": [], "叮": []}
def sfx(k, *times): SFX[k].extend(round(x, 3) for x in times)

# ---------------- 片头 ----------------
HTML.append(f"""<div class="scene" id="intro"><div class="paperbg"></div>
  <div class="ik o" id="ik">栏目名 · 口播包装</div>
  <div class="it serif o" id="it">新版式小样</div>
  <div class="in o" id="inn"><b>12</b><span>种</span></div>
  <div class="is o" id="is">外观还是暖色杂志风 · 只换排法和动法</div>
  <div class="ig o" id="ig"><div><b>01–05</b>让人跳出方框</div><div><b>06–08</b>把画面立起来</div><div><b>09–12</b>让镜头动起来</div></div>
</div>""")
CSS += "#intro .o { position:absolute; }\n"
JS.append(f"""scene("#intro", 0, {INTRO}); fade("#ik", 0.1, 0.4); inn("#it", 0.2); inn("#inn", 0.45); fade("#is", 0.75, 0.4); inn("#ig", 0.95);
out("#ik", {INTRO - 0.3}); out("#it", {INTRO - 0.3}); out("#inn", {INTRO - 0.3}); out("#is", {INTRO - 0.3}); out("#ig", {INTRO - 0.3});""")

# ---------------- 标题卡 ----------------
for d in DEMOS:
    k, C = d["k"], d["C"]
    HTML.append(f"""<div class="scene tc" id="tc{k}"><div class="paperbg"></div>
  <div class="tg hid" id="tg{k}">{GROUPS[d['g']]}</div>
  <div class="tn hid" id="tn{k}">{k}</div>
  <div class="tt serif hid" id="tt{k}">{d['name']}</div>
  <i class="tb" id="tb{k}"></i>
  <div class="tr1 hid" id="tr1{k}"><span class="tl">专业叫法</span><span class="tv">{d['term']}</span></div>
  <div class="tr2 hid" id="tr2{k}"><span class="tl">适合</span><span class="tv2">{d['use']}</span></div>
  <div class="ts hid" id="ts{k}">素材：{int(d['ep'])} 期</div>
</div>""")
    JS.append(f"""scene("#tc{k}", {C}, {d['T']});
fade("#tg{k}", {C + 0.05}, 0.3); tl.fromTo("#tn{k}", {{ autoAlpha: 0, x: -70 }}, {{ autoAlpha: 1, x: 0, duration: 0.5, ease: "power3.out" }}, {C + 0.05});
inn("#tt{k}", {C + 0.2}, 0.5); tl.fromTo("#tb{k}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.45, ease: "power2.out" }}, {C + 0.42});
fade("#tr1{k}", {C + 0.5}, 0.35); fade("#tr2{k}", {C + 0.62}, 0.35); fade("#ts{k}", {C + 0.75}, 0.35);""")
    sfx("嗖", C + 0.02)

def D_(k): return next(x for x in DEMOS if x["k"] == k)

# ================= 01 字在人身后 =================
d = D_("01"); T, D = d["T"], d["D"]
HTML.append(f"""<div class="scene" id="s01"><div class="lay" id="w01">
  {vid("v01", "01.mp4", d, next(TR))}
  <div class="o" id="d01k">短期内 · 一种新职位</div>
  <div class="o serif" id="d01a">不是那么值钱</div>
  <div class="o serif" id="d01b"><span class="mkw">但非常必然<i class="mk" id="d01bmk"></i></span></div>
  <div class="o serif" id="d01w"><span class="mkw">数据员<i class="mk" id="d01wmk"></i></span></div>
  {vid("k01", "01_cut.webm", d, next(TR))}
  {sparkles("sp01", [(930, 160, 44), (80, 470, 30)])}
</div></div>""")
CSS += """
#w01 { transform-origin:540px 800px; }
#d01k { left:92px; top:140px; font-size:32px; letter-spacing:.22em; color:var(--bronze); font-weight:600; }
#d01a { left:86px; top:184px; font-size:70px; line-height:1.15; color:var(--grey); }
#d01b { left:86px; top:266px; font-size:70px; line-height:1.15; color:var(--ink); }
#d01b .mk { height:22px; bottom:8px; }
#d01w { left:0; right:0; top:178px; text-align:center; font-size:320px; line-height:1; color:var(--ink); }
#d01w .mk { height:66px; bottom:30px; left:-12px; right:-12px; }
"""
JS.append(f"""(function () {{ const T = {T}, D = {D};
scene("#s01", T, T + D);
tl.fromTo("#w01", {{ scale: 1 }}, {{ scale: 1.07, duration: D, ease: "none" }}, T);
fade("#d01k", T + 0.25, 0.4);
inn("#d01a", T + 1.38, 0.45);
inn("#d01b", T + 2.5, 0.45); mark("#d01bmk", T + 2.96);
out("#d01k", T + 4.02); out("#d01a", T + 4.02); out("#d01b", T + 4.02);
tl.set("#d01w", {{ autoAlpha: 1 }}, T + 4.5);
tl.fromTo("#d01w", {{ y: 340 }}, {{ y: 0, duration: 0.62, ease: "back.out(1.25)", immediateRender: false }}, T + 4.5);
mark("#d01wmk", T + 5.05); twinkle("sp01", 2, T + 5.15);
}})();""")
sfx("啵", T + 1.38, T + 2.5); sfx("哒", T + 2.96, T + 5.05); sfx("咚", T + 4.62); sfx("叮", T + 5.15)

# ================= 02 流动字墙 =================
d = D_("02"); T, D = d["T"], d["D"]
BANDS = [("很多人觉得", "bout", "L"), ("时间还没到？", "bsolid", "R"), ("大模型能力还不够强？", "bout", "L"), ("做 FDE", "byel", "R"),
         ("时间还没到？", "bout", "L"), ("大模型能力还不够强？", "bsolid", "R"), ("很多人觉得", "bout", "L"), ("做 FDE", "bsolid", "R")]
bh = "".join(f'<div class="band {c}" id="bd02_{i}" style="top:{110 + i * 178}px">{("&nbsp;" + w + "&nbsp;·") * 7}</div>' for i, (w, c, _) in enumerate(BANDS))
HTML.append(f"""<div class="scene" id="s02"><div class="paperbg"></div>
  <div id="bd02">{bh}</div>
  <div class="o" id="d02k">我们公司 · 一直有一个观点</div>
  <div class="o serif" id="d02w"><span class="mkw">但实际上<i class="mk" id="d02wmk"></i></span></div>
  <div class="lay" id="pz02">
    <div class="lay" id="r02">{vid("v02", "02.mp4", d, next(TR))}</div>
    <div class="lay fadeS" id="p02">{vid("k02", "02_cut.webm", d, next(TR))}</div>
  </div>
</div>""")
CSS += """
#bd02 { position:absolute; inset:0; overflow:hidden; }
.band { position:absolute; left:0; white-space:nowrap; font-family:"Songti SC"; font-weight:900; font-size:138px; line-height:1.12; }
.band.bout { color:transparent; -webkit-text-stroke:3px rgba(27,26,24,.5); }
.band.bsolid { color:rgba(27,26,24,.78); }
.band.byel { color:var(--ink); background:var(--y); }
#pz02 { transform-origin:540px 1920px; }
#d02k { left:80px; top:150px; font-size:32px; letter-spacing:.2em; color:var(--bronze); font-weight:600; }
#d02w { left:66px; top:196px; font-size:156px; line-height:1.1; color:var(--ink); }
#d02w .mk { height:44px; bottom:20px; }
"""
bj = []
for i, (w, c, dirn) in enumerate(BANDS):
    x0, x1 = (0, -880) if dirn == "L" else (-1500, -620)
    x2 = x1 - 48 if dirn == "L" else x1 + 48
    bj.append(f'tl.fromTo("#bd02_{i}", {{ x: {x0} }}, {{ x: {x1}, duration: 3.63, ease: "none" }}, T);'
              f'tl.to("#bd02_{i}", {{ x: {x2}, duration: 0.4, ease: "power2.out" }}, T + 3.63);'
              f'tl.to("#bd02_{i}", {{ y: 150, autoAlpha: 0, duration: 0.45, ease: "power2.in" }}, T + 3.98 + {i * 0.035:.3f});')
JS.append(f"""(function () {{ const T = {T}, D = {D};
scene("#s02", T, T + D);
tl.fromTo("#r02", {{ clipPath: "inset(0% 0% 0% 0%)" }}, {{ clipPath: "inset(100% 0% 0% 0%)", duration: 0.75, ease: "power2.inOut" }}, T + 0.3);
tl.fromTo("#pz02", {{ scale: 1 }}, {{ scale: 0.9, duration: 0.8, ease: "power3.inOut" }}, T + 0.28);
{"".join(bj)}
slam("#d02w", T + 4.05); mark("#d02wmk", T + 4.4); fade("#d02k", T + 4.4, 0.35);
tl.to("#pz02", {{ scale: 0.95, duration: 0.5, ease: "power2.out" }}, T + 4.03);
}})();""")
sfx("嗖", T + 0.3); sfx("哒", T + 3.63, T + 4.4); sfx("咚", T + 4.1)

# ================= 03 活封面 =================
d = D_("03"); T, D = d["T"], d["D"]
HTML.append(f"""<div class="scene" id="s03"><div class="paperbg"></div>
  <div class="o serif" id="d03m">栏目名</div>
  <div class="o" id="d03r">AI 转型 · 老板篇</div>
  <i id="d03rule"></i>
  <div class="o serif" id="d03q1">AI 到底能帮我</div>
  <div class="o serif" id="d03q2"><span class="mkw">做什么？<i class="mk" id="d03q2mk"></i></span></div>
  <div class="lay" id="pz03">
    <div class="lay" id="r03">{vid("v03", "03.mp4", d, next(TR))}</div>
    <div class="lay fadeSB" id="p03">{vid("k03", "03_cut.webm", d, next(TR))}</div>
  </div>
  <div class="o" id="d03b"><b>很多老板</b><span>都想知道</span></div>
  {sparkles("sp03", [(960, 330, 40), (700, 250, 26)])}
</div>""")
CSS += """
#d03m { left:70px; top:128px; font-size:72px; line-height:1; color:var(--ink); }
#d03r { right:70px; top:158px; font-size:28px; letter-spacing:.16em; color:var(--bronze); font-weight:600; }
#d03rule { position:absolute; left:70px; right:70px; top:226px; height:3px; background:var(--ink); transform-origin:0 50%; }
#d03q1 { left:66px; top:258px; font-size:84px; line-height:1.1; color:var(--ink); }
#d03q2 { left:60px; top:350px; font-size:150px; line-height:1.1; color:var(--ink); }
#d03q2 .mk { height:46px; bottom:22px; }
#pz03 { transform-origin:540px 1039px; }
#d03b { left:792px; top:600px; width:204px; height:204px; border-radius:50%; background:var(--red); color:#fff; display:flex; flex-direction:column; align-items:center; justify-content:center; box-shadow:0 14px 34px rgba(0,0,0,.25); }
#d03b b { font-size:44px; font-weight:600; } #d03b span { font-size:32px; margin-top:6px; }
"""
JS.append(f"""(function () {{ const T = {T}, D = {D};
scene("#s03", T, T + D);
tl.fromTo("#d03rule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power2.out" }}, T + 0.8);
tl.fromTo("#r03", {{ clipPath: "inset(0% 0% 0% 0%)" }}, {{ clipPath: "inset(0% 0% 0% 100%)", duration: 0.7, ease: "power2.inOut" }}, T + 0.32);
tl.fromTo("#pz03", {{ scale: 1 }}, {{ scale: 0.74, duration: 0.85, ease: "power3.inOut" }}, T + 0.3);
tl.to("#pz03", {{ scale: 0.77, duration: D - 1.2, ease: "none" }}, T + 1.16);
fade("#d03m", T + 0.72, 0.4); fade("#d03r", T + 0.85, 0.4);
inn("#d03q1", T + 1.0);
pop("#d03b", T + 1.15, 8); twinkle("sp03", 2, T + 3.95);
slam("#d03q2", T + 3.55); mark("#d03q2mk", T + 3.9);
}})();""")
sfx("嗖", T + 0.32); sfx("啵", T + 1.15); sfx("咚", T + 3.6); sfx("哒", T + 3.9)

# ================= 04 出框 =================
d = D_("04"); T, D = d["T"], d["D"]
FT0, FT1 = 440, 700
HTML.append(f"""<div class="scene" id="s04"><div class="paperbg"></div>
  <div class="o" id="d04k">从最开始</div>
  <div class="o serif" id="d04t">就一直在做 <span class="mkw">FDE<i class="mk" id="d04mk"></i></span></div>
  <div class="lay" id="f04">
    <div id="f04fr"></div>
    <div id="f04win"><div class="wv" id="f04vw">{vid("v04", "04.mp4", d, next(TR))}</div></div>
    <div id="f04cc"><div class="wv" id="f04cv">{vid("k04", "04_cut.webm", d, next(TR))}</div></div>
  </div>
  <div class="o tag red" id="d04tag">较量不过我</div>
</div>""")
CSS += f"""
#f04 {{ transform-origin:540px 1000px; }}
#f04fr {{ position:absolute; left:132px; top:0; width:816px; height:{1596 - FT0}px; background:#FBF8F1; border-radius:6px; box-shadow:0 30px 70px rgba(0,0,0,.28), 0 3px 8px rgba(0,0,0,.12); }}
#f04win {{ position:absolute; left:150px; top:0; width:780px; height:{1560 - FT0}px; overflow:hidden; border-radius:2px; background:#000; }}
#f04cc {{ position:absolute; left:100px; top:-300px; width:880px; height:{FT0 + 300}px; overflow:hidden; }}
#d04k {{ left:90px; top:172px; font-size:34px; letter-spacing:.2em; color:var(--bronze); font-weight:600; }}
#d04t {{ left:84px; top:220px; font-size:96px; line-height:1.15; color:var(--ink); }}
#d04t .mk {{ height:28px; bottom:12px; }}
#d04tag {{ left:690px; top:372px; font-size:42px; }}
"""
JS.append(f"""gsap.set("#f04fr", {{ y: {FT0 - 18} }}); gsap.set("#f04win", {{ y: {FT0} }}); gsap.set("#f04vw", {{ x: -10, y: {315 - FT0}, scale: 0.74 }}); gsap.set("#f04cv", {{ x: 40, y: 615, scale: 0.74 }});
(function () {{ const T = {T}, D = {D}, t1 = T + 0.55, dd = 0.65, ez = "power3.inOut";
scene("#s04", T, T + D);
tl.fromTo("#f04", {{ y: -200, rotation: -11, autoAlpha: 0 }}, {{ y: 0, rotation: -4, autoAlpha: 1, duration: 0.55, ease: "power3.out" }}, T + 0.02);
tl.to("#f04fr", {{ y: {FT1 - 18}, height: {1596 - FT1}, duration: dd, ease: ez }}, t1);
tl.to("#f04win", {{ y: {FT1}, height: {1560 - FT1}, duration: dd, ease: ez }}, t1);
tl.to("#f04vw", {{ y: {315 - FT1}, duration: dd, ease: ez }}, t1);
tl.to("#f04cc", {{ height: {FT1 + 300}, duration: dd, ease: ez }}, t1);
tl.to("#f04", {{ scale: 1.04, duration: D - 1.3, ease: "none" }}, T + 1.25);
fade("#d04k", T + 0.96, 0.35); inn("#d04t", T + 1.5); mark("#d04mk", T + 2.2);
pop("#d04tag", T + 3.5, -5);
}})();""")
sfx("纸", T + 0.08); sfx("嗖", T + 0.55); sfx("啵", T + 0.96, T + 3.5); sfx("哒", T + 2.2)

# ================= 05 定格贴纸 =================
d = D_("05"); T, D = d["T"], d["D"]
OUTLINE = "drop-shadow(6px 0 0 #fff) drop-shadow(-6px 0 0 #fff) drop-shadow(0 6px 0 #fff) drop-shadow(0 -6px 0 #fff) drop-shadow(0 26px 34px rgba(0,0,0,.28))"
HTML.append(f"""<div class="scene" id="s05">
  <div class="o" id="y05"></div>
  <div class="o serif" id="d05w">切入点</div>
  <div class="lay" id="pz05">
    <div class="lay" id="r05">{vid("v05", "05f.mp4", d, next(TR))}</div>
    <div class="lay fadeSB" id="p05"><div class="lay" id="p05i">{vid("k05", "05f_cut.webm", d, next(TR))}</div></div>
  </div>
  <div class="o tag ink" id="d05tag">第一个</div>
  <div class="o" id="fl05"></div>
  {sparkles("sp05", [(940, 210, 46), (110, 620, 30), (900, 560, 26)])}
</div>""")
CSS += """
#y05 { left:0; top:0; width:1080px; height:1920px; background:GRAIN, var(--y); }
#d05w { left:0; right:0; top:150px; text-align:center; font-size:300px; line-height:1; color:var(--ink); }
#pz05 { transform-origin:540px 1000px; }
#d05tag { left:78px; top:468px; font-size:52px; padding:12px 30px; }
#fl05 { left:0; top:0; width:1080px; height:1920px; background:#fff; }
"""
JS.append(f"""(function () {{ const T = {T}, D = {D}, F = T + 2.77;
scene("#s05", T, T + D);
tl.fromTo("#pz05", {{ scale: 1 }}, {{ scale: 1.06, duration: 2.77, ease: "none" }}, T);
tl.fromTo("#fl05", {{ autoAlpha: 0 }}, {{ autoAlpha: 0.9, duration: 0.08, ease: "power1.out" }}, F - 0.07);
tl.to("#fl05", {{ autoAlpha: 0, duration: 0.4, ease: "power2.out" }}, F + 0.03);
tl.set("#r05", {{ autoAlpha: 0 }}, F); tl.set("#y05", {{ autoAlpha: 1 }}, F);
tl.set("#p05i", {{ filter: "{OUTLINE}" }}, F);
tl.to("#pz05", {{ scale: 0.9, rotation: -3, y: -20, duration: 0.5, ease: "back.out(1.6)" }}, F);
tl.set("#d05w", {{ autoAlpha: 1 }}, F + 0.12);
tl.fromTo("#d05w", {{ y: 280 }}, {{ y: 0, duration: 0.5, ease: "back.out(1.3)", immediateRender: false }}, F + 0.12);
pop("#d05tag", F + 0.4, -7); twinkle("sp05", 3, F + 0.55);
}})();""")
sfx("叮", T + 2.72); sfx("咚", T + 2.95); sfx("啵", T + 3.17)

# ================= 06 3D 转身 =================
d = D_("06"); T, D = d["T"], d["D"]
HTML.append(f"""<div class="scene" id="s06"><div class="paperbg"></div>
  <div class="o" id="d06a"><div class="k">现在的</div><div class="v serif">FDE</div></div>
  <div class="o" id="d06b"><div class="k">当年的</div><div class="v serif">短视频<br>代运营</div></div>
  <div class="o" id="d06top"><span class="serif a">FDE</span><span class="serif eq">≈</span><span class="serif b">短视频代运营</span></div>
  <div id="st06"><div id="pl06">{vid("v06", "06.mp4", d, next(TR))}</div></div>
  <div class="o tag yel" id="d06tag">性质非常像</div>
</div>""")
CSS += """
#st06 { position:absolute; inset:0; perspective:1700px; perspective-origin:540px 960px; }
#pl06 { position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:hidden; transform-origin:540px 960px; box-shadow:0 0 0 0 var(--cream), 0 0 0 rgba(0,0,0,0); }
#d06a { left:52px; top:640px; color:var(--ink); }
#d06b { left:752px; top:560px; color:var(--ink); }
#d06a .k, #d06b .k { font-size:36px; letter-spacing:.2em; color:var(--bronze); font-weight:600; }
#d06a .v { font-size:150px; line-height:1.05; margin-top:6px; }
#d06b .v { font-size:104px; line-height:1.15; margin-top:10px; }
#d06top { left:0; right:0; top:190px; text-align:center; color:var(--ink); white-space:nowrap; }
#d06top .a { font-size:110px; } #d06top .b { font-size:88px; }
#d06top .eq { font-size:110px; color:var(--bronze); margin:0 22px; }
#d06tag { left:390px; top:340px; font-size:44px; }
"""
JS.append(f"""(function () {{ const T = {T}, D = {D};
scene("#s06", T, T + D);
tl.to("#pl06", {{ scale: 0.7, rotationY: -32, x: 150, borderRadius: 26, boxShadow: "0 0 0 8px #F5EFE3, 0 40px 90px rgba(0,0,0,.35)", duration: 0.65, ease: "power3.inOut" }}, T + 0.15);
inn("#d06a", T + 0.6);
out("#d06a", T + 1.78);
tl.to("#pl06", {{ rotationY: 32, x: -150, duration: 0.7, ease: "power3.inOut" }}, T + 1.75);
inn("#d06b", T + 2.05);
out("#d06b", T + 3.98);
tl.to("#pl06", {{ rotationY: 0, x: 0, y: 130, scale: 0.68, duration: 0.6, ease: "power3.inOut" }}, T + 3.98);
inn("#d06top", T + 4.2); pop("#d06tag", T + 4.5, -4);
}})();""")
sfx("嗖", T + 0.15, T + 1.75, T + 3.98); sfx("啵", T + 0.6, T + 2.05, T + 4.5)

# ================= 07 扇形卡片 =================
d = D_("07"); T, D = d["T"], d["D"]
CARDS = [("01", "最繁琐", -42, 1.15, ""), ("02", "最容易<br>出错", -14, 1.93, ""), ("03", "最复杂", 14, 2.65, ""), ("04", "最重复", 42, 3.23, " hot")]
import math
ch = "".join(f'<div class="fc{hot}" id="fc07_{i}"><span class="n">{n}</span><span class="w serif">{w}</span></div>' for i, (n, w, a, t_, hot) in enumerate(CARDS))
HTML.append(f"""<div class="scene" id="s07"><div class="paperbg"></div>
  <div class="o" id="d07k">所以你只用找到——</div>
  <div class="lay" id="fan07">{ch}</div>
  <div class="lay" id="pz07">
    <div class="lay" id="r07">{vid("v07", "07.mp4", d, next(TR))}</div>
    <div class="lay fadeSB" id="p07">{vid("k07", "07_cut.webm", d, next(TR))}</div>
  </div>
  {sparkles("sp07", [(1000, 560, 40), (820, 430, 26)])}
</div>""")
CSS += """
#pz07 { transform-origin:540px 1433px; }
#d07k { left:0; right:0; top:200px; text-align:center; font-size:40px; letter-spacing:.24em; color:var(--bronze); font-weight:600; }
.fc { position:absolute; left:435px; top:1040px; width:210px; height:280px; border-radius:18px; background:GRAIN, var(--cream); box-shadow:0 18px 40px rgba(0,0,0,.22); padding:22px 20px; color:var(--ink); opacity:0; visibility:hidden; }
.fc.hot { background:GRAIN, var(--y); }
.fc .n { display:block; font-family:Didot,serif; font-weight:700; font-size:30px; color:var(--bronze); }
.fc .w { display:block; font-size:52px; line-height:1.12; margin-top:8px; }
"""
cj = []
for i, (n, w, a, t_, hot) in enumerate(CARDS):
    dx, dy = 520 * math.sin(math.radians(a)), -520 * math.cos(math.radians(a))
    cj.append(f'tl.fromTo("#fc07_{i}", {{ x: 0, y: 0, rotation: 0, scale: 0.4, autoAlpha: 0 }}, {{ x: {dx:.1f}, y: {dy:.1f}, rotation: {a}, scale: 1, autoAlpha: 1, duration: 0.55, ease: "back.out(1.5)" }}, T + {t_});')
JS.append(f"""(function () {{ const T = {T}, D = {D};
scene("#s07", T, T + D);
tl.fromTo("#r07", {{ autoAlpha: 1 }}, {{ autoAlpha: 0, duration: 0.55, ease: "power1.inOut" }}, T + 0.35);
tl.fromTo("#pz07", {{ scale: 1 }}, {{ scale: 0.7, duration: 0.8, ease: "power3.inOut" }}, T + 0.3);
fade("#d07k", T + 0.55, 0.4);
{"".join(cj)}
tl.to("#fc07_3", {{ scale: 1.08, duration: 0.35, ease: "power2.out", yoyo: true, repeat: 1 }}, T + 3.8); twinkle("sp07", 2, T + 3.85);
}})();""")
sfx("嗖", T + 0.3); sfx("啵", *[T + c[3] for c in CARDS]); sfx("叮", T + 3.85)

# ================= 08 3D 翻牌 =================
d = D_("08"); T, D = d["T"], d["D"]
HTML.append(f"""<div class="scene" id="s08">
  <div class="lay" id="cz08">{vid("v08", "08.mp4", d, next(TR))}</div>
  <div id="c08p"><div id="c08">
    <div class="face f"><div class="kicker">如果等到</div><div class="l1 serif">大模型能力非常强</div><div class="l2 serif hid" id="c08l2">再入行做 FDE？</div></div>
    <div class="face b"><div class="kicker k2">那时候</div><div class="l3 serif">已经<span class="mkw">轮不着你了<i class="mk" id="c08mk"></i></span></div></div>
  </div></div>
</div>""")
CSS += """
#cz08 { transform-origin:540px 1920px; }
#c08p { position:absolute; left:70px; top:130px; width:940px; height:392px; perspective:1500px; }
#c08 { position:absolute; left:0; top:0; width:940px; height:392px; transform-style:preserve-3d; opacity:0; visibility:hidden; }
.face { position:absolute; left:0; top:0; width:940px; height:392px; border-radius:26px; backface-visibility:hidden; -webkit-backface-visibility:hidden; padding:34px 46px; box-shadow:0 24px 60px rgba(0,0,0,.28); }
.face.f { background:GRAIN, var(--cream); color:var(--ink); }
.face.b { background:GRAIN, var(--y); color:var(--ink); transform:rotateX(180deg); }
.face .k2 { color:var(--ink); } .face .k2::before { background:var(--ink); }
.l1 { font-size:66px; line-height:1.2; margin-top:16px; }
.l2 { font-size:88px; line-height:1.2; margin-top:4px; }
.l3 { font-size:104px; line-height:1.2; margin-top:30px; }
.l3 .mk { background:#fff; height:30px; bottom:14px; }
"""
JS.append(f"""(function () {{ const T = {T}, D = {D};
scene("#s08", T, T + D);
tl.fromTo("#cz08", {{ scale: 1.03 }}, {{ scale: 1.09, duration: D, ease: "none" }}, T);
tl.fromTo("#c08", {{ autoAlpha: 0, rotationY: -78, rotationX: 0 }}, {{ autoAlpha: 1, rotationY: -9, duration: 0.75, ease: "power3.out" }}, T + 0.05);
inn("#c08l2", T + 1.56, 0.45);
tl.to("#c08", {{ rotationX: 180, rotationY: 9, duration: 0.85, ease: "power3.inOut" }}, T + 3.98);
tl.to("#c08p", {{ y: -18, scale: 1.04, duration: 0.42, ease: "power2.out", yoyo: true, repeat: 1 }}, T + 3.98);
mark("#c08mk", T + 4.75);
}})();""")
sfx("嗖", T + 0.05, T + 3.98); sfx("啵", T + 1.56); sfx("咚", T + 4.45); sfx("哒", T + 4.75)

# ================= 09 拉远揭示 =================
d = D_("09"); T, D = d["T"], d["D"]
HTML.append(f"""<div class="scene" id="s09"><div class="paperbg"></div>
  <div class="lay" id="pg09">
    <div id="mh09"><span class="serif">栏目名</span><span class="r">观察 · 企业 × AI</span></div>
    <i id="rl09"></i>
    <div id="hd09" class="serif">当企业开始<span class="mkw">拥抱 AI<i class="mk" id="hd09mk"></i></span></div>
    <div id="cp09"><i></i>你的名字 · 你的身份</div>
  </div>
  <div id="ph09"><div class="wv" id="ph09v">{vid("v09", "09.mp4", d, next(TR))}</div></div>
  <div class="o" id="pq09"><div class="kicker">就会发现</div><div class="pq1 serif">数据，</div><div class="pq2 serif"><span class="mkw">需要有人维护<i class="mk" id="pq09mk"></i></span></div></div>
</div>""")
CSS += """
#pg09 { transform-origin:540px 880px; }
#mh09 { position:absolute; left:70px; right:70px; top:120px; display:flex; justify-content:space-between; align-items:baseline; }
#mh09 .serif { font-size:56px; color:var(--ink); }
#mh09 .r { font-size:26px; letter-spacing:.16em; color:var(--bronze); font-weight:600; }
#rl09 { position:absolute; left:70px; right:70px; top:198px; height:3px; background:var(--ink); }
#hd09 { position:absolute; left:70px; top:238px; font-size:80px; line-height:1.15; color:var(--ink); white-space:nowrap; }
#hd09 .mk { height:26px; bottom:10px; }
#cp09 { position:absolute; left:170px; top:1388px; display:flex; align-items:center; gap:12px; font-size:26px; font-weight:600; letter-spacing:.08em; color:var(--ink); }
#cp09 i { width:13px; height:13px; border-radius:50%; background:var(--red); }
#ph09 { position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:hidden; background:#000; box-shadow:0 0 0 0px #FBF8F1, 0 0 0 rgba(0,0,0,0); }
#pq09 { left:520px; top:1140px; width:410px; padding:22px 26px 26px; border-radius:18px; background:GRAIN, var(--cream); box-shadow:0 20px 50px rgba(0,0,0,.28); color:var(--ink); }
#pq09 .pq1 { font-size:54px; line-height:1.15; margin-top:10px; }
#pq09 .pq2 { font-size:58px; line-height:1.2; }
#pq09 .mk { height:22px; bottom:8px; }
"""
JS.append(f"""(function () {{ const T = {T}, D = {D}, P = T + 0.3, dd = 1.15, ez = "power3.inOut";
scene("#s09", T, T + D);
tl.to("#ph09", {{ x: 160, y: 400, width: 760, height: 960, rotation: -2, borderRadius: 6, boxShadow: "0 0 0 14px #FBF8F1, 0 34px 80px rgba(0,0,0,.32)", duration: dd, ease: ez }}, P);
tl.to("#ph09v", {{ scale: 0.704, y: -205, duration: dd, ease: ez }}, P);
tl.fromTo("#pg09", {{ scale: 1.45, autoAlpha: 0 }}, {{ scale: 1, autoAlpha: 1, duration: dd, ease: ez }}, P);
mark("#hd09mk", T + 1.6);
pop("#pq09", T + 2.49, 3); mark("#pq09mk", T + 3.65);
}})();""")
sfx("嗖", T + 0.3); sfx("哒", T + 1.6, T + 3.65); sfx("啵", T + 2.49)

# ================= 10 横向长卷 =================
d = D_("10"); T, D = d["T"], d["D"]
HTML.append(f"""<div class="scene" id="s10"><div class="paperbg"></div>
  <div class="win" id="w10" style="left:180px;top:110px;width:720px;height:960px;border-radius:28px"><div class="wv" id="w10v">{vid("v10", "10.mp4", d, next(TR))}</div></div>
  <div id="trk10">
    <i id="ln10"></i><i class="dt" style="left:530px"></i><i class="dt" style="left:1310px"></i><i class="dt" style="left:2090px"></i>
    <i class="chev" style="left:906px"></i><i class="chev" style="left:1686px"></i>
    <div class="stc" id="st10a" style="left:240px"><div class="kicker">我们需要</div><div class="sn serif sm">筛选</div>
      <div class="chips"><span class="chip ok hid" id="ch10a">能做 ✓</span><span class="chip no hid" id="ch10b">不能做 ✕</span></div></div>
    <div class="stc" id="st10b" style="left:1020px"><div class="kicker">筛选的</div><div class="sn serif">标准是——</div></div>
    <div class="stc dark" id="st10c" style="left:1800px"><div class="s1 serif">能不能给企业</div><div class="s2 serif hid" id="st10c2"><span class="mkw">带来价值<i class="mk" id="st10mk"></i></span></div></div>
  </div>
</div>""")
CSS += """
#trk10 { position:absolute; left:0; top:1110px; width:2700px; height:300px; }
#ln10 { position:absolute; left:0; top:146px; width:2700px; height:4px; background:rgba(142,106,44,.45); }
#trk10 .dt { position:absolute; top:138px; width:20px; height:20px; border-radius:50%; background:var(--bronze); }
#trk10 .chev { position:absolute; top:128px; width:36px; height:36px; border-top:6px solid var(--bronze); border-right:6px solid var(--bronze); transform:rotate(45deg); opacity:.7; }
.stc { position:absolute; top:22px; width:600px; height:250px; border-radius:22px; background:GRAIN, var(--cream); box-shadow:0 20px 50px rgba(0,0,0,.2); padding:26px 34px; color:var(--ink); opacity:0; visibility:hidden; }
.stc .sn { font-size:84px; line-height:1.1; margin-top:8px; }
.stc .sn.sm { font-size:72px; }
.stc .chips { position:absolute; left:34px; top:164px; display:flex; gap:14px; }
.chip { padding:8px 22px; border-radius:30px; font-size:32px; font-weight:600; }
.chip.ok { background:var(--ink); color:var(--y); } .chip.no { background:var(--red); color:#fff; }
.stc.dark { background:var(--ink); color:var(--cream); }
.stc .s1 { font-size:62px; line-height:1.15; margin-top:6px; }
.stc .s2 { font-size:100px; line-height:1.15; color:var(--y); }
.stc .s2 .mkw { color:var(--y); } .stc .s2 .mk { background:rgba(255,210,63,.28); height:30px; bottom:14px; }
"""
JS.append(f"""gsap.set("#w10v", {{ scale: 0.6667, y: -117 }});
(function () {{ const T = {T}, D = {D};
scene("#s10", T, T + D);
tl.to("#w10v", {{ scale: 0.7, x: -18, y: -150, duration: D, ease: "none" }}, T);
tl.fromTo("#trk10", {{ x: 0, y: 70, autoAlpha: 0 }}, {{ y: 0, autoAlpha: 1, duration: 0.5, ease: "power3.out" }}, T + 0.05);
pop("#st10a", T + 0.12); pop("#ch10a", T + 1.48); pop("#ch10b", T + 1.92);
tl.to("#trk10", {{ x: -780, duration: 0.75, ease: "power3.inOut" }}, T + 2.38);
pop("#st10b", T + 2.75);
tl.to("#trk10", {{ x: -1560, duration: 0.75, ease: "power3.inOut" }}, T + 4.25);
pop("#st10c", T + 4.5); slam("#st10c2", T + 5.45); mark("#st10mk", T + 5.75);
}})();""")
sfx("啵", T + 0.12, T + 1.48, T + 1.92, T + 2.75, T + 4.5); sfx("嗖", T + 2.38, T + 4.25); sfx("咚", T + 5.5); sfx("哒", T + 5.75)

# ================= 11 镂空大字 =================
d = D_("11"); T, D = d["T"], d["D"]
OX, OY = 290, 835   # 「1」那一竖的中心（缩放中心），按截图校准
HTML.append(f"""<div class="scene" id="s11">
  <div class="lay" id="vz11">{vid("v11", "11.mp4", d, next(TR))}</div>
  <svg id="mk11" class="lay hid" width="1080" height="1920" viewBox="0 0 1080 1920">
    <defs>
      <pattern id="gr11" patternUnits="userSpaceOnUse" width="220" height="220"><image href="{GRAIN_URI}" width="220" height="220"/></pattern>
      <mask id="m11" maskUnits="userSpaceOnUse" x="-20000" y="-20000" width="41080" height="41920">
        <rect x="-20000" y="-20000" width="41080" height="41920" fill="#fff"/>
        <text id="t11" x="540" y="1030" text-anchor="middle" font-family="Songti SC" font-weight="900" font-size="540" fill="#000">100</text>
      </mask>
    </defs>
    <g mask="url(#m11)"><rect x="-10" y="-10" width="1100" height="1940" fill="#EAE2D2"/><rect x="-10" y="-10" width="1100" height="1940" fill="url(#gr11)"/></g>
  </svg>
  <div class="o" id="d11k">我们有一个理论</div>
  <div class="o serif" id="d11l">个<span class="mkw">实习生理论<i class="mk" id="d11mk"></i></span></div>
</div>""")
CSS += """
#vz11 { transform-origin:540px 900px; }
#d11k { left:0; right:0; top:520px; text-align:center; font-size:36px; letter-spacing:.26em; color:var(--bronze); font-weight:600; }
#d11l { left:0; right:0; top:1078px; text-align:center; font-size:96px; line-height:1.15; color:var(--ink); }
#d11l .mk { height:30px; bottom:12px; }
"""
JS.append(f"""(function () {{ const T = {T}, D = {D};
scene("#s11", T, T + D);
tl.fromTo("#vz11", {{ scale: 1.02 }}, {{ scale: 1.08, duration: D, ease: "none" }}, T);
tl.set("#mk11", {{ autoAlpha: 1 }}, T + 1.42);
tl.fromTo("#t11", {{ scale: 40, svgOrigin: "{OX} {OY}" }}, {{ scale: 1, svgOrigin: "{OX} {OY}", duration: 0.62, ease: "power3.out", immediateRender: false }}, T + 1.42);
fade("#d11k", T + 1.75, 0.35); inn("#d11l", T + 1.94, 0.45); mark("#d11mk", T + 2.3);
out("#d11k", T + 2.72); out("#d11l", T + 2.72);
tl.to("#t11", {{ scale: 44, svgOrigin: "{OX} {OY}", duration: 0.55, ease: "power3.in" }}, T + 2.8);
tl.set("#mk11", {{ autoAlpha: 0 }}, T + 3.36);
}})();""")
sfx("嗖", T + 1.42, T + 2.8); sfx("啵", T + 1.94); sfx("哒", T + 2.3)

# ================= 12 翻页 =================
d = D_("12"); T, D = d["T"], d["D"]
HTML.append(f"""<div class="scene" id="s12"><div id="bk12">
  <div class="pg" id="pg12b"><div class="pgf2">
    <div class="win" style="left:460px;top:300px;width:560px;height:750px;border-radius:24px"><div class="wv" id="w12bv">{vid("v12b", "12b.mp4", d, next(TR))}</div></div>
    <div class="o" id="p2k"><div class="kicker">但是</div></div>
    <div class="o serif" id="p2a">你有一些</div>
    <div class="o serif" id="p2b">文档</div>
    <div class="o serif" id="p2c">需要</div>
    <div class="o serif" id="p2d"><span class="mkw">及时更新<i class="mk" id="p2mk"></i></span></div>
    <i id="sh12b"></i>
  </div></div>
  <div class="pg" id="pg12a">
    <div class="pgf">
      <div class="win" style="left:60px;top:300px;width:560px;height:750px;border-radius:24px"><div class="wv" id="w12av">{vid("v12a", "12.mp4", d, next(TR))}</div></div>
      <div class="o" id="p1k"><div class="kicker">交给 FDE</div></div>
      <div class="o serif" id="p1a">去维护</div>
      <div class="o serif" id="p1b">成本</div>
      <div class="o tag red" id="p1tag">可能很高</div>
      <i id="sh12"></i>
    </div>
    <div class="pgb"></div>
  </div>
</div></div>""")
CSS += """
#bk12 { position:absolute; inset:0; perspective:2400px; perspective-origin:540px 900px; }
.pg { position:absolute; inset:0; }
.pgf2 { position:absolute; inset:0; background:GRAIN, var(--paper); }
#pg12a { transform-style:preserve-3d; transform-origin:0 50%; }
.pgf, .pgb { position:absolute; inset:0; backface-visibility:hidden; -webkit-backface-visibility:hidden; background:GRAIN, var(--paper); }
.pgb { transform:rotateY(180deg); background:GRAIN, #E0D6C3; }
#sh12 { position:absolute; inset:0; background:linear-gradient(to right, rgba(0,0,0,0) 0%, rgba(0,0,0,.45) 100%); opacity:0; visibility:hidden; }
#sh12b { position:absolute; inset:0; background:linear-gradient(to right, rgba(0,0,0,.45) 0%, rgba(0,0,0,0) 60%); opacity:0; visibility:hidden; }
#p1k { left:664px; top:330px; } #p1a { left:660px; top:378px; font-size:84px; line-height:1.15; color:var(--ink); }
#p1b { left:660px; top:500px; font-size:136px; line-height:1.1; color:var(--ink); }
#p1tag { left:676px; top:680px; font-size:44px; }
#p2k { left:64px; top:330px; } #p2a { left:60px; top:380px; font-size:64px; line-height:1.15; color:var(--ink); }
#p2b { left:56px; top:460px; font-size:156px; line-height:1.1; color:var(--ink); }
#p2c { left:62px; top:676px; font-size:58px; line-height:1.15; color:var(--grey); }
#p2d { left:58px; top:744px; font-size:84px; line-height:1.15; color:var(--ink); }
#p2d .mk { height:26px; bottom:10px; }
"""
JS.append(f"""gsap.set("#w12av", {{ scale: 0.5185, y: -150 }}); gsap.set("#w12bv", {{ scale: 0.5185, y: -150 }});
(function () {{ const T = {T}, D = {D}, P = T + 2.0;
scene("#s12", T, T + D);
fade("#p1k", T + 0.05, 0.3); inn("#p1a", T + 0.1, 0.45);
tl.fromTo("#p1b", {{ autoAlpha: 0, y: 30 }}, {{ autoAlpha: 1, y: 0, duration: 0.45, ease: "power3.out" }}, T + 1.0); pop("#p1tag", T + 1.5, -5);
tl.to("#pg12a", {{ rotationY: -180, duration: 0.95, ease: "power2.inOut" }}, P);
tl.to("#sh12", {{ autoAlpha: 0.75, duration: 0.48, ease: "power1.in" }}, P);
tl.fromTo("#sh12b", {{ autoAlpha: 0 }}, {{ autoAlpha: 0.55, duration: 0.3 }}, P + 0.1); tl.to("#sh12b", {{ autoAlpha: 0, duration: 0.5 }}, P + 0.5);
fade("#p2k", P + 0.55, 0.3); inn("#p2a", P + 0.62, 0.45); slam("#p2b", T + 3.88);
inn("#p2c", T + 4.43, 0.4); inn("#p2d", T + 4.8, 0.45); mark("#p2mk", T + 5.2);
}})();""")
sfx("啵", T + 0.1, T + 1.5); sfx("咚", T + 1.0); sfx("纸", T + 2.05); sfx("咚", T + 3.95); sfx("哒", T + 5.2)

# ---------------- 字幕时间 ----------------
JS.append(f"""const CUES = {json.dumps(CUE_T)};
CUES.forEach(function (c, i) {{ tl.set("#c" + i, {{ autoAlpha: 1 }}, c[0]); tl.set("#c" + i, {{ autoAlpha: 0 }}, c[1] - 0.001); }});
tl.set({{}}, {{}}, {TOTAL});
window.__timelines["main"] = tl;""")

BODY = f"""<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{chr(10).join(HTML)}
<div id="subs">{"".join(SUBS)}</div>
<audio id="voice" src="voice.wav" data-start="0" data-duration="{TOTAL}" data-volume="1"></audio>
<audio id="sfx" src="sfx.wav" data-start="0" data-duration="{TOTAL}" data-volume="1"></audio>
</div>"""
PAGE = f"""<!doctype html>
<html lang="zh-CN" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS.replace("GRAIN", GRAIN)}</style></head>
<body>
{BODY}
<script>{JS_HEAD}
{chr(10).join(JS)}</script>
</body></html>"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(PAGE)
ids = re.findall(r'id="([^"]+)"', PAGE); dup = {i for i in ids if ids.count(i) > 1}
assert not dup, f"重复的 id：{dup}"
used = {u for u in re.findall(r'"#([A-Za-z][\w-]*)', PAGE) if not re.fullmatch(r"[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}", u)}
missing = sorted(u for u in used if u not in ids and u not in ("c",))
assert not missing, f"用到但页面里没有的 id：{missing}"

# ---------------- 人声：每段原声放在它的起点 ----------------
SR = 48000; N = int(round(TOTAL * SR)) + SR; voice = np.zeros((N, 2), np.float32)
for d in DEMOS:
    raw = subprocess.check_output([FF, "-v", "error", "-i", os.path.join(HERE, "clips", d["clip"]), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    a = np.frombuffer(raw, np.float32).reshape(-1, 2); i = int(round(d["T"] * SR)); voice[i:i + len(a)] += a[: N - i]
with wave.open(os.path.join(HERE, "voice.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(voice, -1, 1) * 32767).astype("<i2").tobytes())
json.dump(SFX, open(os.path.join(HERE, "事件.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, os.path.join(SHARED, "音效轨.py"), os.path.join(HERE, "事件.json"), str(TOTAL), "-o", os.path.join(HERE, "sfx.wav")], check=True)
print(f"总长 {TOTAL} 秒；字幕 {len(CUE_T)} 条；" + "；".join(f"{d['k']} {d['T']:.2f}+{d['D']:.2f}" for d in DEMOS))
