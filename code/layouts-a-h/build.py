#!/usr/bin/env python3
"""一整条竖屏口播片（73.8 秒），用到 A、B、D、E、F、G、H 七种版式。C 在 ../layout-c。
顺序：A 全屏＋顶部标题卡 → F 深色讲解＋小窗 → D 左人右字 → G 全屏＋角上小卡 → B 居中金句 → H 照片页
→ F → 全屏＋头顶卡 → E 上人下字 → B → F → E，最后定格。
用法：先在 code/ 里跑一次 python3 占位素材.py，再 python3 build.py，会生成 index.html 和 sfx.wav，用 HyperFrames 渲染成片。
换成自己的片子：把 aroll_x1.1.mp4、两张照片、字幕.srt 换掉，再改下面的文字和时间。
时间都按原速写，最后整条时间轴加速到 1.1 倍；CUT(k) 是剪口的帧号，用景别变化把跳切盖住。
脸几乎占满画面宽，所以字幕放在 y=1480，嘴的下面；人站远一点的片子要重新量位置。"""
import json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPEED = 1.1
AROLL = "aroll_x1.1.mp4"      # 2214 帧 = 73.8 秒（结尾定格 1.57 秒）
DUR = 73.8                    # 加速后的片长（data-duration、音效轨长度）
DUR0 = round(DUR * SPEED, 3)  # 时间轴按原速写的总长 81.18
SHARED = os.path.join(HERE, "..", "shared")          # 纸纹、音效、拼音效的脚本
GRAIN = open(os.path.join(SHARED, "grain.txt"), encoding="utf-8").read().strip()

# ---------------- 字幕（时间就是原速时间轴）+ 标黄的词 ----------------
SRT = os.path.join(HERE, "字幕.srt")
HL = [[], ["拥抱AI"], ["开发"], ["工具"], [], ["培训方式"], [], [], [], ["两天课"],
      ["通识"], ["哪些步骤"], ["什么程度"], ["没有办法"], ["积极性"], [], [], ["培训赛"], [], ["比赛"],
      ["有奖金"], [], ["拿出一部分"], ["一二等奖"], ["FDE"], [], ["孵化的选手"], [], ["一起去开发"], ["最重复"],
      ["最耗时"], ["最容易出错"], [], ["一个培训的钱"], ["开发了工具"], ["会用AI"], ["非常值得"], [], ["去赚钱"], [],
      [], ["做出工具"], ["做不出来"], ["非常厉害"], ["难度较高"], ["交给我们"], ["利润"], [], [], ["非常低的成本"],
      [], ["第一步"]]
def ts(s):
    h, m, rest = s.split(":"); sec, ms = rest.split(","); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
CUES = []
for blk in open(SRT, encoding="utf-8").read().strip().split("\n\n"):
    ln = blk.strip().split("\n"); a, b = [ts(x.strip()) for x in ln[1].split("-->")]; CUES.append([a, b, ln[2].strip()])
assert len(CUES) == len(HL), (len(CUES), len(HL))
for (a, b, t), ws in zip(CUES, HL):
    for w in ws: assert w in t, (w, t)
def hl(text, words):
    for w in words: text = text.replace(w, f'<span class="hl">{w}</span>', 1)
    return text
SUBS = "".join(f'<div class="cue{" first" if i == 0 else ""}" id="c{i}">{hl(t, HL[i])}</div>' for i, (a, b, t) in enumerate(CUES))

def sparkles(prefix, pts): return "".join(f'<i class="spk" id="{prefix}{i}" style="left:{x:.0f}px;top:{y:.0f}px;width:{s}px;height:{s}px"></i>' for i, (x, y, s) in enumerate(pts))

# 获奖合影（1440×816）里两块奖牌的位置，占整张图的比例（%）：一等奖 10000、二等奖 5000
HL1 = dict(left=45.2, top=43.8, width=7.6, height=10.6)
HL2 = dict(left=63.4, top=41.5, width=6.9, height=10.4)
def box(d): return ";".join(f"{k}:{v}%" for k, v in d.items())

# F2：两张卡到「你的企业」的箭头（三次贝塞尔；算出长度给描线动画，箭头三角按末端方向摆）
def arrow(p0, p1, p2, p3):
    def at(t):
        m = 1 - t
        return tuple(m ** 3 * a + 3 * m * m * t * b + 3 * m * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
    pts = [at(i / 200) for i in range(201)]
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(200))
    ux, uy = p3[0] - p2[0], p3[1] - p2[1]; n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    tip = (p3[0] + ux * 16, p3[1] + uy * 16); b1 = (p3[0] - uy * 13, p3[1] + ux * 13); b2 = (p3[0] + uy * 13, p3[1] - ux * 13)
    d = "M {} {} C {} {}, {} {}, {} {}".format(*p0, *p1, *p2, *p3)
    head = " ".join(f"{x:.1f},{y:.1f}" for x, y in (tip, b1, b2))
    return d, math.ceil(L) + 8, head
ARA, LAR, AHA = arrow((250, 722), (250, 840), (470, 850), (520, 928))
ARB, LBR, AHB = arrow((720, 722), (720, 820), (716, 870), (712, 928))

