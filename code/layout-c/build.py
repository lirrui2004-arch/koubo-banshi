#!/usr/bin/env python3
"""一整条竖屏口播片（107.5 秒），C 上字下人在 0:27 和 1:34；其余也是 A～G 轮着来，是比较早的一版写法。
用法：先在 code/ 里跑一次 python3 占位素材.py，再 python3 build.py，会生成 index.html 和 sfx.wav，用 HyperFrames 渲染成片。
换成自己的片子：把 aroll.mp4、salon.mp4、三张照片换掉，再改字幕、文字和时间。"""
import ast, json, math, os, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = HERE
DUR = 107.5
FX, FY = 500, 980

# 字幕：起、止、文字、标黄的词
CUES = [
 (0.00, 2.08, "如果你的企业正在想AI化转型", ["AI化转型"]),
 (2.08, 3.18, "但是不知道从何下手", ["从何下手"]),
 (3.18, 4.60, "又觉得请FDE开发太贵", ["太贵"]),
 (4.60, 6.68, "那你可以看一下培训赛", ["培训赛"]),
 (6.68, 7.58, "传统我们做AI", []),
 (7.58, 9.28, "大家都可能理解的是一把手工程", ["一把手工程"]),
 (9.28, 10.82, "必须要一把手强力推进", ["强力推进"]),
 (10.82, 13.12, "就会发现员工有非常强的抵触感", ["抵触感"]),
 (13.12, 15.00, "老板今天让我把这个数据交给他", []),
 (15.00, 15.94, "我为什么交给他", []),
 (15.94, 17.42, "交给他可以提升我的工作效率吗", ["工作效率"]),
 (17.42, 18.62, "可以为我省时间吗", ["省时间"]),
 (18.62, 19.84, "可以给我涨工资吗", ["涨工资"]),
 (19.84, 20.42, "都不会", ["都不会"]),
 (20.42, 22.16, "所以员工天然的就会抵触", ["抵触"]),
 (22.16, 23.36, "配合FDE去开发", []),
 (23.36, 25.86, "我们公司就提出一个非常创新型的", []),
 (25.86, 26.96, "叫培训赛", ["培训赛"]),
 (26.96, 29.38, "可以理解成把你公司的一部分人", []),
 (29.38, 31.22, "和我们专业的FDE的一部分人", ["FDE"]),
 (31.22, 32.22, "进行一起开发", ["一起开发"]),
 (32.22, 33.70, "有人就问了", []),
 (33.70, 35.16, "我的员工也不会开发", ["不会开发"]),
 (35.16, 36.92, "我为什么要让员工开发", []),
 (36.92, 40.06, "因为当员工真正为自己开发的时候", ["为自己开发"]),
 (40.06, 41.54, "他就不会那么抵触", ["不会那么抵触"]),
 (41.54, 43.18, "这个工具是为他自己用的", []),
 (43.18, 44.72, "今天他学会了开发一个工具", []),
 (44.72, 45.90, "他能把他原先一天的工作", ["一天"]),
 (45.90, 47.40, "缩减成半天", ["半天"]),
 (47.40, 49.82, "怎么让员工学会AI开发", ["AI开发"]),
 (49.82, 52.40, "我们会配备专门的讲师", ["专门的讲师"]),
 (52.40, 53.40, "去教大家", []),
 (53.40, 54.78, "教你的企业内的员工", []),
 (54.78, 55.74, "到底怎么去使用AI", []),
 (55.74, 57.04, "先教一天", ["一天"]),
 (57.04, 58.00, "教完一天之后", []),
 (58.00, 59.42, "员工就具备一个基础的开发能力了", ["基础的开发能力"]),
 (59.42, 60.58, "和外部我们团队", []),
 (60.58, 62.06, "中源黑客松孵化的选手", ["中源黑客松"]),
 (62.06, 62.98, "一起进行一个组队", []),
 (62.98, 65.06, "最后交出一个真实的优秀的作品", ["真实的优秀的作品"]),
 (65.06, 66.78, "那这些优秀的作品从哪里来", []),
 (66.78, 67.92, "就是从你企业里面来", ["你企业里面"]),
 (67.92, 68.84, "哪里最耗时", ["最耗时"]),
 (68.84, 69.48, "哪里最重复", ["最重复"]),
 (69.48, 70.28, "哪里最容易出错", ["最容易出错"]),
 (70.28, 71.80, "直接作为一个赛题", ["赛题"]),
 (71.80, 72.76, "由你的员工", []),
 (72.76, 74.08, "跟外部开发者一起去解决", []),
 (74.08, 75.40, "而且还有人担心", []),
 (75.40, 76.54, "员工不想参加怎么办", ["不想参加"]),
 (76.54, 77.56, "我们有奖金", ["奖金"]),
 (77.56, 80.30, "我们把整场培训赛收到的大部分费用", ["大部分费用"]),
 (80.30, 82.26, "都用于奖金支出", ["奖金支出"]),
 (82.26, 83.10, "所以你可以理解成", []),
 (83.10, 84.30, "你用了一个非常低的成本", ["非常低的成本"]),
 (84.30, 86.22, "让你得到了一个会用AI的员工", ["会用AI的员工"]),
 (86.22, 87.36, "一批能用的工具", ["能用的工具"]),
 (87.36, 89.16, "以及对AI组织架构的理解", ["AI组织架构"]),
 (89.16, 90.52, "我们想得到的是什么", []),
 (90.52, 92.76, "我们办这个比赛得到的目的是什么呢", []),
 (92.76, 93.52, "无利不起早", ["无利不起早"]),
 (93.52, 94.36, "大家都是商人", []),
 (94.36, 96.18, "我们只希望你在企业", []),
 (96.18, 97.44, "员工自己开发的时候", []),
 (97.44, 98.32, "有一些难题", ["难题"]),
 (98.32, 99.12, "你可以找到我们", []),
 (99.12, 101.50, "由我们团队的FDE去给你开发", ["FDE"]),
 (101.50, 102.92, "我们赚的是这一部分钱", ["这一部分钱"]),
 (102.92, 103.90, "如果你在郑州", ["郑州"]),
 (103.90, 105.02, "不知道怎么迈出", []),
 (105.02, 106.44, "企业AI化转型的第一步", ["第一步"]),
 (106.44, 107.50, "可以私信我聊聊看", ["私信我"]),
]
GRAIN = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E"
         "%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E"
         "%3CfeColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .07 0'/%3E%3C/filter%3E"
         "%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\")")

def hl(text, words):
    for w in words:
        text = text.replace(w, f'<span class="hl">{w}</span>', 1)
    return text

# E1 (一把手工程) arrows, same as v1
EMPX = [170, 355, 540, 725, 910]; EMPY = 830
arrows = []
for i, ex in enumerate(EMPX):
    sx, sy = 540, 680; tx, ty = ex, EMPY - 50
    L = math.hypot(tx - sx, ty - sy); ang = math.degrees(math.atan2(ty - sy, tx - sx))
    arrows.append(f'<div class="arr" id="arr{i}" style="left:{sx}px;top:{sy}px;width:{L:.1f}px;transform:rotate({ang:.2f}deg)"><i></i></div>')