CSS = r"""
@font-face { font-family:"Songti SC"; src:local("STSongti-SC-Black"), local("Songti SC Black"); font-weight:900; }
@font-face { font-family:"Hiragino Sans GB"; src:local("HiraginoSansGB-W6"), local("Hiragino Sans GB W6"); font-weight:600; }
@font-face { font-family:"Hiragino Sans GB"; src:local("HiraginoSansGB-W3"), local("Hiragino Sans GB W3"); font-weight:400; }
@font-face { font-family:"Didot"; src:local("Didot-Bold"), local("Didot Bold"); font-weight:700; }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
body { font-family:"Hiragino Sans GB",sans-serif; }
:root { --cream:#F5EFE3; --ink:#1B1A18; --bronze:#8E6A2C; --y:#FFD23F; --red:#D8432E; --navy:#0D1420; --dim:rgba(245,239,227,.62); --paper:#EAE2D2; }
.serif { font-family:"Songti SC",serif; font-weight:900; }
.y { color:var(--y); }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; }
#exp { position:absolute; inset:0; z-index:1; background:radial-gradient(120% 80% at 50% 30%, #18233A 0%, var(--navy) 62%, #070B12 100%); opacity:0; visibility:hidden; }
#exp .gridbg { position:absolute; inset:0; background-image:linear-gradient(rgba(245,239,227,.05) 1px, transparent 1px), linear-gradient(90deg, rgba(245,239,227,.05) 1px, transparent 1px); background-size:60px 60px; }
.ex { position:absolute; inset:0; opacity:0; visibility:hidden; }
.ex-label { position:absolute; left:80px; top:170px; font-size:28px; letter-spacing:.3em; color:var(--dim); font-weight:600; opacity:0; visibility:hidden; }
.ex-title { position:absolute; left:80px; right:60px; top:222px; font-size:66px; line-height:1.18; color:var(--cream); opacity:0; visibility:hidden; }
#paper { position:absolute; inset:0; z-index:1; background:GRAIN, var(--paper); opacity:0; visibility:hidden; }
#paper .rule { position:absolute; left:60px; right:60px; top:118px; height:2px; background:rgba(27,26,24,.18); }
#camWrap { position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:hidden; z-index:2; background:#000;
  box-shadow:0 0 0 6px var(--cream), 0 26px 60px rgba(0,0,0,.30); }
#cam { position:absolute; left:0; top:0; width:1080px; height:1920px; }
#cam video { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
#shade { position:absolute; inset:0; z-index:3; background:radial-gradient(75% 55% at 8% 82%, rgba(6,7,10,.92) 0%, rgba(6,7,10,.7) 42%, rgba(6,7,10,0) 100%); opacity:0; visibility:hidden; }
#dim { position:absolute; inset:0; z-index:3; background:radial-gradient(90% 60% at 50% 45%, rgba(8,10,14,.55) 0%, rgba(8,10,14,.78) 100%); opacity:0; visibility:hidden; }
.ov { position:absolute; z-index:5; opacity:0; visibility:hidden; }
.card { left:60px; right:60px; top:120px; padding:26px 40px 30px; color:var(--ink); border-radius:24px; background:GRAIN, var(--cream); box-shadow:0 22px 60px rgba(0,0,0,.26), 0 2px 0 rgba(255,255,255,.6) inset; }
.card.board { top:1040px; right:140px; }
.kicker { display:flex; align-items:center; gap:14px; font-size:28px; letter-spacing:.22em; color:var(--bronze); font-weight:600; }
.kicker::before { content:""; width:40px; height:7px; border-radius:4px; background:var(--y); }
.headline { font-size:62px; line-height:1.2; margin-top:12px; letter-spacing:.01em; }
.mkw { position:relative; display:inline-block; z-index:0; isolation:isolate; }
.mkw .mk { position:absolute; left:-4px; right:-4px; bottom:8px; height:26px; background:var(--y); z-index:-1; transform-origin:0 50%; transform:scaleX(0); border-radius:4px; }
.tag { position:absolute; padding:10px 22px; border-radius:10px; font-size:38px; font-weight:600; transform:rotate(-6deg); }
.tag.red { background:var(--red); color:#fff; }
.tag.yel { background:var(--y); color:var(--ink); box-shadow:0 12px 30px rgba(0,0,0,.25); }
#root > .spk { z-index:6; }
.spk { position:absolute; background:var(--y); clip-path:polygon(50% 0,61% 39%,100% 50%,61% 61%,50% 100%,39% 61%,0 50%,39% 39%); opacity:0; visibility:hidden; }
.pv { padding:10px 26px; border-radius:40px; font-size:36px; font-weight:600; opacity:0; visibility:hidden; }
.pv.grey { background:#D9D2C4; color:#6E675C; }
.pv.hot { background:var(--y); color:var(--ink); box-shadow:0 8px 20px rgba(0,0,0,.12); }
/* A：开头问题卡，「开发」时第二行换掉 */
.ql { font-size:62px; line-height:1.24; margin-top:12px; letter-spacing:.01em; }
.qslot { position:relative; height:77px; margin-top:6px; }
.qslot .ql { position:absolute; left:0; top:0; margin:0; white-space:nowrap; }
#q2b { opacity:0; visibility:hidden; }
#atag { right:70px; top:372px; font-size:40px; transform:rotate(-4deg); }
/* 名片 */
#idn { left:44px; top:1305px; padding:16px 24px 18px; border-radius:16px; background:GRAIN, var(--cream); color:var(--ink); box-shadow:0 16px 40px rgba(0,0,0,.25); }
#idn .nm { font-size:58px; line-height:1; }
#idn .rule { width:0; height:6px; background:var(--y); margin:12px 0 10px; border-radius:3px; }
#idn .ro { font-size:28px; letter-spacing:.12em; color:var(--bronze); font-weight:600; }
/* F1：两天课的时间线 */
.prow { display:flex; gap:22px; margin-top:20px; }
#ex1p { position:absolute; left:80px; top:226px; display:flex; gap:22px; }
#ex1t { top:336px; }
.tline { position:absolute; top:604px; height:6px; border-radius:3px; background:rgba(245,239,227,.7); transform-origin:0 50%; transform:scaleX(0); }
#tlA { left:90px; width:600px; } #tlB { left:690px; width:300px; }
.day { position:absolute; top:530px; width:230px; height:150px; border-radius:20px; background:GRAIN, var(--cream); color:var(--ink); display:flex; flex-direction:column; align-items:center; justify-content:center; box-shadow:0 18px 40px rgba(0,0,0,.4); opacity:0; visibility:hidden; }
.day .dt { font-size:56px; line-height:1.1; }
.day .ds { font-size:26px; letter-spacing:.2em; color:var(--bronze); font-weight:600; margin-top:6px; }
#day1, #slot1 { left:130px; } #day2, #slot2 { left:420px; }
.slot { position:absolute; top:530px; width:230px; height:150px; border-radius:20px; border:3px dashed rgba(245,239,227,.38); opacity:0; visibility:hidden; }
#endTag { position:absolute; left:706px; top:540px; padding:14px 28px; border-radius:12px; background:var(--red); color:#fff; font-size:48px; font-weight:600; transform:rotate(-5deg); box-shadow:0 14px 34px rgba(0,0,0,.4); opacity:0; visibility:hidden; }
/* D：两天课讲的三条 */
.dtitle { left:60px; right:60px; top:150px; color:var(--ink); }
.dtitle .headline { font-size:62px; margin-top:12px; }
.rcol { left:632px; width:350px; top:400px; }
.qc { position:relative; margin-bottom:20px; padding:18px 24px; border-radius:18px; background:GRAIN, var(--cream); box-shadow:0 14px 34px rgba(0,0,0,.18); font-size:42px; line-height:1.25; font-weight:600; color:var(--ink); opacity:0; visibility:hidden; }
.qc .n { display:block; font-family:Didot,serif; font-weight:700; font-size:28px; color:var(--bronze); margin-bottom:2px; }
/* G：左上小卡，积极性条涨一点又掉回去 */
#g1 { left:60px; top:150px; width:460px; padding:22px 28px 28px; border-radius:20px; background:GRAIN, var(--cream); color:var(--ink); box-shadow:0 18px 44px rgba(0,0,0,.28); }
#g1 .gt { font-size:50px; line-height:1.15; margin-top:10px; }
.gtrk { position:relative; margin-top:18px; width:100%; height:28px; border-radius:14px; background:#DDD5C6; overflow:hidden; }
#g1bar { position:absolute; left:0; top:0; bottom:0; width:100%; background:var(--y); transform-origin:0 50%; border-radius:14px; }   /* 起始 scaleX 0 由 fromTo 先画出来；CSS 里写 transform 会和后面的 to() 冲突 */
#g1tag { left:290px; top:392px; font-size:44px; transform:rotate(-5deg); }
/* B：居中金句 */
#bk, #bk2 { left:0; right:0; top:610px; text-align:center; font-size:44px; letter-spacing:.3em; color:var(--cream); font-weight:600; }
#bw { left:0; right:0; top:680px; text-align:center; font-size:230px; line-height:1.1; color:var(--cream); text-shadow:0 18px 50px rgba(0,0,0,.45); }
#bw2 { left:0; right:0; top:690px; text-align:center; font-size:168px; line-height:1.15; color:var(--cream); text-shadow:0 18px 50px rgba(0,0,0,.45); }
#bw .mk { height:60px; bottom:26px; left:-10px; right:-10px; }
#bw2 .mk { height:46px; bottom:22px; left:-8px; right:-8px; }
#bw .mkw, #bw2 .mkw { color:var(--cream); }
#brow { left:0; right:0; top:1000px; display:flex; justify-content:center; align-items:center; gap:28px; }
.pl { padding:12px 36px; border-radius:46px; font-size:52px; font-weight:600; background:var(--cream); color:var(--ink); box-shadow:0 12px 30px rgba(0,0,0,.3); opacity:0; visibility:hidden; }
.pl.hot { background:var(--y); }
#bplus { font-size:70px; color:var(--cream); font-weight:600; opacity:0; visibility:hidden; }
/* 照片页 */
#pile { position:absolute; inset:0; z-index:5; }
.pp { position:absolute; padding:10px; background:#FBF8F1; border-radius:4px; box-shadow:0 24px 54px rgba(0,0,0,.30), 0 2px 6px rgba(0,0,0,.10); opacity:0; visibility:hidden; }
.pim { position:relative; overflow:hidden; border-radius:2px; }
#zm { position:relative; transform-origin:57.9% 47.9%; }
#zm img { display:block; width:100%; height:auto; }
.hlbox { position:absolute; display:block; border:5px solid var(--y); border-radius:10px; box-shadow:0 0 0 2px rgba(0,0,0,.25), 0 0 22px rgba(255,210,63,.6); clip-path:inset(0% 100% 0% 0%); }
.pp .cap { height:52px; display:flex; align-items:center; gap:12px; padding:6px 4px 0; font-size:28px; font-weight:600; letter-spacing:.08em; color:var(--ink); }
.pp .cap i { width:13px; height:13px; border-radius:50%; background:var(--red); }
#pcTag { right:52px; top:120px; z-index:6; }
#pt1, #pt3 { left:352px; top:1040px; font-size:52px; color:var(--ink); }
#pt2, #pt4 { left:346px; top:1112px; font-size:92px; line-height:1.15; color:var(--ink); }
#pt2 .mk { height:34px; bottom:12px; }
/* F2：外部 FDE 进到你的企业 */
.src { position:absolute; top:370px; height:344px; border-radius:22px; background:GRAIN, var(--cream); color:var(--ink); box-shadow:0 24px 60px rgba(0,0,0,.45); padding:22px 26px; opacity:0; visibility:hidden; }
.src .n { font-family:Didot,serif; font-weight:700; font-size:30px; color:var(--bronze); }
.src .sn { font-size:58px; line-height:1.15; margin-top:6px; }
#fa { left:80px; width:330px; display:flex; flex-direction:column; justify-content:center; }
#fb { left:440px; width:560px; }
#fb .sph { width:100%; height:190px; border-radius:10px; overflow:hidden; }
#fb .sph img { width:100%; height:100%; object-fit:cover; object-position:50% 38%; display:block; }
#fb .scap { display:flex; align-items:center; gap:10px; font-size:24px; font-weight:600; color:var(--ink); letter-spacing:.08em; margin-top:8px; }
#fb .scap i { width:11px; height:11px; border-radius:50%; background:var(--red); }
#fb .row { display:flex; align-items:baseline; gap:14px; margin-top:2px; }
#fb .sn { font-size:48px; margin-top:0; }
#farr { position:absolute; left:0; top:0; overflow:visible; }
.ar { fill:none; stroke:rgba(245,239,227,.75); stroke-width:5; stroke-linecap:round; }
.ah { fill:rgba(245,239,227,.85); opacity:0; visibility:hidden; }
#fbox { position:absolute; left:440px; top:950px; width:490px; height:350px; border-radius:24px; border:3px dashed rgba(245,239,227,.55); background:rgba(245,239,227,.06); opacity:0; visibility:hidden; }
#fbox .bl { position:absolute; left:28px; top:22px; font-size:30px; letter-spacing:.24em; color:var(--cream); font-weight:600; }
.chip { position:absolute; top:84px; padding:10px 22px; border-radius:30px; background:var(--cream); color:var(--ink); font-size:34px; font-weight:600; box-shadow:0 10px 24px rgba(0,0,0,.35); opacity:0; visibility:hidden; }
#chA { left:24px; } #chB { left:236px; }
#fgo { position:absolute; left:0; right:0; top:178px; text-align:center; font-size:100px; line-height:1.1; color:var(--y); text-shadow:0 10px 30px rgba(0,0,0,.4); opacity:0; visibility:hidden; }
/* 全屏 + 头顶卡：三个「最」 */
#h1 .headline { font-size:58px; }
#h1 .prow { margin-top:18px; gap:20px; }
#h1 .pv { font-size:46px; padding:10px 30px; }
/* E1：一份培训的钱 */
.eln { margin-top:12px; font-size:42px; font-weight:600; color:var(--ink); display:flex; align-items:center; gap:14px; opacity:0; visibility:hidden; }
.eln .n { font-size:40px; color:var(--bronze); }
#e1v { position:absolute; right:40px; bottom:36px; font-size:84px; line-height:1.1; color:var(--ink); transform:rotate(-3deg); opacity:0; visibility:hidden; }
#e1v .mk { height:32px; bottom:10px; }
/* F3：两层工具 */
.tier { position:absolute; height:130px; border-radius:20px; display:flex; align-items:center; justify-content:space-between; padding:0 30px 0 36px; opacity:0; visibility:hidden; }
#tLo { left:80px; width:920px; top:572px; background:GRAIN, var(--cream); color:var(--ink); box-shadow:0 18px 40px rgba(0,0,0,.4); }
#tHi { left:330px; width:670px; top:420px; background:rgba(245,239,227,.10); border:3px solid rgba(245,239,227,.45); color:var(--cream); }
.tier .tn { font-size:56px; }
.vd { display:flex; align-items:center; gap:12px; font-size:38px; font-weight:600; padding:8px 20px 8px 14px; border-radius:12px; }
.vd.ok { background:var(--ink); color:var(--y); }
.vd.no { background:var(--red); color:#fff; }
.vd i { position:relative; width:34px; height:34px; display:block; }
.vd.ok i::after { content:""; position:absolute; left:10px; top:2px; width:11px; height:22px; border-right:6px solid var(--y); border-bottom:6px solid var(--y); transform:rotate(40deg); }
.vd.no i::before, .vd.no i::after { content:""; position:absolute; left:14px; top:2px; width:6px; height:30px; background:#fff; border-radius:3px; transform:rotate(45deg); }
.vd.no i::after { transform:rotate(-45deg); }
#tBox { position:absolute; left:318px; top:408px; width:694px; height:154px; border:6px solid var(--y); border-radius:26px; box-shadow:0 0 30px rgba(255,210,63,.55); clip-path:inset(0% 100% 0% 0%); }
#gk { position:absolute; left:440px; top:948px; font-size:34px; letter-spacing:.12em; color:var(--dim); font-weight:600; opacity:0; visibility:hidden; }
#gv { position:absolute; left:436px; top:998px; font-size:96px; line-height:1.1; color:var(--y); text-shadow:0 10px 30px rgba(0,0,0,.4); opacity:0; visibility:hidden; }
#profit { left:440px; top:1170px; font-size:42px; transform:rotate(-4deg); }
/* E2：台阶 */
#e2 { transform-origin:50% 60%; }
#stairs { position:relative; width:790px; height:268px; margin-top:20px; }
.st { position:absolute; bottom:0; width:170px; border-radius:12px 12px 4px 4px; background:#D9D2C4; transform-origin:50% 100%; transform:scaleY(0); }
#st1 { left:180px; height:72px; display:flex; align-items:center; justify-content:center; }
#st1 span { font-size:38px; font-weight:600; color:var(--ink); opacity:0; visibility:hidden; }
#st2 { left:362px; height:138px; } #st3 { left:544px; height:204px; }
.org { position:absolute; font-size:36px; font-weight:600; color:var(--ink); white-space:nowrap; opacity:0; visibility:hidden; }
#orgA { left:0; bottom:10px; display:flex; align-items:center; gap:10px; }
#orgA i { width:14px; height:14px; border-radius:50%; background:var(--ink); }
#orgB { left:544px; top:0; width:170px; text-align:center; font-size:42px; }
#first { position:absolute; left:180px; bottom:84px; width:170px; text-align:center; font-size:38px; font-weight:600; color:var(--ink); opacity:0; visibility:hidden; }
#first .mk { height:20px; bottom:4px; }
#lowTag { left:4px; top:50px; font-size:32px; transform:rotate(-5deg); }
/* 结尾：杯子挡嘴那一下，上方窗压暗打大字 */
#wdim { position:absolute; left:230px; top:80px; width:620px; height:930px; border-radius:28px; z-index:4; background:radial-gradient(90% 70% at 50% 50%, rgba(8,10,14,.66) 0%, rgba(8,10,14,.86) 100%); opacity:0; visibility:hidden; }
#bstep { left:230px; width:620px; top:400px; text-align:center; color:var(--cream); }
#bstep .k { display:block; font-size:40px; letter-spacing:.24em; font-weight:600; margin-bottom:6px; }
#bstepW { display:inline-block; font-size:170px; line-height:1.1; text-shadow:0 14px 40px rgba(0,0,0,.5); opacity:0; visibility:hidden; }
#bstepW .mkw { color:var(--cream); }
#bstepW .mk { height:44px; bottom:20px; left:-8px; right:-8px; }
/* 字幕：这条是近景，嘴在 y1260～1470，字幕比 11～15 期低 60 */
#subs { position:absolute; left:0; right:0; top:1480px; height:90px; z-index:8; }
.cue { position:absolute; left:30px; right:30px; top:0; text-align:center; font-size:56px; font-weight:600; letter-spacing:.02em; color:#fff; opacity:0; visibility:hidden; white-space:nowrap;
  text-shadow: 3px 0 0 #121212, -3px 0 0 #121212, 0 3px 0 #121212, 0 -3px 0 #121212, 2px 2px 0 #121212, -2px 2px 0 #121212, 2px -2px 0 #121212, -2px -2px 0 #121212, 0 7px 14px rgba(0,0,0,.5); }
.cue.first { opacity:1; visibility:visible; }
.cue .hl { color:var(--y); }
""".replace("GRAIN", GRAIN)