emps = "".join(f'<div class="emp" id="emp{i}" style="left:{x - 44}px;top:{EMPY - 44}px"><div class="person"><i class="h"></i><i class="b"></i></div><div class="no" id="no{i}">抵触</div></div>' for i, x in enumerate(EMPX))
def dots(n, cls): return "".join(f'<i class="{cls}"></i>' for _ in range(n))
def sparkles(prefix, pts): return "".join(f'<i class="spk" id="{prefix}{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"></i>' for i, (x, y, s) in enumerate(pts))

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
.mono { font-family:Menlo,monospace; }
.y { color:var(--y); }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; }
#exp { position:absolute; inset:0; z-index:1; background:radial-gradient(120% 80% at 50% 30%, #18233A 0%, var(--navy) 62%, #070B12 100%); opacity:0; visibility:hidden; }
#exp .gridbg { position:absolute; inset:0; background-image:linear-gradient(rgba(245,239,227,.05) 1px, transparent 1px), linear-gradient(90deg, rgba(245,239,227,.05) 1px, transparent 1px); background-size:60px 60px; }
#paper { position:absolute; inset:0; z-index:1; background:GRAIN, var(--paper); opacity:0; visibility:hidden; }
#paper .rule { position:absolute; left:60px; right:60px; top:118px; height:2px; background:rgba(27,26,24,.18); }
.ex { position:absolute; inset:0; opacity:0; visibility:hidden; }
.ex-label { position:absolute; left:80px; top:170px; font-size:24px; letter-spacing:.32em; color:var(--dim); }
.ex-title { position:absolute; left:80px; right:60px; top:214px; font-size:64px; line-height:1.18; color:var(--cream); }
#camWrap { position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:hidden; z-index:2; background:#000;
  box-shadow:0 0 0 6px var(--cream), 0 26px 60px rgba(0,0,0,.30); }
#cam { position:absolute; left:0; top:0; width:1080px; height:1920px; }
#cam video { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
#dim { position:absolute; inset:0; z-index:3; background:rgba(12,11,10,.55); backdrop-filter:blur(10px); -webkit-backdrop-filter:blur(10px); opacity:0; visibility:hidden; }
#mast { position:absolute; left:60px; top:52px; z-index:20; display:flex; align-items:center; gap:12px; background:rgba(20,19,17,.86); color:var(--cream); padding:10px 18px 10px 14px; border-radius:10px; font-size:24px; letter-spacing:.24em; }
#mast i { width:14px; height:14px; background:var(--y); border-radius:3px; }
.ov { position:absolute; z-index:5; opacity:0; visibility:hidden; }
.card { left:60px; right:60px; top:140px; padding:30px 40px 34px; color:var(--ink); border-radius:24px; background:GRAIN, var(--cream); box-shadow:0 22px 60px rgba(0,0,0,.26), 0 2px 0 rgba(255,255,255,.6) inset; }
.card.board { top:1060px; right:140px; }
.kicker { display:flex; align-items:center; gap:14px; font-size:28px; letter-spacing:.22em; color:var(--bronze); font-weight:600; }
.kicker::before { content:""; width:40px; height:7px; border-radius:4px; background:var(--y); }
.headline { font-size:74px; line-height:1.2; margin-top:16px; letter-spacing:.01em; }
.headline.sm { font-size:60px; }
.mkw { position:relative; display:inline-block; z-index:0; isolation:isolate; }
.mkw .mk { position:absolute; left:-4px; right:-4px; bottom:8px; height:30px; background:var(--y); z-index:-1; transform-origin:0 50%; transform:scaleX(0); border-radius:4px; }
.tag { position:absolute; padding:10px 22px; border-radius:10px; font-size:38px; font-weight:600; transform:rotate(-6deg); }
.tag.red { background:var(--red); color:#fff; }
.tag.ink { background:var(--ink); color:var(--y); }
.note { margin-top:14px; font-size:32px; color:#5C564C; letter-spacing:.04em; }
.boxes { left:0; right:0; top:690px; display:flex; flex-direction:column; align-items:center; }
.boxes .k2 { font-size:32px; letter-spacing:.3em; color:var(--ink); background:var(--y); padding:8px 20px; border-radius:8px; margin-bottom:26px; font-weight:600; }
.boxes .row { display:flex; gap:16px; }
.bx { width:200px; height:200px; display:flex; align-items:center; justify-content:center; font-family:"Songti SC",serif; font-weight:900; font-size:152px; color:#FFF8EA; background:rgba(22,21,19,.86); border:4px solid var(--y); border-radius:10px; box-shadow:0 18px 40px rgba(0,0,0,.35); opacity:0; visibility:hidden; }
.bx.s5 { width:176px; height:176px; font-size:130px; }
.spk { position:absolute; background:var(--y); clip-path:polygon(50% 0,61% 39%,100% 50%,61% 61%,50% 100%,39% 61%,0 50%,39% 39%); opacity:0; visibility:hidden; }
#idn { left:60px; top:1196px; padding:18px 26px 20px; border-radius:16px; background:GRAIN, var(--cream); color:var(--ink); box-shadow:0 16px 40px rgba(0,0,0,.25); }
#idn .nm { font-size:64px; line-height:1; }
#idn .rule { width:0; height:6px; background:var(--y); margin:12px 0 10px; border-radius:3px; }
#idn .ro { font-size:30px; letter-spacing:.12em; color:var(--bronze); font-weight:600; }
/* D mode: title on paper + right column */
.dtitle { left:60px; right:60px; top:150px; color:var(--ink); }
.dtitle .headline { font-size:62px; margin-top:12px; }
.rcol { left:632px; width:410px; top:390px; }
.qc { position:relative; margin-bottom:24px; padding:22px 26px; border-radius:18px; background:GRAIN, var(--cream); box-shadow:0 14px 34px rgba(0,0,0,.18); font-size:40px; line-height:1.3; color:var(--ink); opacity:0; visibility:hidden; }
.qc .n { display:block; font-family:Didot,serif; font-weight:700; font-size:30px; color:var(--bronze); margin-bottom:4px; }
.qc .xx { position:absolute; right:18px; top:50%; width:44px; height:44px; margin-top:-22px; opacity:0; visibility:hidden; }
.qc .xx::before, .qc .xx::after { content:""; position:absolute; left:50%; top:50%; width:48px; height:8px; background:var(--red); border-radius:4px; }
.qc .xx::before { transform:translate(-50%,-50%) rotate(45deg); }
.qc .xx::after { transform:translate(-50%,-50%) rotate(-45deg); }
.qc .strike { position:absolute; left:20px; right:70px; top:50%; height:5px; background:var(--red); transform-origin:0 50%; transform:scaleX(0); }
.stamp { position:absolute; font-family:"Songti SC",serif; font-weight:900; font-size:66px; color:var(--red); border:7px solid var(--red); border-radius:14px; padding:4px 18px; transform:rotate(-10deg); background:rgba(255,255,255,.6); opacity:0; visibility:hidden; }
.qm { font-size:120px; line-height:.4; color:var(--y); vertical-align:-36px; margin-right:6px; }
.drow { display:flex; align-items:center; gap:20px; margin-top:18px; }
.drow .lab { width:84px; font-size:32px; color:#5C564C; font-weight:600; }
.drow .bar { flex:1; height:34px; background:rgba(27,26,24,.08); border-radius:17px; overflow:hidden; }
.drow .fill { height:100%; width:100%; background:var(--ink); border-radius:17px; transform-origin:0 50%; }
.drow .fill.yy { background:var(--y); }
.drow .num { width:150px; text-align:right; font-size:56px; }
.pill { display:inline-block; margin-top:18px; padding:12px 26px; border-radius:40px; font-size:38px; font-weight:600; }
.pill.ink { background:var(--ink); color:var(--y); }
.gs { left:46px; width:190px; top:720px; padding:20px 14px 26px; border-radius:20px; background:GRAIN, var(--cream); color:var(--ink); box-shadow:0 18px 44px rgba(0,0,0,.3); text-align:center; }
.gs .k { font-size:24px; letter-spacing:.12em; color:var(--bronze); font-weight:600; }
.gs .v { writing-mode:vertical-rl; font-family:"Songti SC",serif; font-weight:900; font-size:64px; letter-spacing:.12em; margin:16px auto 0; line-height:1; position:relative; }
.gs .vb { position:absolute; left:-16px; top:0; width:8px; height:100%; background:var(--y); border-radius:4px; transform-origin:50% 0; transform:scaleY(0); }
.gs .big { font-family:"Songti SC",serif; font-weight:900; font-size:66px; line-height:1.1; margin-top:12px; position:relative; display:inline-block; }
.gs .arrow { font-size:44px; color:var(--bronze); line-height:1.2; }
.gs .sk { position:absolute; left:-6px; right:-6px; top:52%; height:6px; background:var(--red); transform-origin:0 50%; transform:scaleX(0); }
/* B-roll: salon footage as a magazine print on paper */
#broll { position:absolute; inset:0; z-index:6; background:GRAIN, var(--paper); opacity:0; visibility:hidden; overflow:hidden; }
#broll .rule { position:absolute; left:60px; right:60px; top:118px; height:2px; background:rgba(27,26,24,.18); }
#brHead { position:absolute; left:70px; right:60px; top:290px; color:var(--ink); opacity:0; visibility:hidden; }
#brHead .headline { font-size:86px; margin-top:14px; }
#brCard { position:absolute; left:50px; top:540px; width:980px; padding:14px 14px 0; background:#FBF8F1; border-radius:6px; box-shadow:0 30px 70px rgba(0,0,0,.26), 0 2px 6px rgba(0,0,0,.10); opacity:0; visibility:hidden; }
#brCard .vw { position:relative; width:952px; height:536px; overflow:hidden; background:#111; border-radius:2px; }
#salonKB { position:absolute; left:0; top:0; width:952px; height:536px; transform-origin:50% 55%; }
#salon { position:absolute; left:0; top:0; width:952px; height:536px; object-fit:cover; }
#brCard .cap { height:76px; display:flex; align-items:center; gap:14px; padding:0 10px; font-size:30px; font-weight:600; letter-spacing:.08em; color:var(--ink); }
#brCard .cap i { width:16px; height:16px; border-radius:50%; background:var(--red); }
#brTag { position:absolute; right:58px; top:506px; z-index:7; }
/* F3: hackathon prints tossed next to the PiP */
.print { position:absolute; left:432px; width:490px; padding:10px 10px 0; background:#FBF8F1; border-radius:4px; box-shadow:0 22px 50px rgba(0,0,0,.5); opacity:0; visibility:hidden; }
.print img { display:block; width:470px; height:auto; border-radius:2px; }
.print .pc { height:50px; display:flex; align-items:center; gap:10px; padding-left:4px; font-size:23px; font-weight:600; letter-spacing:.04em; color:var(--ink); white-space:nowrap; }
.print .pc i { width:12px; height:12px; flex:none; border-radius:50%; background:var(--red); }
#subs { position:absolute; left:0; right:0; top:1420px; height:90px; z-index:8; }
.cue { position:absolute; left:40px; right:40px; top:0; text-align:center; font-size:56px; font-weight:600; letter-spacing:.02em; color:#fff; opacity:0; visibility:hidden;
  text-shadow: 3px 0 0 #121212, -3px 0 0 #121212, 0 3px 0 #121212, 0 -3px 0 #121212, 2px 2px 0 #121212, -2px 2px 0 #121212, 2px -2px 0 #121212, -2px -2px 0 #121212, 0 7px 14px rgba(0,0,0,.5); }
.cue.first { opacity:1; visibility:visible; }
.cue .hl { color:var(--y); }
/* F mode (dark explainers) */
.person { position:relative; width:88px; height:88px; border-radius:50%; border:4px solid var(--cream); background:rgba(245,239,227,.06); overflow:hidden; }
.person .h { position:absolute; left:50%; top:16px; width:28px; height:28px; margin-left:-14px; border-radius:50%; background:var(--cream); }
.person .b { position:absolute; left:50%; top:50px; width:54px; height:44px; margin-left:-27px; border-radius:27px 27px 0 0; background:var(--cream); }
.boss { position:absolute; left:470px; top:470px; width:140px; text-align:center; opacity:0; visibility:hidden; }
.boss .person { width:140px; height:140px; border-color:var(--y); }
.boss .person .h { width:44px; height:44px; margin-left:-22px; top:26px; background:var(--y); }
.boss .person .b { width:84px; height:66px; margin-left:-42px; top:80px; border-radius:42px 42px 0 0; background:var(--y); }
.boss .nl { margin-top:12px; font-size:32px; color:var(--y); font-weight:600; letter-spacing:.1em; }
.arr { position:absolute; height:4px; transform-origin:0 50%; }
.arr i { position:absolute; inset:0; background:linear-gradient(90deg, rgba(255,210,63,.2), var(--y)); transform-origin:0 50%; transform:scaleX(0); border-radius:2px; }
.push { position:absolute; left:640px; top:520px; font-size:32px; color:var(--y); font-weight:600; letter-spacing:.12em; opacity:0; visibility:hidden; }
.emp { position:absolute; width:88px; opacity:0; visibility:hidden; }
.emp .no { position:absolute; left:50%; top:100px; transform:translateX(-50%); background:var(--red); color:#fff; font-size:24px; font-weight:600; padding:4px 12px; border-radius:16px; white-space:nowrap; opacity:0; visibility:hidden; }
.meter { position:absolute; left:440px; top:1150px; width:470px; opacity:0; visibility:hidden; }
.meter .ml { font-size:32px; color:var(--cream); font-weight:600; letter-spacing:.1em; }
.meter .mb { margin-top:16px; height:26px; border-radius:13px; background:rgba(245,239,227,.14); overflow:hidden; }
.meter .mf { height:100%; width:100%; background:linear-gradient(90deg,#F08A5B,var(--red)); transform-origin:0 50%; transform:scaleX(0); }
.rail { position:absolute; left:148px; top:440px; width:4px; height:470px; background:rgba(245,239,227,.18); }
.rail i { position:absolute; inset:0; background:var(--y); transform-origin:50% 0; transform:scaleY(0); }
.step { position:absolute; left:110px; right:60px; display:flex; gap:34px; align-items:flex-start; opacity:0; visibility:hidden; }
.step .dot { width:80px; height:80px; flex:none; border-radius:50%; border:4px solid var(--y); background:var(--navy); display:flex; align-items:center; justify-content:center; font-family:Didot,serif; font-weight:700; font-size:34px; color:var(--y); }
.step .st { font-size:48px; color:var(--cream); line-height:1.15; margin-top:4px; }
.step .ss { font-size:28px; color:var(--dim); margin-top:8px; letter-spacing:.04em; }
/* C mode (light diagrams on paper, above the bottom window) */
.cx { position:absolute; inset:0; z-index:5; opacity:0; visibility:hidden; }
.cx .lab { position:absolute; left:80px; top:150px; font-size:24px; letter-spacing:.32em; color:var(--bronze); }
.cx .ttl { position:absolute; left:80px; right:60px; top:192px; font-size:62px; line-height:1.15; color:var(--ink); }
.team { position:absolute; top:330px; width:330px; text-align:center; opacity:0; visibility:hidden; }
.team .dots { display:grid; grid-template-columns:repeat(4, 50px); gap:20px; justify-content:center; }
.team .dots i { width:50px; height:50px; border-radius:50%; }
.team .dots i.c { background:var(--ink); }
.team .dots i.g { background:var(--y); box-shadow:0 0 0 4px var(--ink) inset; }
.team .tl { margin-top:22px; font-size:34px; color:var(--ink); font-weight:600; }
.plus { position:absolute; left:512px; top:380px; font-size:80px; color:rgba(27,26,24,.45); opacity:0; visibility:hidden; }
.join { position:absolute; left:110px; right:110px; top:300px; height:400px; border:4px solid var(--ink); border-radius:34px; opacity:0; visibility:hidden; }
.join .jl { position:absolute; left:50%; bottom:-40px; transform:translateX(-50%); background:var(--paper); padding:0 22px; font-size:60px; color:var(--ink); white-space:nowrap; }
.join .jl i { position:absolute; left:16px; right:16px; bottom:10px; height:26px; background:var(--y); z-index:-1; border-radius:4px; }
.tier { position:absolute; left:80px; right:80px; height:140px; border-radius:22px; padding:22px 32px; opacity:0; visibility:hidden; }
.tier.top { top:300px; border:4px solid var(--ink); background:GRAIN, var(--cream); box-shadow:0 14px 34px rgba(0,0,0,.14); }
.tier.bot { top:590px; border:3px dashed rgba(27,26,24,.45); }
.tier .tt { font-size:46px; color:var(--ink); }
.tier .ts { font-size:27px; color:#5C564C; margin-top:10px; }
.up { position:absolute; left:536px; top:450px; width:8px; height:130px; background:linear-gradient(0deg, rgba(216,67,46,.2), var(--red)); transform-origin:50% 100%; transform:scaleY(0); border-radius:4px; }
.badge { position:absolute; left:580px; top:480px; background:var(--red); color:#fff; font-size:30px; font-weight:600; padding:8px 18px; border-radius:20px; opacity:0; visibility:hidden; }
.money { position:absolute; right:80px; top:232px; padding:10px 22px; border-radius:12px; background:var(--y); color:var(--ink); font-size:38px; transform:rotate(-4deg); box-shadow:0 10px 24px rgba(0,0,0,.2); opacity:0; visibility:hidden; }
.ctapin { display:inline-flex; align-items:center; gap:12px; font-size:34px; font-weight:600; color:#fff; background:var(--red); padding:8px 20px 8px 14px; border-radius:30px; }
.ctapin i { width:26px; height:26px; border-radius:50% 50% 50% 0; transform:rotate(-45deg); background:#fff; display:inline-block; }
""".replace("GRAIN", GRAIN)

SUBS = "".join(f'<div class="cue{" first" if i == 0 else ""}" id="c{i}">{hl(t, w)}</div>' for i, (a, b, t, w) in enumerate(CUES))

BODY = f"""
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
  <div id="exp"><div class="gridbg"></div>
    <div class="ex" id="ex1">
      <div class="ex-label mono">MODEL · 01</div>
      <div class="ex-title serif">传统做法：<span class="y">一把手工程</span></div>
      {''.join(arrows)}
      <div class="boss" id="boss"><div class="person"><i class="h"></i><i class="b"></i></div><div class="nl">一把手</div></div>
      <div class="push" id="push">强力推进 ↓</div>
      {emps}
      <div class="meter" id="meter"><div class="ml">员工抵触感</div><div class="mb"><div class="mf" id="mf"></div></div></div>
    </div>
    <div class="ex" id="ex3">
      <div class="ex-label mono">MODEL · 03</div>
      <div class="ex-title serif">培训赛<span class="y">怎么跑</span></div>
      <div class="rail"><i id="rail"></i></div>
      <div class="step" id="s1" style="top:400px"><div class="dot">01</div><div><div class="st serif">讲师先教一天</div><div class="ss">专门的讲师，教员工怎么使用 AI</div></div></div>
      <div class="step" id="s2" style="top:530px"><div class="dot">02</div><div><div class="st serif">员工具备基础开发能力</div><div class="ss">教完一天，就能上手</div></div></div>
      <div class="step" id="s3" style="top:660px"><div class="dot">03</div><div><div class="st serif">和外部选手组队</div><div class="ss">中源黑客松孵化的选手</div></div></div>
      <div class="step" id="s4" style="top:790px"><div class="dot">04</div><div><div class="st serif">交出真实的优秀作品</div><div class="ss">题目来自你自己的企业</div></div></div>
      <div class="print" id="pr1" style="top:962px"><img src="photo-1.jpg" alt=""><div class="pc"><i></i>照片说明写这里</div></div>
      <div class="print" id="pr2" style="top:1006px"><img src="photo-2.jpg" alt=""><div class="pc"><i></i>照片说明写这里</div></div>
      <div class="print" id="pr3" style="top:1000px"><img src="photo-3.jpg" alt=""><div class="pc"><i></i>照片说明写这里</div></div>
    </div>
  </div>
  <div id="paper"><div class="rule"></div></div>

  <div id="camWrap"><div id="cam">
    <video id="a-roll" class="clip" src="aroll.mp4" playsinline data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true"></video>
  </div></div>
  <div id="dim"></div>
  <div id="mast"><i></i>栏目名</div>

  <!-- A: hook -->
  <div class="ov card" id="m0"><div class="kicker">企业 AI 化转型</div>
    <div class="headline serif">不知道从何<span class="mkw">下手<i class="mk" id="m0mk"></i></span>？</div>
    <div class="tag red" id="m0tag" style="right:34px;bottom:-28px">请 FDE 太贵？</div></div>
  <div class="ov" id="idn"><div class="nm serif">你的名字</div><div class="rule" id="idrule"></div><div class="ro">你的身份</div></div>
  <!-- B: 培训赛 -->
  <div class="ov boxes" id="bA"><div class="k2" id="bAk">那你可以看看</div><div class="row"><div class="bx" id="b0a">培</div><div class="bx" id="b0b">训</div><div class="bx" id="b0c">赛</div></div>
    {sparkles('sp0', [(150, -40, 46), (900, -60, 34), (960, 200, 52), (110, 230, 30)])}</div>
  <!-- D1: inner OS -->
  <div class="ov dtitle" id="d1t"><div class="kicker">员工的内心 OS</div><div class="headline serif">数据，为什么要交给他？</div></div>
  <div class="ov rcol" id="d1c">
    <div class="qc" id="q1"><span class="n">01</span>能提升效率吗？<i class="strike" id="k1"></i><i class="xx" id="x1"></i></div>
    <div class="qc" id="q2"><span class="n">02</span>能帮我省时间吗？<i class="strike" id="k2"></i><i class="xx" id="x2"></i></div>
    <div class="qc" id="q3"><span class="n">03</span>能给我涨工资吗？<i class="strike" id="k3"></i><i class="xx" id="x3"></i></div>
  </div>
  <div class="stamp" id="d1st" style="left:640px;top:1130px;z-index:5">都不会</div>
  <!-- G1 -->
  <div class="ov gs" id="g1"><div class="k">所以</div><div class="v" style="color:var(--red)">天然抵触<i class="vb" id="g1b" style="background:var(--red)"></i></div></div>
  <!-- E1: 我们的解法 -->
  <div class="ov card board" id="e1"><div class="kicker">我们的解法</div>
    <div class="headline sm serif">一个非常创新型的玩法：</div>
    <div class="headline serif" id="e1b" style="font-size:96px"><span class="mkw">培训赛<i class="mk" id="e1mk" style="height:40px"></i></span></div>
    {sparkles('sp3', [(560, 150, 44), (840, 120, 30), (900, 230, 50)])}</div>
  <!-- C1: 一起开发 -->
  <div class="cx" id="cx1"><div class="lab mono">MODEL · 02</div><div class="ttl serif">培训赛 = 一起开发</div>
    <div class="team" id="tL" style="left:110px"><div class="dots">{dots(12, 'c')}</div><div class="tl">你公司的员工</div></div>
    <div class="plus serif" id="plus">+</div>
    <div class="team" id="tR" style="left:640px"><div class="dots">{dots(12, 'g')}</div><div class="tl">我们的 FDE</div></div>
    <div class="join" id="join"><div class="jl serif"><i></i>一起开发</div></div></div>
  <!-- E2: question / answer -->
  <div class="ov card board" id="e2q"><div class="kicker">有人问</div>
    <div class="headline serif sm"><span class="qm">“</span><span id="e2a">员工也不会开发，</span><br><span id="e2b">为什么要让他开发？</span></div></div>
  <div class="ov card board" id="e2r"><div class="kicker">因为</div>
    <div class="headline serif" style="font-size:64px"><span class="mkw">为自己开发<i class="mk" id="e2mk"></i></span>，<br><span id="e2c">就不会抵触</span></div>
    <div class="note" id="e2d">工具，是给他自己用的</div></div>
  <!-- G2: 1 天 -> 半天 -->
  <div class="ov gs" id="g2" style="top:740px"><div class="k">学会之后</div>
    <div class="big" id="g2a">1天<i class="sk" id="g2s"></i></div><div class="arrow" id="g2r">↓</div>
    <div class="big" id="g2n"><span class="mkw">半天<i class="mk" id="g2mk" style="height:26px;bottom:6px"></i></span></div></div>
  <!-- A: 怎么学会 -->
  <div class="ov card" id="m7"><div class="kicker">问题来了</div><div class="headline serif sm">怎么让员工学会 AI 开发？</div></div>
  <!-- G3 -->
  <div class="ov gs" id="g3" style="top:690px"><div class="k">作品从哪来</div><div class="v">你的企业里<i class="vb" id="g3b"></i></div></div>
  <!-- D2: 赛题 -->
  <div class="ov dtitle" id="d2t"><div class="kicker">赛题怎么来</div><div class="headline serif">把最头疼的工作，变成题目</div></div>
  <div class="ov rcol" id="d2c">
    <div class="qc" id="r1"><span class="n">01</span>哪里最耗时</div>
    <div class="qc" id="r2"><span class="n">02</span>哪里最重复</div>
    <div class="qc" id="r3"><span class="n">03</span>哪里最容易出错</div>
    <div class="note" id="d2n" style="font-size:30px;opacity:0;visibility:hidden">你的员工 + 外部开发者，一起解决</div>
  </div>
  <div class="stamp" id="d2st" style="left:650px;top:1150px;z-index:5">= 赛题</div>
  <!-- E3: 奖金 -->
  <div class="ov card board" id="e3"><div class="kicker">有人担心</div>
    <div class="headline serif sm">员工不想参加？<span class="pill ink" id="e3a" style="margin-left:14px;vertical-align:10px">有奖金</span></div>
    <div class="drow" id="e3r"><div class="lab" style="width:auto">培训赛费用</div><div class="bar"><div class="fill yy" id="f3"></div></div><div class="num serif" style="width:auto;font-size:38px">大部分用于奖金</div></div></div>
  <!-- D3: 三样收获 -->
  <div class="ov dtitle" id="d3t"><div class="kicker">用很低的成本</div><div class="headline serif">换来三样东西</div></div>
  <div class="ov rcol" id="d3c">
    <div class="qc" id="v1"><span class="n">①</span>会用 AI 的员工</div>
    <div class="qc" id="v2"><span class="n">②</span>一批能用的工具</div>
    <div class="qc" id="v3"><span class="n">③</span>AI 组织架构的理解</div>
  </div>
  <!-- A: 我们图什么 -->
  <div class="ov card" id="m12"><div class="kicker">那我们图什么</div><div class="headline serif sm">办这个比赛，目的是什么？</div></div>
  <!-- B: 无利不起早 -->
  <div class="ov boxes" id="bB"><div class="row"><div class="bx s5" id="b12a">无</div><div class="bx s5" id="b12b">利</div><div class="bx s5" id="b12c">不</div><div class="bx s5" id="b12d">起</div><div class="bx s5" id="b12e">早</div></div>
    <div class="tag ink" id="bBtag" style="position:relative;margin-top:30px;transform:rotate(-4deg)">大家都是商人</div></div>
  <!-- C2: 靠什么赚钱 -->
  <div class="cx" id="cx2"><div class="lab mono">MODEL · 04</div><div class="ttl serif">我们靠什么赚钱</div>
    <div class="tier top" id="tierT"><div class="tt serif">难题 → 我们的 FDE 来开发</div><div class="ts">由我们团队的 FDE 去给你开发</div></div>
    <div class="money serif" id="money">我们赚的是这部分钱</div>
    <div class="up" id="up"></div><div class="badge" id="badge">遇到难题</div>
    <div class="tier bot" id="tierB"><div class="tt serif">员工自己开发</div><div class="ts">培训赛教会的基础能力</div></div></div>
  <!-- E4: CTA -->
  <div class="ov card board" id="e4"><div class="ctapin" id="pin"><i></i>郑州</div>
    <div class="headline serif sm" id="e4h">企业 AI 化转型的<span class="mkw">第一步<i class="mk" id="e4mk"></i></span></div>
    <div class="pill ink" id="e4p">私信我，聊聊看 →</div></div>

  <div id="broll"><div class="rule"></div>
    <div id="brHead"><div class="kicker">我们会</div><div class="headline serif">配备<span class="mkw">专业讲师<i class="mk" id="brmk" style="height:34px"></i></span></div></div>
    <div id="brCard"><div class="vw"><div id="salonKB">
      <video id="salon" class="clip" src="salon.mp4" muted playsinline data-start="49.80" data-duration="6.10" data-track-index="1"></video>
    </div></div><div class="cap"><i></i>沙龙现场</div></div>
    <div class="tag red" id="brTag">实拍</div>
  </div>

  <div id="subs">{SUBS}</div>
  <audio id="sfx" src="sfx.wav" data-start="0" data-duration="{DUR}" data-volume="1"></audio>
</div>
"""

JS = r"""
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const FX = 500, FY = 980;
gsap.set("#cam", { transformOrigin: "0 0", x: 0, y: 0, scale: 1 });
const S = (s) => ({ x: FX * (1 - s), y: FY * (1 - s), scale: s });
const R = { pip: { x: 60, y: 960, w: 330, h: 440, r: 26 }, left: { x: 40, y: 330, w: 560, h: 1060, r: 28 },
            top: { x: 60, y: 120, w: 960, h: 900, r: 28 }, bot: { x: 60, y: 820, w: 960, h: 860, r: 28 } };
const G = { pip: { sx: 69, sy: 500, sw: 862 }, left: { sx: 121, sy: 481, sw: 757 }, top: { sx: 0, sy: 523, sw: 1080 }, bot: { sx: 0, sy: 527, sw: 1080 } };
function reg(name, k) { k = k || 1; const r = R[name], g = G[name]; const sw = g.sw / k, sx = FX - (FX - g.sx) / k, sy = FY - (FY - g.sy) / k; const s = r.w / sw; return { x: -sx * s, y: -sy * s, scale: s }; }
function win(t, name, d) { d = d || 0.6; const r = R[name];
  tl.to("#camWrap", { x: r.x, y: r.y, width: r.w, height: r.h, borderRadius: r.r, duration: d, ease: "power3.inOut" }, t);
  tl.to("#cam", Object.assign(reg(name, 1), { duration: d, ease: "power3.inOut" }), t); }
function winDrift(t0, t1, name, k) { tl.to("#cam", Object.assign(reg(name, k), { duration: t1 - t0, ease: "none" }), t0); }
function winPunch(t, name, k) { tl.to("#cam", Object.assign(reg(name, k), { duration: 0.22, ease: "power3.out" }), t); }
function full(t, s, d) { d = d || 0.6; tl.to("#camWrap", { x: 0, y: 0, width: 1080, height: 1920, borderRadius: 0, duration: d, ease: "power3.inOut" }, t);
  tl.to("#cam", Object.assign(S(s || 1), { duration: d, ease: "power3.inOut" }), t); }
function camSet(t, s) { tl.set("#cam", S(s), t); }
function drift(t0, t1, s0, s1) { camSet(t0, s0); tl.to("#cam", Object.assign(S(s1), { duration: t1 - t0, ease: "none" }), t0); }
function punch(t, s) { tl.to("#cam", Object.assign(S(s), { duration: 0.22, ease: "power3.out" }), t); }
function show(sel, t, d) { tl.to(sel, { autoAlpha: 1, duration: d || 0.4 }, t); }
function hide(sel, t, d) { tl.to(sel, { autoAlpha: 0, duration: d || 0.35 }, t); }
function inn(sel, t, d) { tl.fromTo(sel, { autoAlpha: 0, y: 36 }, { autoAlpha: 1, y: 0, duration: d || 0.55, ease: "power3.out" }, t); }
function fade(sel, t, d) { tl.fromTo(sel, { autoAlpha: 0 }, { autoAlpha: 1, duration: d || 0.4, ease: "power1.out" }, t); }
function out(sel, t, d) { tl.to(sel, { autoAlpha: 0, y: -18, duration: d || 0.32, ease: "power2.in" }, t); }
function pop(sel, t) { tl.fromTo(sel, { autoAlpha: 0, scale: 0.55 }, { autoAlpha: 1, scale: 1, duration: 0.42, ease: "back.out(2.2)" }, t); }
function slam(sel, t) { tl.fromTo(sel, { autoAlpha: 0, scale: 1.9 }, { autoAlpha: 1, scale: 1, duration: 0.26, ease: "power4.in" }, t); }
function mark(sel, t) { tl.fromTo(sel, { scaleX: 0 }, { scaleX: 1, duration: 0.42, ease: "power2.out" }, t); }
function twinkle(prefix, n, t) { for (let i = 0; i < n; i++) { const tt = t + i * 0.12; tl.fromTo("#" + prefix + i, { autoAlpha: 0, scale: 0.2, rotation: -40 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 0.35, ease: "back.out(3)" }, tt); tl.to("#" + prefix + i, { autoAlpha: 0, scale: 0.3, duration: 0.4 }, tt + 0.6); } }
function slideIn(sel, t) { tl.fromTo(sel, { autoAlpha: 0, x: 60 }, { autoAlpha: 1, x: 0, duration: 0.45, ease: "power3.out" }, t); }
function toss(sel, t, r0, r1) { tl.fromTo(sel, { autoAlpha: 0, x: 130, y: -110, rotation: r0, scale: 1.16 }, { autoAlpha: 1, x: 0, y: 0, rotation: r1, scale: 1, duration: 0.5, ease: "power3.out" }, t); }

// ---------- A 0-5.3 hook ----------
drift(0, 2.40, 1.10, 1.06); drift(2.40, 5.30, 1.00, 1.03);
inn("#m0", 0.30); mark("#m0mk", 2.70); pop("#m0tag", 3.90);
fade("#idn", 0.55, 0.5); tl.fromTo("#idrule", { width: 0 }, { width: 220, duration: 0.6, ease: "power2.out" }, 0.9);
tl.to("#idn", { autoAlpha: 0, x: -30, duration: 0.4, ease: "power2.in" }, 4.75);
out("#m0", 5.05);
// ---------- B 5.3-6.6 培训赛 ----------
show("#dim", 5.25, 0.25); tl.set("#bA", { autoAlpha: 1 }, 5.28); fade("#bAk", 5.28, 0.2);
slam("#b0a", 5.36); slam("#b0b", 5.50); slam("#b0c", 5.64); twinkle("sp0", 4, 5.75);
hide("#bA", 6.45, 0.25); hide("#dim", 6.50, 0.3);
// ---------- F 6.6-13.0 一把手工程 ----------
win(6.62, "pip"); show("#exp", 6.62); show("#ex1", 6.85, 0.3);
pop("#boss", 8.48);
for (let i = 0; i < 5; i++) { tl.fromTo("#arr" + i + " i", { scaleX: 0 }, { scaleX: 1, duration: 0.5, ease: "power2.out" }, 9.74 + i * 0.08); }
fade("#push", 10.0);
for (let i = 0; i < 5; i++) { inn("#emp" + i, 10.82 + i * 0.07, 0.4); }
fade("#meter", 11.40); tl.fromTo("#mf", { scaleX: 0 }, { scaleX: 0.88, duration: 1.3, ease: "power2.out" }, 11.55);
for (let i = 0; i < 5; i++) { pop("#no" + i, 12.46 + i * 0.06); }
hide("#ex1", 12.95, 0.25);
// ---------- D 13.0-20.4 员工内心 OS ----------
win(13.00, "left"); hide("#exp", 13.05, 0.4); show("#paper", 13.0, 0.4);
winDrift(13.7, 19.8, "left", 1.04);
inn("#d1t", 13.30); tl.set("#d1c", { autoAlpha: 1 }, 13.3);
slideIn("#q1", 16.30); slideIn("#q2", 17.98); slideIn("#q3", 19.16);
for (let i = 1; i <= 3; i++) { pop("#x" + i, 19.84 + (i - 1) * 0.07); mark("#k" + i, 19.88 + (i - 1) * 0.07); }
winPunch(19.84, "left", 1.14); slam("#d1st", 19.95);
out("#d1t", 20.30); out("#d1c", 20.30); hide("#d1st", 20.30, 0.3);
// ---------- G 20.4-23.4 天然抵触 ----------
full(20.42, 1.04); hide("#paper", 20.75, 0.3); drift(21.05, 23.30, 1.04, 1.07);
inn("#g1", 21.70, 0.45); tl.fromTo("#g1b", { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "power2.out" }, 21.95); hide("#g1", 23.15, 0.25);
// ---------- E 23.4-26.9 我们的解法 ----------
win(23.36, "top"); show("#paper", 23.36, 0.4); winDrift(24.0, 26.85, "top", 1.03);
inn("#e1", 23.60); mark("#e1mk", 26.10); twinkle("sp3", 3, 26.30); out("#e1", 26.78);
// ---------- C 26.9-32.2 一起开发 ----------
win(26.90, "bot"); winDrift(27.5, 32.1, "bot", 1.03);
show("#cx1", 27.0, 0.3);
inn("#tL", 27.74, 0.5); fade("#plus", 28.9); inn("#tR", 29.54, 0.5);
tl.to("#tL", { x: 70, duration: 0.7, ease: "power3.inOut" }, 31.22); tl.to("#tR", { x: -70, duration: 0.7, ease: "power3.inOut" }, 31.22);
tl.to("#plus", { autoAlpha: 0, duration: 0.25 }, 31.22); pop("#join", 31.50);
hide("#cx1", 32.10, 0.3);
// ---------- E 32.2-43.2 有人问 / 因为 ----------
win(32.20, "top"); winDrift(32.8, 36.8, "top", 1.03);
inn("#e2q", 32.35); fade("#e2a", 33.70); fade("#e2b", 35.16); out("#e2q", 36.78);
winDrift(36.9, 43.0, "top", 1.07);
inn("#e2r", 37.00); mark("#e2mk", 39.02); fade("#e2c", 40.64); fade("#e2d", 41.60); out("#e2r", 43.02);
// ---------- G 43.2-47.4 1 天 -> 半天 ----------
full(43.18, 1.0); hide("#paper", 43.5, 0.3); drift(43.8, 46.2, 1.0, 1.03);
inn("#g2", 43.40); tl.set("#g2r", { autoAlpha: 0 }, 43.40); tl.set("#g2n", { autoAlpha: 0 }, 43.40);
mark("#g2s", 46.20); fade("#g2r", 46.20, 0.2); pop("#g2n", 46.28); mark("#g2mk", 46.45); punch(46.28, 1.12); out("#g2", 47.25);
// ---------- A 47.4-49.8 怎么学会 ----------
camSet(47.13, 1.0); drift(47.13, 49.82, 1.0, 1.03);
inn("#m7", 47.45); out("#m7", 49.55);
// ---------- B-roll 49.8-55.7 沙龙现场 ----------
tl.fromTo("#broll", { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.25, ease: "power2.out" }, 49.80);
tl.fromTo("#brCard", { autoAlpha: 0, y: 110, rotation: -5, scale: 1.04 }, { autoAlpha: 1, y: 0, rotation: -1.4, scale: 1, duration: 0.65, ease: "power3.out" }, 49.84);
tl.to("#brCard", { y: -16, rotation: -0.6, duration: 5.20, ease: "none" }, 50.49);
tl.fromTo("#salonKB", { scale: 1.0 }, { scale: 1.08, duration: 6.06, ease: "none" }, 49.80);
inn("#brHead", 50.62); mark("#brmk", 51.62); pop("#brTag", 52.40);
tl.to("#broll", { autoAlpha: 0, duration: 0.2 }, 55.66);
// ---------- F 55.7-65.0 培训赛怎么跑 ----------
win(55.70, "pip"); show("#exp", 55.70, 0.3); show("#ex3", 55.74, 0.3);
inn("#s1", 55.80, 0.45); tl.fromTo("#rail", { scaleY: 0 }, { scaleY: 0.28, duration: 0.6 }, 56.0);
inn("#s2", 58.00, 0.45); tl.to("#rail", { scaleY: 0.56, duration: 0.6 }, 58.1);
inn("#s3", 60.58, 0.45); tl.to("#rail", { scaleY: 0.84, duration: 0.6 }, 60.7);
inn("#s4", 63.42, 0.45); tl.to("#rail", { scaleY: 1, duration: 0.6 }, 63.5);
// 三张照片依次落下，每张压在前一张上面，下面那张被轻轻推开
toss("#pr1", 60.62, 9, -4);
tl.to("#pr1", { x: -14, y: -12, rotation: -6.5, duration: 0.45, ease: "power2.out" }, 61.75); toss("#pr2", 61.75, -8, 3);
tl.to("#pr2", { x: 10, y: -10, rotation: 5, duration: 0.45, ease: "power2.out" }, 63.46); toss("#pr3", 63.46, 10, -1.5);
hide("#ex3", 64.95, 0.25);
// ---------- G 65.0-67.9 从你的企业里来 ----------
full(65.00, 1.0); hide("#exp", 65.3, 0.35); drift(65.6, 67.85, 1.0, 1.03);
inn("#g3", 65.20); tl.fromTo("#g3b", { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "power2.out" }, 67.10); out("#g3", 67.78);
// ---------- D 67.9-74.1 赛题 ----------
win(67.92, "left"); show("#paper", 67.92, 0.4);
inn("#d2t", 68.05); tl.set("#d2c", { autoAlpha: 1 }, 68.0);
slideIn("#r1", 68.40); winPunch(68.48, "left", 1.04); slideIn("#r2", 69.05); winPunch(69.12, "left", 1.08); slideIn("#r3", 69.62); winPunch(69.70, "left", 1.12);
slam("#d2st", 71.20); fade("#d2n", 72.10); winDrift(70.4, 73.9, "left", 1.02);
out("#d2t", 73.95); out("#d2c", 73.95); hide("#d2st", 73.95, 0.3);
// ---------- E 74.1-82.2 有奖金 ----------
win(74.10, "top"); winDrift(74.7, 82.0, "top", 1.05);
inn("#e3", 74.30); pop("#e3a", 77.10); fade("#e3r", 78.80);
tl.fromTo("#f3", { scaleX: 0 }, { scaleX: 0.86, duration: 1.0, ease: "power2.out" }, 79.60); out("#e3", 82.05);
// ---------- D 82.2-89.2 三样收获 ----------
win(82.20, "left"); winDrift(82.8, 89.0, "left", 1.05);
inn("#d3t", 82.40); tl.set("#d3c", { autoAlpha: 1 }, 82.4);
slideIn("#v1", 85.30); slideIn("#v2", 86.52); slideIn("#v3", 87.80);
out("#d3t", 89.00); out("#d3c", 89.00);
// ---------- A 89.2-92.7 我们图什么 ----------
full(89.16, 1.03); hide("#paper", 89.45, 0.3); drift(89.8, 92.6, 1.03, 1.05);
inn("#m12", 89.30); out("#m12", 92.50);
// ---------- B 92.7-94.3 无利不起早 ----------
show("#dim", 92.62, 0.2); tl.set("#bB", { autoAlpha: 1 }, 92.70);
slam("#b12a", 92.76); slam("#b12b", 92.92); slam("#b12c", 93.06); slam("#b12d", 93.20); slam("#b12e", 93.32);
pop("#bBtag", 93.60); hide("#bB", 94.18, 0.25); hide("#dim", 94.22, 0.3);
// ---------- C 94.3-102.9 靠什么赚钱 ----------
win(94.30, "bot"); show("#paper", 94.30, 0.4); winDrift(94.9, 102.8, "bot", 1.05);
show("#cx2", 94.45, 0.3);
inn("#tierB", 96.18, 0.45);
tl.fromTo("#up", { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "power2.out" }, 97.80); pop("#badge", 97.92);
inn("#tierT", 99.12, 0.45);
pop("#money", 101.50); tl.fromTo("#tierT", { boxShadow: "0 14px 34px rgba(0,0,0,.14)" }, { boxShadow: "0 0 0 8px rgba(255,210,63,.85)", duration: 0.4 }, 101.5);
hide("#cx2", 102.80, 0.3);
// ---------- E 102.9-107.5 CTA ----------
win(102.90, "top"); winDrift(103.5, 107.5, "top", 1.05);
inn("#e4", 103.00); pop("#pin", 103.52); fade("#e4h", 104.9); mark("#e4mk", 106.10); pop("#e4p", 106.60);
// ---------- subtitles ----------
const CUES = __CUES__;
CUES.forEach(function (c, i) { if (i > 0) tl.set("#c" + i, { autoAlpha: 1 }, c[0]); tl.set("#c" + i, { autoAlpha: 0 }, c[1] - 0.001); });
tl.set({}, {}, __DUR__);
window.__timelines["main"] = tl;
""".replace("__CUES__", json.dumps([[a, b] for a, b, _, _ in CUES])).replace("__DUR__", str(DUR))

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
open(os.path.join(PROJ, "index.html"), "w", encoding="utf-8").write(HTML)

# ---------------- SFX ----------------
SR = 44100; n = int(SR * DUR) + SR
mix = np.zeros(n); rng = np.random.RandomState(7)
def env(L, a, d):
    t = np.arange(L) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def lowpass(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(len(x) - len(y))])
def snd(kind):
    if kind == "pop":
        L = int(.09 * SR); t = np.arange(L) / SR; f = 820 * np.exp(-t * 9) + 380
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, .002, .03) * .5
    if kind == "tick":
        L = int(.035 * SR); t = np.arange(L) / SR
        return (np.sin(2 * np.pi * 2300 * t) * .6 + rng.randn(L) * .2) * env(L, .001, .008) * .5
    if kind == "knock":
        L = int(.16 * SR); t = np.arange(L) / SR; f = 150 * np.exp(-t * 14) + 70
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, .001, .05) * .9 + lowpass(rng.randn(L), 6) * env(L, .0005, .006) * .6) * .6
    if kind == "thump":
        L = int(.32 * SR); t = np.arange(L) / SR; f = 110 * np.exp(-t * 10) + 48
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(L, .002, .11) + lowpass(rng.randn(L), 4) * env(L, .0005, .012) * .5) * .85
    if kind == "whoosh":
        L = int(.5 * SR); t = np.arange(L) / SR; z = rng.randn(L)
        return (lowpass(z, 14) - lowpass(z, 60)) * np.sin(np.pi * np.clip(t / .5, 0, 1)) ** 2 * 1.8
    if kind == "paper":
        L = int(.14 * SR); z = rng.randn(L)
        return (lowpass(z, 3) - lowpass(z, 28)) * env(L, .002, .03) * 1.6
    if kind == "shimmer":
        L = int(.7 * SR); t = np.arange(L) / SR
        s = sum(np.sin(2 * np.pi * f * t + p) for f, p in [(2637, 0), (3136, 1.1), (3951, 2.3), (5274, .4)])
        return s * env(L, .01, .22) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t)) * .12
EVENTS = {
    "whoosh": [5.22, 6.55, 12.95, 20.38, 23.30, 26.85, 32.15, 43.12, 49.74, 55.62, 64.95, 67.86, 74.05, 82.15, 89.10, 92.58, 94.25, 102.85],
    "pop": [0.30, 3.90, 13.30, 21.82, 23.60, 32.35, 37.00, 43.40, 47.45, 50.62, 52.40, 65.20, 68.05, 74.30, 77.10, 82.40, 89.30, 103.00, 103.52, 106.60, 8.48, 31.50, 46.28, 97.92],
    "paper": [49.98, 60.74, 61.87, 63.58],
    "tick": [16.30, 17.98, 19.16, 68.40, 69.05, 69.62, 85.30, 86.52, 87.80, 55.80, 58.00, 60.58, 63.42, 27.74, 29.54, 96.18, 99.12, 12.46],
    "knock": [5.36, 5.50, 5.64, 92.76, 92.92, 93.06, 93.20, 93.32],
    "thump": [19.95, 71.20],
    "shimmer": [5.75, 26.30, 101.50],
}
GAIN = {"whoosh": .09, "pop": .13, "tick": .09, "knock": .16, "thump": .26, "shimmer": .30, "paper": .16}
for kind, times in EVENTS.items():
    for t0 in times:
        s = snd(kind) * GAIN[kind]; i0 = int(t0 * SR); mix[i0:i0 + len(s)] += s[: max(0, n - i0)]
mix = mix[: int(SR * DUR)]
pcm = (np.clip(np.stack([mix, mix], 1), -1, 1) * 32767).astype("<i2")
with wave.open(os.path.join(PROJ, "sfx.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("v3 written", len(HTML), "bytes; cues", len(CUES))