BODY = f"""
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <div id="exp"><div class="gridbg"></div>
    <!-- F1 两天课 -->
    <div class="ex" id="ex1">
      <div class="ex-label" id="ex1l">很多内训是这样的</div>
      <div id="ex1p"><div class="pv grey" id="ex1p1">传统企业内训</div><div class="pv grey" id="ex1p2">AI 内训</div></div>
      <div class="ex-title serif" id="ex1t">到你公司，<span class="y">讲两天课</span></div>
      <i class="tline" id="tlA"></i><i class="tline" id="tlB"></i><i class="slot" id="slot1"></i><i class="slot" id="slot2"></i>
      <div class="day" id="day1"><div class="dt serif">第 1 天</div><div class="ds">讲课</div></div>
      <div class="day" id="day2"><div class="dt serif">第 2 天</div><div class="ds">讲课</div></div>
      <div id="endTag">就结束了</div>
    </div>
    <!-- F2 外部 FDE -->
    <div class="ex" id="ex2">
      <div class="ex-label" id="ex2l">并且</div>
      <div class="ex-title serif" id="ex2t">还会拉入外部的 <span class="y">FDE</span></div>
      <div class="src" id="fa"><div class="n">01</div><div class="sn serif">我们公司</div></div>
      <div class="src" id="fb"><div class="sph"><img src="p_group.jpg" alt=""></div><div class="scap"><i></i>中源黑客松</div>
        <div class="row"><span class="n">02</span><span class="sn serif">团队孵化的选手</span></div></div>
      <svg id="farr" width="1080" height="1920" viewBox="0 0 1080 1920">
        <path id="arA" class="ar" d="{ARA}" stroke-dasharray="{LAR} {LAR + 40}" stroke-dashoffset="{LAR}"/>
        <path id="arB" class="ar" d="{ARB}" stroke-dasharray="{LBR} {LBR + 40}" stroke-dashoffset="{LBR}"/>
        <polygon id="ahA" class="ah" points="{AHA}"/>
        <polygon id="ahB" class="ah" points="{AHB}"/>
      </svg>
      <div id="fbox"><div class="bl">你的企业</div><div class="chip" id="chA">我们公司</div><div class="chip" id="chB">孵化的选手</div>
        <div id="fgo" class="serif">一起开发</div></div>
      {sparkles('sf', [(880, 1120, 40), (470, 1250, 28)])}
    </div>
    <!-- F3 两层工具 -->
    <div class="ex" id="ex3">
      <div class="ex-label" id="ex3l">因为我们觉得</div>
      <div class="ex-title serif" id="ex3t">给员工培训——</div>
      <div class="tier" id="tHi"><span class="tn serif">非常厉害的工具</span><span class="vd no" id="vHi"><i></i>做不出</span></div>
      <div class="tier" id="tLo"><span class="tn serif">工具</span><span class="vd ok" id="vLo"><i></i>做得出</span></div>
      <i id="tBox"></i>
      <div id="gk">难度较高的订单</div>
      <div id="gv" class="serif">交给我们</div>
    </div>
  </div>
  <div id="paper"><div class="rule"></div></div>

  <div id="camWrap"><div id="cam">
    <video id="a-roll" class="clip" src="{AROLL}" playsinline data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true"></video>
  </div></div>
  <div id="dim"></div><div id="shade"></div>

  <!-- A 开头问题卡 -->
  <div class="ov card" id="m0"><div class="kicker">一个问题</div>
    <div class="ql serif">怎么样才能让员工</div>
    <div class="qslot"><div class="ql serif" id="q2a">去<span class="mkw">拥抱 AI<i class="mk" id="q2amk"></i></span>？</div>
      <div class="ql serif" id="q2b">用 AI <span class="mkw">开发<i class="mk" id="q2bmk"></i></span>公司的工具？</div></div></div>
  <div class="ov tag yel" id="atag">非常好的培训方式</div>
  {sparkles('sa', [(1000, 350, 34), (930, 456, 24)])}
  <div class="ov" id="idn"><div class="nm serif">你的名字</div><div class="rule" id="idrule"></div><div class="ro">你的身份</div></div>
  <!-- D 两天课讲的是 -->
  <div class="ov dtitle" id="d1t"><div class="kicker">两天课</div><div class="headline serif">讲的是——</div></div>
  <div class="ov rcol" id="d1c">
    <div class="qc" id="r1"><span class="n">01</span>行业通识</div>
    <div class="qc" id="r2"><span class="n">02</span>AI 发展了<br>哪些步骤</div>
    <div class="qc" id="r3"><span class="n">03</span>AI 发展到了<br>什么程度</div>
  </div>
  <!-- G 积极性 -->
  <div class="ov" id="g1"><div class="kicker">但是</div><div class="gt serif">员工的积极性</div><div class="gtrk"><i id="g1bar"></i></div></div>
  <div class="ov tag red" id="g1tag">调动不起来</div>
  <!-- B 培训赛 -->
  <div class="ov" id="bk">我们推出了</div>
  <div class="ov serif" id="bw"><span class="mkw">培训赛<i class="mk" id="bwmk"></i></span></div>
  {sparkles('sb', [(860, 700, 46), (190, 900, 30)])}
  <div class="ov" id="brow"><span class="pl" id="bt1">培训</span><span id="bplus">＋</span><span class="pl hot" id="bt2">比赛</span></div>
  <!-- 照片页：获奖合影，圈出一等奖、二等奖 -->
  <div id="pile"><div class="pp" id="pp0" style="left:50px;top:150px;width:980px;transform:rotate(-1.5deg)"><div class="pim"><div id="zm"><img src="p_award.jpg" alt=""><i class="hlbox" id="hl1" style="{box(HL1)}"></i><i class="hlbox" id="hl2" style="{box(HL2)}"></i></div></div><div class="cap"><i></i>AI 入企黑客松 · 获奖选手</div></div></div>
  <div class="ov tag red" id="pcTag">实拍</div>
  <div class="ov serif" id="pt1">而且这个比赛</div>
  <div class="ov serif" id="pt2"><span class="mkw">有奖金<i class="mk" id="ptmk"></i></span></div>
  <div class="ov serif" id="pt3">从培训收费里</div>
  <div class="ov serif" id="pt4">拿出一部分</div>
  <!-- 全屏 + 头顶卡：三个「最」 -->
  <div class="ov card" id="h1"><div class="kicker">一起开发</div><div class="headline serif">你企业当中——</div>
    <div class="prow"><div class="pv hot" id="hp1">最重复</div><div class="pv hot" id="hp2">最耗时</div><div class="pv hot" id="hp3">最容易出错</div></div></div>
  <!-- E1 一份培训的钱 -->
  <div class="ov card board" id="e1"><div class="kicker">你可以理解成</div>
    <div class="headline serif">用<span class="mkw">一份培训的钱<i class="mk" id="e1mk"></i></span></div>
    <div class="eln" id="e1a"><span class="n">①</span>帮企业开发了工具</div>
    <div class="eln" id="e1b"><span class="n">②</span>让员工会用 AI</div>
    <div class="serif" id="e1v"><span class="mkw">非常值得<i class="mk" id="e1vmk"></i></span></div>
    {sparkles('se', [(820, 150, 40), (650, 120, 26)])}</div>
  <!-- B2 不靠它赚钱 -->
  <div class="ov" id="bk2">培训赛</div>
  <div class="ov serif" id="bw2">不靠它<span class="mkw">赚钱<i class="mk" id="bw2mk"></i></span></div>
  <!-- F3 的黄色标签（在小窗右边，要压在窗口上面）-->
  <div class="ov tag yel" id="profit">利润主要从这里来</div>
  {sparkles('sp', [(840, 1150, 36), (870, 1250, 24)])}
  <div id="wdim"></div>
  <div class="ov" id="bstep"><span class="k">走向智能组织的</span><span class="serif" id="bstepW"><span class="mkw">第一步<i class="mk" id="bstepmk"></i></span></span></div>
  {sparkles('sh', [(790, 430, 44), (300, 640, 30), (760, 700, 26)])}
  <!-- E2 台阶：传统组织 → 智能组织 -->
  <div class="ov card board" id="e2"><div class="kicker">这种培训赛的形式</div>
    <div id="stairs">
      <div class="org" id="orgA"><i></i>传统组织</div>
      <div class="st" id="st1"><span>培训赛</span></div><div class="st" id="st2"></div><div class="st" id="st3"></div>
      <div class="org serif" id="orgB">智能组织</div>
      <div id="first"><span class="mkw">第一步<i class="mk" id="firstmk"></i></span></div>
      <div class="ov tag red" id="lowTag">成本很低</div>
      {sparkles('sg', [(330, 120, 36), (196, 92, 24), (300, 196, 22)])}
    </div></div>

  <div id="subs">{SUBS}</div>
  <audio id="sfx" src="sfx.wav" data-start="0" data-duration="{DUR}" data-volume="1"></audio>
</div>
"""

JS = r"""
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const SP = __SPEED__;
const CUT = (k) => SP * (k - 0.5) / 30;      // 加速后原片第 k 帧是剪口：换成原速时间，落在第 k-1 和 k 帧中间
// 全屏时的缩放：默认以画面底边为中心（ox, 1920），放大时脸往上走，嘴不会进字幕
function S(s, ox, oy) { if (ox === undefined) ox = 470; if (oy === undefined) oy = 1920; return { x: ox * (1 - s), y: oy * (1 - s), scale: s }; }
gsap.set("#cam", Object.assign({ transformOrigin: "0 0" }, S(1.08, 300)));
// 画布上的窗口（x, y, 宽, 高, 圆角）和它显示原片的哪一块（sx, sy, 宽 sw；推近时朝 fx, fy 收）。近景：窗口都要露出头顶到肩膀
const R = { pip: { x: 60, y: 900, w: 320, h: 520, r: 24 }, photo: { x: 60, y: 960, w: 250, h: 440, r: 22 },
            left: { x: 40, y: 330, w: 560, h: 1060, r: 28 }, top: { x: 230, y: 80, w: 620, h: 930, r: 28 } };
R.pipB = R.pip; R.topB = R.top;
const G = { pip: { sx: 0, sy: 150, sw: 1080, fx: 480, fy: 950 }, pipB: { sx: 0, sy: 100, sw: 1080, fx: 520, fy: 900 },
            photo: { sx: 0, sy: 19, sw: 1080, fx: 480, fy: 950 }, left: { sx: 0, sy: 0, sw: 1014, fx: 480, fy: 950 },
            top: { sx: 0, sy: 230, sw: 1080, fx: 560, fy: 950 }, topB: { sx: 0, sy: 130, sw: 1080, fx: 560, fy: 900 } };
function reg(name, k) { k = k || 1; const r = R[name], g = G[name]; const sw = g.sw / k, sx = g.fx - (g.fx - g.sx) / k, sy = g.fy - (g.fy - g.sy) / k; const s = r.w / sw; return { x: -sx * s, y: -sy * s, scale: s }; }
function win(t, name, d) { d = d || 0.6; const r = R[name];
  tl.to("#camWrap", { x: r.x, y: r.y, width: r.w, height: r.h, borderRadius: r.r, duration: d, ease: "power3.inOut" }, t);
  tl.to("#cam", Object.assign(reg(name, 1), { duration: d, ease: "power3.inOut" }), t); }
function winDrift(t0, t1, name, k) { tl.to("#cam", Object.assign(reg(name, k), { duration: t1 - t0, ease: "none" }), t0); }
function winPunch(t, name, k) { tl.to("#cam", Object.assign(reg(name, k), { duration: 0.22, ease: "power3.out" }), t); }
function full(t, s, ox, oy, d) { d = d || 0.6; tl.to("#camWrap", { x: 0, y: 0, width: 1080, height: 1920, borderRadius: 0, duration: d, ease: "power3.inOut" }, t);
  tl.to("#cam", Object.assign(S(s, ox, oy), { duration: d, ease: "power3.inOut" }), t); }
function jump(t, s, ox, oy) { tl.set("#cam", S(s, ox, oy), t); }
function drift(t0, t1, s, ox, oy) { tl.to("#cam", Object.assign(S(s, ox, oy), { duration: t1 - t0, ease: "none" }), t0); }
function punch(t, s, ox, oy) { tl.to("#cam", Object.assign(S(s, ox, oy), { duration: 0.22, ease: "power3.out" }), t); }
function show(sel, t, d) { tl.to(sel, { autoAlpha: 1, duration: d || 0.4 }, t); }
function hide(sel, t, d) { tl.to(sel, { autoAlpha: 0, duration: d || 0.35 }, t); }
function inn(sel, t, d) { tl.fromTo(sel, { autoAlpha: 0, y: 36 }, { autoAlpha: 1, y: 0, duration: d || 0.55, ease: "power3.out" }, t); }
function fade(sel, t, d) { tl.fromTo(sel, { autoAlpha: 0 }, { autoAlpha: 1, duration: d || 0.4, ease: "power1.out" }, t); }
function out(sel, t, d) { tl.to(sel, { autoAlpha: 0, y: -18, duration: d || 0.32, ease: "power2.in" }, t); }
function pop(sel, t) { tl.fromTo(sel, { autoAlpha: 0, scale: 0.55 }, { autoAlpha: 1, scale: 1, duration: 0.42, ease: "back.out(2.2)" }, t); }
function slam(sel, t) { tl.fromTo(sel, { autoAlpha: 0, scale: 1.9 }, { autoAlpha: 1, scale: 1, duration: 0.26, ease: "power4.in" }, t); }
function mark(sel, t) { tl.fromTo(sel, { scaleX: 0 }, { scaleX: 1, duration: 0.42, ease: "power2.out" }, t); }
function grow(sel, t, d, axis) { const a = {}, b = { duration: d || 0.45, ease: "power2.out" }; a[axis] = 0; b[axis] = 1; tl.fromTo(sel, a, b, t); }
function draw(sel, t, d, L) { tl.fromTo(sel, { strokeDashoffset: L }, { strokeDashoffset: 0, duration: d, ease: "power1.inOut" }, t); }
function wipe(sel, t, d) { tl.fromTo(sel, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: d || 0.45, ease: "power2.out" }, t); }
function twinkle(prefix, n, t) { for (let i = 0; i < n; i++) { const tt = t + i * 0.12; tl.fromTo("#" + prefix + i, { autoAlpha: 0, scale: 0.2, rotation: -40 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 0.35, ease: "back.out(3)" }, tt); tl.to("#" + prefix + i, { autoAlpha: 0, scale: 0.3, duration: 0.4 }, tt + 0.6); } }
function slideIn(sel, t) { tl.fromTo(sel, { autoAlpha: 0, x: 60 }, { autoAlpha: 1, x: 0, duration: 0.45, ease: "power3.out" }, t); }
function slideL(sel, t) { tl.fromTo(sel, { autoAlpha: 0, x: -80 }, { autoAlpha: 1, x: 0, duration: 0.5, ease: "power3.out" }, t); }

// ---------- A 0–8.53 全屏 + 顶部问题卡；开头 6 个剪口用景别跳切（远、近交替）----------
const TT = 1.18, WW = 1.03;   // 近、远两档；以底边为中心放大，嘴不进字幕
drift(0, CUT(55), 1.1, 300);                                               // 第一帧他在侧头，先给远一点的景别；开头 0.6 秒嘴偏低，放大 1.08 让嘴离开字幕
jump(CUT(55), TT); drift(CUT(55), CUT(115), 1.2);
jump(CUT(115), WW); drift(CUT(115), CUT(127), 1.04);
jump(CUT(127), TT); drift(CUT(127), CUT(155), 1.195);
jump(CUT(155), WW); drift(CUT(155), CUT(173), 1.04);
jump(CUT(173), TT); drift(CUT(173), CUT(200), 1.19);
jump(CUT(200), WW); drift(CUT(200), 8.27, 1.05);
inn("#m0", 0.15); mark("#q2amk", 1.75);                                  // 拥抱AI
tl.to("#q2a", { autoAlpha: 0, y: -26, duration: 0.25, ease: "power2.in" }, 3.42);
tl.fromTo("#q2b", { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power3.out" }, 3.6);   // 去开发你们公司对应的工具
mark("#q2bmk", 3.95);
pop("#atag", 7.3); twinkle("sa", 2, 7.55);                                // 非常好的培训方式
fade("#idn", 0.5, 0.5); tl.fromTo("#idrule", { width: 0 }, { width: 200, duration: 0.6, ease: "power2.out" }, 0.85);
tl.to("#idn", { autoAlpha: 0, x: -30, duration: 0.4, ease: "power2.in" }, 3.9);
out("#m0", 8.12); out("#atag", 8.12);
// ---------- F1 8.53–15.2 深色 + 左下小窗：讲两天课就结束了（剪口 8.53 在窗口滑动中间，9.67 推近）----------
win(8.27, "pip"); show("#exp", 8.27, 0.4); tl.set("#ex1", { autoAlpha: 1 }, 8.35);
fade("#ex1l", 8.6, 0.4);
grow("#tlA", 8.85, 0.55, "scaleX"); grow("#tlB", 9.2, 0.35, "scaleX"); fade("#slot1", 9.0, 0.35); fade("#slot2", 9.12, 0.35);   // 先出空的时间线
pop("#ex1p1", 9.28); winPunch(CUT(264), "pip", 1.05);                     // 传统做企业内训的
pop("#ex1p2", 11.76);                                                      // 已经在做AI内训的
inn("#ex1t", 12.55);                                                       // 到你的公司去讲两天课
pop("#day1", 13.62); pop("#day2", 13.82);
tl.to("#tlB", { rotation: 14, y: 46, autoAlpha: 0.12, duration: 0.4, ease: "power2.in" }, 14.42);   // 就结束了：线断掉
slam("#endTag", 14.5);
hide("#ex1", 15.1, 0.3);
// ---------- D 15.2–21.36 左人右字：讲的三条（剪口 21.36 在下一次换版式中间）----------
win(15.12, "left"); show("#paper", 15.12, 0.35); hide("#exp", 15.4, 0.3);
inn("#d1t", 15.3); tl.set("#d1c", { autoAlpha: 1 }, 15.3);
slideIn("#r1", 15.7); winPunch(15.72, "left", 1.04);                      // 行业的通识
slideIn("#r2", 16.7); winPunch(16.72, "left", 1.08);                      // AI到现在发展了哪些步骤
slideIn("#r3", 19.3); winPunch(19.32, "left", 1.12);                      // AI到现在发展到了什么程度
out("#d1t", 20.95); out("#d1c", 20.95);
// ---------- G 21.36–25.65 全屏 + 左上小卡：积极性调动不起来 ----------
full(21.11, 1.02); hide("#paper", 21.3, 0.4);
drift(21.75, 25.4, 1.06);
slideL("#g1", 23.1);                                                       // 把你企业的员工的积极性
tl.fromTo("#g1bar", { scaleX: 0 }, { scaleX: 0.42, duration: 0.6, ease: "power2.out" }, 23.85);
tl.to("#g1bar", { scaleX: 0.06, backgroundColor: "#D8432E", duration: 0.45, ease: "power2.in" }, 24.55);
pop("#g1tag", 24.85);                                                      // 调动起来
// ---------- B 25.65–30.49 居中金句：培训赛（喝水的剪口 25.65 落在压暗推近上）----------
show("#dim", 25.15, 0.35); show("#shade", 24.95, 0.4); hide("#shade", 25.72, 0.35);   // 25.0～25.65 他把杯子举到嘴边（粗剪里有，后面是喝水的剪口）：左下角压暗 punch(CUT(700), 1.14, 480, 1000); drift(25.9, 30.2, 1.18, 480, 1000);
hide("#g1", 25.6, 0.3); hide("#g1tag", 25.62, 0.3);
fade("#bk", 26.5, 0.35);                                                   // 推出了
slam("#bw", 27.0); mark("#bwmk", 27.35); twinkle("sb", 2, 27.4);          // 一个培训赛的形式
tl.set("#brow", { autoAlpha: 1 }, 28.5);
pop("#bt1", 28.6); pop("#bplus", 29.3); pop("#bt2", 29.66);               // 在培训的基础上 ＋ 加一个比赛
// ---------- 照片页 30.49–37.9 获奖合影：有奖金，从培训收费里拿出一部分（剪口 30.49 在换版式中间，36.83 推近）----------
win(30.24, "photo"); show("#paper", 30.24, 0.35);
hide("#dim", 30.24, 0.3); hide("#bk", 30.24, 0.25); hide("#bw", 30.24, 0.25); hide("#brow", 30.24, 0.25);
tl.fromTo("#pp0", { autoAlpha: 0, x: 190, y: -170, rotation: 9.5, scale: 1.14 }, { autoAlpha: 1, x: 0, y: 0, rotation: -1.5, scale: 1, duration: 0.5, ease: "power3.out" }, 30.5);
pop("#pcTag", 31.1); inn("#pt1", 31.0, 0.45);                             // 而且这个比赛
winDrift(31.0, 36.6, "photo", 1.03);
slam("#pt2", 32.3); mark("#ptmk", 32.65);                                 // 是有奖金的
out("#pt1", 33.45); out("#pt2", 33.45);
inn("#pt3", 33.72, 0.45);                                                  // 从我们培训的收费里面
inn("#pt4", 35.6, 0.45);                                                   // 去拿出一部分
wipe("#hl1", 36.66, 0.4); wipe("#hl2", 36.84, 0.4);                        // 作为一二等奖的奖金
tl.to("#zm", { scale: 1.5, duration: 1.15, ease: "power2.inOut" }, 36.72);
winPunch(CUT(1005), "photo", 1.08);
hide("#pile", 37.82, 0.25); hide("#pcTag", 37.82, 0.25); out("#pt3", 37.8); out("#pt4", 37.8);
// ---------- F2 37.9–45.2 外部的 FDE 进到你的企业 ----------
win(37.75, "pip"); show("#exp", 37.75, 0.4); hide("#paper", 38.0, 0.3); tl.set("#ex2", { autoAlpha: 1 }, 37.8);
fade("#ex2l", 38.0, 0.35); inn("#ex2t", 38.6);                            // 并且我们还会拉入外部的FDE
pop("#fa", 40.34);                                                         // 包括我们公司也好
pop("#fb", 41.5); winPunch(41.5, "pip", 1.04);                            // 我们团队孵化的选手也好
fade("#fbox", 43.55, 0.3);                                                 // 让他们进到你的企业里面
draw("#arA", 43.6, 0.45, __LAR__); draw("#arB", 43.66, 0.45, __LBR__); fade("#ahA", 44.0, 0.2); fade("#ahB", 44.06, 0.2);
tl.fromTo("#chA", { autoAlpha: 0, x: -309, y: -518, scale: 1.25 }, { autoAlpha: 1, x: 0, y: 0, scale: 1, duration: 0.6, ease: "power3.inOut" }, 43.85);
tl.fromTo("#chB", { autoAlpha: 0, x: -63, y: -518, scale: 1.25 }, { autoAlpha: 1, x: 0, y: 0, scale: 1, duration: 0.6, ease: "power3.inOut" }, 43.95);
tl.to("#fa", { autoAlpha: 0.4, duration: 0.3 }, 44.0); tl.to("#fb", { autoAlpha: 0.4, duration: 0.3 }, 44.1);
slam("#fgo", 44.62); twinkle("sf", 2, 44.85); winPunch(44.62, "pip", 1.0); // 一起去开发
hide("#ex2", 45.05, 0.3);
// ---------- 全屏 45.2–50.12 头顶卡：最重复、最耗时、最容易出错（剪口 50.12 在换版式中间）。他左手拿着杯子在画面左边晃，以右下角为中心放大，把手推出去 ----------
full(45.0, 1.12, 1080); hide("#exp", 45.3, 0.35);
inn("#h1", 45.35);                                                         // 你企业当中
pop("#hp1", 46.24); punch(46.24, 1.16, 1080);                              // 最重复
pop("#hp2", 47.0); punch(47.0, 1.19, 1080);                                // 最耗时
pop("#hp3", 48.36); punch(48.36, 1.22, 1080);                              // 最容易出错
out("#h1", 49.62);
// ---------- E1 50.12–58.5 上人下字：一份培训的钱，两件事（剪口 56.60 推近）----------
win(49.87, "top"); show("#paper", 49.87, 0.35);
inn("#e1", 50.2); mark("#e1mk", 51.85);                                   // 用一个培训的钱
slideIn("#e1a", 52.38);                                                    // 一边帮你企业开发了工具
slideIn("#e1b", 54.02);                                                    // 一边又让你的员工会用AI
winDrift(50.5, 56.5, "top", 1.03); winPunch(CUT(1544), "top", 1.08);
slam("#e1v", 57.45); mark("#e1vmk", 57.75); twinkle("se", 2, 57.8);      // 非常值得
out("#e1", 58.45);
// ---------- B2 58.5–62.35 居中金句：不靠它赚钱 ----------
full(58.3, 1.04, 480, 1000); show("#dim", 58.45, 0.35); hide("#paper", 58.7, 0.3);
drift(58.95, 62.2, 1.12, 480, 1000);
fade("#bk2", 58.7, 0.35);
slam("#bw2", 59.95);                                                       // 不打算靠这种培训赛的形式
mark("#bw2mk", 62.0);                                                      // 去赚钱
// ---------- F3 62.35–72.14 两层工具：做得出 / 做不出，难的交给我们（剪口 63.82 66.24 67.45 68.37 推近）----------
win(62.2, "pipB"); show("#exp", 62.2, 0.4); hide("#dim", 62.2, 0.3); hide("#bk2", 62.2, 0.25); hide("#bw2", 62.2, 0.25);
tl.set("#ex3", { autoAlpha: 1 }, 62.3);
fade("#ex3l", 62.45, 0.35); inn("#ex3t", 63.3);                           // 因为我们觉得，给你的员工培训
winPunch(CUT(1741), "pipB", 1.05);
inn("#tLo", 64.7);                                                         // 你是可以做出工具
inn("#tHi", 65.66);                                                        // 但是做不出来非常厉害的工具
winPunch(CUT(1807), "pipB", 1.0);
winPunch(CUT(1840), "pipB", 1.06);
wipe("#tBox", 68.15, 0.45); fade("#gk", 68.25, 0.35);                     // 那有一些难度较高的订单
winPunch(CUT(1865), "pipB", 1.0);
slam("#gv", 69.45);                                                        // 你可以交给我们
pop("#profit", 70.5); twinkle("sp", 2, 70.75);                            // 我们的利润主要从这里来
winDrift(70.0, 71.8, "pipB", 1.04);
hide("#profit", 71.85, 0.3);
// ---------- E2 72.14–81.18 台阶：传统组织 → 智能组织，第一步（剪口 72.14 换版式，73.50 75.04 76.58 推近），说完定格 ----------
win(71.89, "topB"); show("#paper", 71.89, 0.35); hide("#exp", 72.1, 0.3);
inn("#e2", 72.2);
grow("#st1", 72.45, 0.4, "scaleY"); grow("#st2", 72.55, 0.4, "scaleY"); grow("#st3", 72.65, 0.4, "scaleY");
tl.to("#st1", { backgroundColor: "#FFD23F", duration: 0.25 }, 72.75); fade("#st1 span", 72.8, 0.3);   // 这种培训赛的形式
winPunch(CUT(2005), "topB", 1.05);
winPunch(CUT(2047), "topB", 1.0);
pop("#lowTag", 75.6);                                                      // 用一个非常低的成本
winPunch(CUT(2089), "topB", 1.06);
fade("#orgA", 77.05, 0.35);                                                // 从传统组织
pop("#orgB", 78.05);                                                       // 走向智能组织
// 78.2～79.15 他把杯子举到嘴边、手挡住了嘴：上方窗压暗，大字「第一步」；定格（79.46 起，杯子已放下）时亮回来
show("#wdim", 78.08, 0.3); fade("#bstep", 78.15, 0.3);                    // 走向智能组织的（手 78.2 左右开始抬上来）
slam("#bstepW", 78.85); mark("#bstepmk", 79.12); twinkle("sh", 3, 79.0); // 第一步
tl.to("#st1", { boxShadow: "0 0 0 6px rgba(255,210,63,.35), 0 0 42px rgba(255,210,63,.85)", duration: 0.4 }, 78.9);
hide("#wdim", 79.7, 0.35); hide("#bstep", 79.7, 0.3);
pop("#first", 79.85); mark("#firstmk", 80.1); twinkle("sg", 3, 80.0);    // 定格：卡片里标出「第一步」
winDrift(79.4, 81.1, "topB", 1.09);
tl.to("#e2", { scale: 1.035, duration: 0.6, ease: "power2.out" }, 80.0);  // 说完了，定格那一秒把注意力引到卡片
// ---------- 字幕 ----------
const CUES = __CUES__;
CUES.forEach(function (c, i) { if (i > 0) tl.set("#c" + i, { autoAlpha: 1 }, c[0]); tl.set("#c" + i, { autoAlpha: 0 }, c[1] - 0.001); });
tl.set({}, {}, __DUR0__);
// 整体 1.1 倍速：把按原速写的时间轴套进外层时间轴，timeScale 加快
tl.timeScale(SP); tl.paused(false);
const main = gsap.timeline({ paused: true });
main.add(tl, 0);
window.__timelines["main"] = main;
""".replace("__CUES__", json.dumps([[a, b] for a, b, _ in CUES])).replace("__DUR0__", str(DUR0)).replace("__SPEED__", str(SPEED)) \
   .replace("__LAR__", str(LAR)).replace("__LBR__", str(LBR))

HTML = f"""<!doctype html>
<html lang="zh-CN" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
{BODY}
<script>{JS}</script>
</body>
</html>
"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(HTML)
ids = re.findall(r'id="([^"]+)"', HTML); dup = {i for i in ids if ids.count(i) > 1}
assert not dup, f"重复的 id：{dup}"
bad = [i for i in ids if re.fullmatch(r"c\d+", i) and not SUBS.count(f'id="{i}"')]
assert not bad, f"和字幕撞的 id：{bad}"
# JS 里用到的 #id 都要在页面里
used = {u for u in re.findall(r'"#([A-Za-z][\w-]*)', JS) if u != "c" and not re.fullmatch(r"[0-9A-Fa-f]{6}", u)}   # 去掉颜色值
missing = sorted(u for u in used if u not in ids)
assert not missing, f"JS 用到但页面里没有的 id：{missing}"

# ---------------- 音效：默认 6 个实录音效（B 组），时间写原速，音效轨.py 除以倍速 ----------------
EVENTS = {
    "嗖": [8.27, 15.12, 21.11, 30.24, 37.75, 45.0, 49.87, 58.3, 62.2, 71.89],                     # 换版式（窗口开始滑）
    "啵": [0.15, 7.3, 9.28, 11.76, 13.62, 23.1, 24.85, 28.6, 29.66, 31.1, 40.34, 41.5, 43.55,
           46.24, 47.0, 48.36, 64.7, 65.66, 70.5, 75.6, 78.05],                                     # 卡片、标签弹出
    "纸": [30.6],                                                                                 # 照片落下
    "哒": [1.75, 3.95, 15.7, 16.7, 19.3, 36.66, 52.38, 54.02, 68.15, 72.75, 77.05],               # 划线、列表、圈奖牌
    "咚": [14.5, 27.0, 32.3, 57.45, 59.95, 69.45, 78.85],                                                 # 大字砸下
    "叮": [7.55, 44.85, 79.85],                                                                    # 闪光
}
json.dump(EVENTS, open(os.path.join(HERE, "事件.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, os.path.join(SHARED, "音效轨.py"), os.path.join(HERE, "事件.json"), str(DUR),
                "-o", os.path.join(HERE, "sfx.wav"), "--倍速", str(SPEED)], check=True)
print("v1 写好了", len(HTML), "字节；字幕", len(CUES), "条；时间轴原速", DUR0, "秒 → 成片", DUR, "秒")
