#!/usr/bin/env python3
"""运镜小样：外观都一样（深色立体底 + 左下小窗），只换镜头怎么走。Y1～Y11 是 11 种走法，Z1 是「把卡片当实物拍」。
卡片放在一个 3D 空间里（#sNw），移动、旋转整个空间，就等于镜头在走；人的小窗在空间外面，不跟着动。
用法：先在 code/ 里跑一次 python3 占位素材.py，再 ./渲染.sh Y1 Y2 …，每种出一条 parts/Y1/out.mp4；想拼成一条用 拼接.py。
Z1 另外要先跑 python3 wall.py（画背景墙）和 ./接15a.sh（接人像），再 ./渲染.sh Z1。
一种运镜一个小工程：全部合在一条里，模糊层超过 100 个，会渲染成黑屏。"""
import json, math, os, re, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, "..", "shared")          # 纸纹、音效、拼音效的脚本
GRAIN = open(os.path.join(SHARED, "grain.txt"), encoding="utf-8").read().strip()
FF, FP, SP = "ffmpeg", "ffprobe", 1.1
def dur(f): return float(subprocess.check_output([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(HERE, "clips", f)]).decode())
SRT = {k: os.path.join(HERE, "字幕", k + ".srt") for k in ("13", "14", "15", "17")}
def ts(s): h, m, r = s.split(":"); a, b = r.split(","); return int(h) * 3600 + int(m) * 60 + int(a) + int(b) / 1000
def cues(ep, s0, s1):
    out = []
    for blk in open(SRT[ep], encoding="utf-8").read().strip().split("\n\n"):
        ln = blk.strip().split("\n"); a, b = [ts(x.strip()) for x in ln[1].split("-->")]
        if b <= s0 + 0.05 or a >= s1 - 0.05: continue
        out.append([max(0.0, (a - s0) / SP), (min(b, s1) - s0) / SP, re.sub(r"[，。？！,.?!]+$", "", ln[2].strip()).replace("，", " ")])
    return out
M = [
 dict(k="Y1", name="环绕", term="环绕运镜", en="Orbit", how="镜头绕着卡片转圈", use="A 和 B 作比较、换着角度看一件事", g=0, ep="17", s=(0.00, 6.35), clip="06.mp4", hl=["短视频代运营", "非常像"]),
 dict(k="Y2", name="从左往右", term="右移镜头", en="Truck right", how="镜头往右走，下一张从右边进来", use="讲步骤、讲流程，往后推进", g=0, ep="17", s=(15.10, 22.20), clip="10.mp4", hl=["筛选", "带来价值"]),
 dict(k="Y3", name="从右往左", term="左移镜头", en="Truck left", how="镜头往左走，像往回翻", use="回头看：讲经历、讲过往", g=0, ep="13", s=(9.10, 13.03), clip="20a.mp4", hl=["FDE", "十几个案例"]),
 dict(k="Y4", name="从上往下", term="降镜头", en="Pedestal down", how="镜头往下沉，一层一层看", use="列清单、一层层往下挖", g=0, ep="13", s=(35.30, 39.80), clip="07.mp4", hl=["最繁琐", "最容易出错", "最复杂", "最重复"]),
 dict(k="Y5", name="从下往上", term="升镜头", en="Pedestal up", how="镜头往上升，越来越高", use="讲成长、讲底气，往上推", g=0, ep="14", s=(18.50, 23.60), clip="04.mp4", hl=["从最开始", "较量得过我"]),
 dict(k="Y6", name="渐变换卡", term="渐变擦除", en="Gradient wipe", how="镜头不动，旧的化掉、新的透出来", use="话题轻轻一转，不想切得太硬", g=1, ep="15", s=(14.95, 21.65), clip="12.mp4", hl=["但是", "及时地更新"]),
 dict(k="Y7", name="推近", term="推镜头", en="Push in", how="镜头往前凑，盯住那一句", use="在一堆内容里点出重点", g=1, ep="15", s=(6.60, 11.80), clip="09.mp4", hl=["需要有人维护"]),
 dict(k="Y8", name="拉远", term="拉镜头", en="Pull out", how="镜头往后退，露出全貌", use="从一个点讲到一整片", g=1, ep="13", s=(20.15, 25.15), clip="11.mp4", hl=["100个实习生理论"]),
 dict(k="Y9", name="穿越", term="穿越镜头", en="Fly through", how="镜头一直往里钻，穿过一张又一张", use="层层铺垫，最后亮出一个词", g=1, ep="15", s=(0.00, 6.55), clip="01.mp4", hl=["数据员"]),
 dict(k="Y10", name="甩镜", term="甩镜头", en="Whip pan", how="猛地一甩，画面糊一下再停稳", use="反转：「但实际上」", g=1, ep="14", s=(0.00, 6.50), clip="02.mp4", hl=["但实际上"]),
 dict(k="Y11", name="移焦", term="移焦（焦点转移）", en="Rack focus", how="镜头不动，清楚的地方换了", use="先吊着答案，说到了再变清楚", g=1, ep="14", s=(13.00, 19.50), clip="08.mp4", hl=["已经轮不着你了"]),
 dict(k="Z1", name="把卡片当实物拍", term="虚拟摄像机", en="Virtual camera", how="卡片固定不动，镜头去推、拉、环绕", use="一张卡上有好几个点要讲", g=0, ep="15", s=(0.00, 11.80), clip="15a.mp4", hl=["非常必然", "数据员", "需要有人维护"], world=True),
]
GR = ["你说到的", "我补的"]
PART = sys.argv[1]; M = [m for m in M if m["k"] == PART]; OUT = os.path.join(HERE, "parts", PART); os.makedirs(os.path.join(OUT, "clips"), exist_ok=True)
for f in ["tb_icon.png", "tb_text.png", "p11.jpg", "p12.jpg", "xh.jpg", "hyperframes.json", "package.json"] + (["wall.png", "wsh.png"] if PART == "Z1" else []) + ["clips/" + m["clip"] for m in M]:
    if not os.path.exists(os.path.join(OUT, f)): os.link(os.path.join(HERE, f), os.path.join(OUT, f))
INTRO, CARD = (2.8 if PART == "片头" else 0.0), (0.0 if PART == "Z1" else 1.8)
t = INTRO
for m in M: m["C"] = t; m["T"] = round(t + CARD, 3); m["D"] = round(math.floor((dur(m["clip"]) - 0.01) * 30) / 30, 4); t = m["T"] + m["D"]
TOTAL = round(t, 4)

LOGO = '<span class="lk"><img class="pic" src="tb_icon.png" alt=""><img class="ptx" src="tb_text.png" alt=""></span>'; RUI = '<span class="pru">NAME</span>'
PAT = "".join(f'<div class="pr" style="top:{i*165}px;left:{-200 if i%2 else -20}px">{((LOGO+RUI) if i%2==0 else (RUI+LOGO))*3}</div>' for i in range(20))
def c3(id_, x, y, z, w, h, inner, ry=0, rz=0, cls="", bf=False):
    return (f'<div class="c3{" bf" if bf else ""}" style="width:{w}px;height:{h}px;transform:translate3d({x-w/2:.0f}px,{y-h/2:.0f}px,{z}px) rotateY({ry}deg) rotateZ({rz}deg)">'
            f'<div class="br" id="{id_}b"><div class="fc {cls}" id="{id_}">{inner}</div></div></div>')
def gh(x, y, z, w, h, op, bl, ry=0, rz=0, cls=""):
    return f'<div class="c3 gh {cls}" style="width:{w}px;height:{h}px;opacity:{op};filter:blur({bl}px);transform:translate3d({x-w/2:.0f}px,{y-h/2:.0f}px,{z}px) rotateY({ry}deg) rotateZ({rz}deg)"><u></u><u></u><u></u></div>'
def K(s): return f'<div class="k">{s}</div>'
def TT(s, sz, extra=""): return f'<div class="t serif" style="font-size:{sz}px;{extra}">{s}</div>'
def mk(id_, s): return f'<span class="mkw">{s}<i class="mk" id="{id_}"></i></span>'
W, JS = {}, {}

# Y1 环绕：三张卡站在一个圆环上，镜头绕着转
R = 560; ring = lambda a: (R * math.sin(math.radians(a)), R * math.cos(math.radians(a)))
def onring(id_, a, w, h, inner, cls): x, z = ring(a); return c3(id_, x, 0, round(z), w, h, inner, ry=a, cls=cls, bf=True)
W["Y1"] = (onring("y1a", 0, 660, 480, K("现在的") + TT("FDE", 220), "cream") + onring("y1b", 85, 720, 480, K("当年的") + TT("短视频<br>代运营", 150), "cream")
  + onring("y1c", 170, 700, 480, K("它们的性质") + TT("非常像", 200), "yel")
  + "".join(gh(*(lambda p: (p[0]*1.75, y, round(p[1]*1.75)))(ring(a)), 380, 260, .5, 5, ry=a) for a, y in [(35,-330),(120,300),(200,-300),(270,260),(310,-260),(60,330),(150,-340)]))
JS["Y1"] = """gsap.set("#s1w",{z:-R1,rotationY:38});
tl.to("#s1w",{rotationY:-6,duration:1.55,ease:"power2.out"},T); tl.to("#s1w",{rotationY:-85,duration:1.05,ease:"power2.inOut"},T+1.6);
tl.to("#s1w",{rotationY:-95,duration:1.2,ease:"none"},T+2.65); tl.to("#s1w",{rotationY:-170,duration:1.0,ease:"power2.inOut"},T+3.75); tl.to("#s1w",{rotationY:-175,duration:D-4.75,ease:"none"},T+4.75);
pat(1,-260,0);""".replace("R1", str(R))
EV = {"Y1": {"嗖": [1.75, 3.95]}}
# Y2 从左往右
W["Y2"] = ('<div class="ln" style="width:2900px;transform:translate3d(-100px,300px,-10px)"></div>'
  + c3("y2a", 0, 0, 0, 640, 440, K("我们需要去") + TT("筛选", 210), cls="cream") + c3("y2b", 860, 0, 0, 680, 440, TT("哪些能做", 112) + TT("哪些不能做", 112, "color:#A79C8A"), cls="cream")
  + c3("y2c", 1720, 0, 0, 660, 440, K("筛选的") + TT("标准", 200), cls="cream") + c3("y2d", 2600, 0, 0, 740, 440, K("到底能不能") + TT("给企业<br>带来价值", 138), cls="yel")
  + "".join(gh(x, y, z, 420, 280, .45, 5) for x, y, z in [(-300,-420,-700),(700,-380,-800),(1500,-420,-700),(2500,-380,-800),(3400,-400,-700),(400,380,-900),(2100,360,-900)])
  + "".join(gh(x, 420, 420, 300, 200, .55, 16, cls="fg") for x in [500, 1500, 2350]))
JS["Y2"] = """gsap.set("#s2w",{x:220}); tl.to("#s2w",{x:0,duration:0.8,ease:"power2.out"},T);
tl.to("#s2w",{x:-860,duration:0.95,ease:"power2.inOut"},T+0.72); tl.to("#s2w",{x:-1720,duration:0.95,ease:"power2.inOut"},T+2.45); tl.to("#s2w",{x:-2600,duration:0.95,ease:"power2.inOut"},T+4.42);
tl.fromTo("#s2d",{rotationY:8},{rotationY:-6,duration:D,ease:"none"},T); pat(2,-300,0);"""
EV["Y2"] = {"嗖": [0.95, 2.68, 4.65]}
# Y3 从右往左：往回翻三张真实画面
def ph(id_, x, src, w, h, d, s): return c3(id_, x, 0, 0, w, h + 110, f'<img src="{src}" style="width:{w-28}px;height:{h-14}px" alt=""><div class="cp"><b>{d}</b>{s}</div>', cls="photo")
W["Y3"] = ('<div class="ln" style="width:2300px;transform:translate3d(-2000px,372px,-10px)"></div>' + ph("y3a", 0, "p12.jpg", 720, 540, "2026.12", "讲交付案例") + ph("y3b", -880, "p11.jpg", 720, 540, "2026.11", "中源黑客松") + ph("y3c", -1760, "xh.jpg", 720, 540, "2026.09", "媒体报道")
  + "".join(gh(x, y, z, 420, 280, .45, 5) for x, y, z in [(400,-440,-700),(-500,-420,-800),(-1300,-440,-700),(-2300,-400,-800),(-900,400,-900)]) + "".join(gh(x, 430, 420, 300, 200, .5, 16, cls="fg") for x in [-420, -1250]))
JS["Y3"] = """gsap.set("#s3w",{x:-160}); tl.to("#s3w",{x:0,duration:0.6,ease:"power2.out"},T);
tl.to("#s3w",{x:880,duration:0.9,ease:"power2.inOut"},T+0.55); tl.to("#s3w",{x:1760,duration:0.95,ease:"power2.inOut"},T+1.75); tl.fromTo("#s3d",{rotationY:-8},{rotationY:6,duration:D,ease:"none"},T); pat(3,300,0);"""
EV["Y3"] = {"嗖": [0.78, 1.98]}
# Y4 从上往下
W["Y4"] = ('<div class="ln v" style="height:2000px;transform:translate3d(0px,-420px,-60px)"></div>' + c3("y4k", 0, -430, 0, 560, 170, TT("你只用找到——", 74), cls="ink")
  + c3("y4a", -50, 0, 0, 640, 330, K("01") + TT("最繁琐", 150), rz=-2, cls="cream") + c3("y4b", 50, 440, 0, 740, 330, K("02") + TT("最容易出错", 118), rz=2, cls="cream")
  + c3("y4c", -50, 880, 0, 640, 330, K("03") + TT("最复杂", 150), rz=-2, cls="cream") + c3("y4d", 40, 1330, 60, 680, 350, K("04") + TT("最重复", 170), rz=2, cls="yel")
  + "".join(gh(x, y, z, 380, 260, .45, 5) for x, y, z in [(-620,-300,-700),(640,100,-800),(-640,600,-700),(660,1000,-800),(-600,1500,-700)]) + gh(520, 640, 420, 260, 200, .5, 16, cls="fg") + gh(-520, 1080, 420, 260, 200, .5, 16, cls="fg"))
JS["Y4"] = """gsap.set("#s4w",{y:430}); gsap.set("#s4d",{rotationX:-7}); tl.to("#s4w",{y:0,duration:0.8,ease:"power2.inOut"},T+0.75);
tl.to("#s4w",{y:-440,duration:0.62,ease:"power2.inOut"},T+1.72); tl.to("#s4w",{y:-880,duration:0.55,ease:"power2.inOut"},T+2.48); tl.to("#s4w",{y:-1330,duration:0.6,ease:"power2.inOut"},T+3.03);
tl.to("#s4d",{rotationY:6,duration:D,ease:"none"},T);
tl.fromTo("#s4 .fc.cream, #s4 .fc.yel",{opacity:0.16},{opacity:0.16,duration:0.01},T); on("#y4a",T+0.95); off("#y4a",T+1.8); on("#y4b",T+1.85); off("#y4b",T+2.55); on("#y4c",T+2.6); off("#y4c",T+3.1); on("#y4d",T+3.15); pat(4,0,-280);"""
EV["Y4"] = {"啵": [1.3, 2.1, 2.8, 3.4]}
# Y5 从下往上
W["Y5"] = ('<div class="ln v" style="height:1700px;transform:translate3d(0px,-1500px,-60px)"></div>' + c3("y5a", 0, 0, 0, 700, 340, K("因为还有") + TT("我这样的公司", 98), cls="cream")
  + c3("y5b", 0, -560, 0, 740, 430, K("从最开始") + TT("就一直在<br>做 FDE", 140), cls="cream") + c3("y5c", 0, -1180, 80, 740, 430, K("那你") + TT("不可能<br>较量得过我", 122), cls="yel")
  + "".join(gh(x, y, z, 380, 260, .45, 5) for x, y, z in [(-620,150,-700),(640,-200,-800),(-640,-700,-700),(660,-1100,-800),(-600,-1500,-700)]) + gh(520, -270, 420, 260, 200, .5, 16, cls="fg") + gh(-520, -860, 420, 260, 200, .5, 16, cls="fg"))
JS["Y5"] = """gsap.set("#s5w",{y:-120}); gsap.set("#s5d",{rotationX:7}); tl.to("#s5w",{y:0,duration:0.7,ease:"power2.out"},T);
tl.to("#s5w",{y:560,duration:0.95,ease:"power2.inOut"},T+0.62); tl.to("#s5w",{y:1180,duration:0.95,ease:"power2.inOut"},T+2.62); tl.to("#s5d",{rotationY:-6,duration:D,ease:"none"},T);
tl.fromTo("#y5b, #y5c",{opacity:0.16},{opacity:0.16,duration:0.01},T); off("#y5a",T+0.8); on("#y5b",T+0.9); off("#y5b",T+2.8); on("#y5c",T+2.9); pat(5,0,280);"""
EV["Y5"] = {"嗖": [0.85, 2.85]}
# Y6 渐变换卡
W["Y6"] = (c3("y6z", 0, 0, 0, 800, 560, '<div class="fc lay" id="y6b">' + K("但是") + TT("你有一些文档", 112) + f'<div class="serif" id="y6m" style="font-size:92px;margin-top:34px;line-height:1.2">需要{mk("y6h","及时地更新")}</div></div><div class="fc lay" id="y6a">' + K("让他去维护") + TT("这个成本", 112) + TT("可能会很高", 132, "color:var(--red)") + "</div>", cls="cream")
  + "".join(gh(x, y, z, 420, 280, .5, 5) for x, y, z in [(-520,-420,-600),(560,-360,-700),(620,380,-650),(-600,300,-750)]))
JS["Y6"] = """gsap.set("#s6w",{rotationY:12,rotationX:3}); tl.to("#s6w",{rotationY:-10,duration:D,ease:"sine.inOut"},T);
tl.fromTo("#y6a",{"--p":0},{"--p":145,duration:1.35,ease:"sine.inOut"},T+1.95); tl.fromTo("#y6b",{"--p":0},{"--p":145,duration:1.35,ease:"sine.inOut"},T+1.95);
tl.fromTo("#y6m",{"--p":0},{"--p":145,duration:0.9,ease:"sine.inOut"},T+4.35); mark("#y6h",T+5.05); pat(6,-120,-60);"""
EV["Y6"] = {"哒": [5.05]}
# Y7 推近
bar = lambda w: f'<i class="sk" style="width:{w}px"></i>'
W["Y7"] = (c3("y7a", 0, 0, 0, 820, 900, K("观察 · 企业 × AI") + TT("当企业开始<br>逐渐拥抱 AI", 112) + '<div class="rows">' + bar(690) + bar(560) + f'<div class="serif" style="font-size:60px;line-height:1.3;margin:30px 0">数据，<br>{mk("y7h","需要有人维护")}</div>' + bar(680) + bar(600) + bar(420) + "</div>", cls="cream")
  + "".join(gh(x, y, z, 420, 280, .5, 5) for x, y, z in [(-620,-420,-600),(640,-300,-700),(660,420,-600),(-640,380,-700)]))
JS["Y7"] = """gsap.set("#s7w",{z:-420,y:10,rotationY:-14,rotationX:5}); tl.to("#s7w",{z:-330,rotationY:-9,duration:2.3,ease:"none"},T);
tl.to("#s7w",{z:700,x:172,y:-190,rotationY:-3,rotationX:1,duration:1.15,ease:"power3.inOut"},T+2.2); mark("#y7h",T+3.3); tl.to("#s7w",{z:730,duration:D-3.35,ease:"none"},T+3.35); pat(7,-60,-60);"""
EV["Y7"] = {"嗖": [2.5], "哒": [3.3]}
# Y8 拉远：从 1 个到 100 个
dots = "".join(f'<div class="pp{" me" if i==44 else ""}" id="pp{i}" style="left:{(i%10)*78}px;top:{(i//10)*78}px"><b></b><s></s></div>' for i in range(100))
W["Y8"] = (c3("y8g", 0, 120, 0, 768, 768, dots, cls="bare") + c3("y8t", 0, -360, 60, 800, 150, f'<div class="serif" style="font-size:96px;color:#F5EFE3;text-align:center;white-space:nowrap"><span style="color:var(--y)">100 个</span>实习生理论</div>', cls="bare")
  + "".join(gh(x, y, z, 420, 280, .5, 5) for x, y, z in [(-720,-420,-600),(740,-300,-700),(760,420,-600),(-740,380,-700)]))
JS["Y8"] = """gsap.set("#s8w",{z:1130,x:39,y:-81,rotationY:0}); gsap.set("#y8t",{autoAlpha:0}); tl.to("#s8w",{z:1090,duration:1.1,ease:"none"},T);
tl.to("#s8w",{z:-120,x:0,y:20,rotationY:-10,duration:1.5,ease:"power3.inOut"},T+1.05); tl.fromTo("#y8t",{autoAlpha:0,y:30},{autoAlpha:1,y:0,duration:0.5,ease:"power3.out"},T+2.05);
tl.to("#s8w",{rotationY:9,z:-150,duration:D-2.55,ease:"sine.inOut"},T+2.55);
for(let i=0;i<100;i++){const dx=i%10-4,dy=Math.floor(i/10)-4; tl.to("#pp"+i,{"--on":1,duration:0.3},T+2.6+Math.sqrt(dx*dx+dy*dy)*0.17);} pat(8,60,60);"""
EV["Y8"] = {"嗖": [1.5], "叮": [2.75]}
# Y9 穿越
W["Y9"] = (c3("y9a", 0, 0, 0, 700, 400, K("短期内") + TT("会出现一种", 112), cls="cream") + c3("y9b", -120, -20, -1500, 720, 400, K("一个") + TT("不是那么值钱", 100), cls="cream")
  + c3("y9c", 120, 20, -3000, 720, 400, K("但是又") + TT("非常必然", 146) + '<div class="serif" style="font-size:56px;margin-top:10px">的职位</div>', cls="cream") + c3("y9d", 0, 0, -4500, 800, 420, K("就是") + TT("数据员", 230), cls="yel")
  + "".join(gh(s*(560+40*(i%3)), (-1)**i*(330-60*(i%2)), -500*i-300, 380, 260, .5, 4, ry=-s*35) for i in range(10) for s in (1, -1)))
JS["Y9"] = """const Z9=[["#y9a",1.45,0],["#y9b",2.72,1],["#y9c",3.92,2]]; gsap.set("#s9w",{z:-220});
tl.to("#s9w",{z:40,duration:1.4,ease:"power1.out"},T); tl.to("#s9w",{z:1500,x:120,y:20,duration:0.85,ease:"power2.inOut"},T+1.4); tl.to("#s9w",{z:1580,duration:0.45,ease:"none"},T+2.25);
tl.to("#s9w",{z:3000,x:-120,y:-20,duration:0.85,ease:"power2.inOut"},T+2.7); tl.to("#s9w",{z:3060,duration:0.35,ease:"none"},T+3.55); tl.to("#s9w",{z:4500,x:0,y:0,duration:0.85,ease:"power2.inOut"},T+3.9); tl.to("#s9w",{z:4580,duration:D-4.75,ease:"none"},T+4.75);
tl.to("#y9a",{autoAlpha:0,filter:"blur(14px)",duration:0.3,ease:"none"},T+1.62); tl.to("#y9b",{autoAlpha:0,filter:"blur(14px)",duration:0.3,ease:"none"},T+2.92); tl.to("#y9c",{autoAlpha:0,filter:"blur(14px)",duration:0.3,ease:"none"},T+4.12);
tl.to("#y9b",{opacity:1,duration:0.6},T+1.55); tl.to("#y9c",{opacity:1,duration:0.6},T+2.85); tl.to("#y9d",{opacity:1,duration:0.6},T+4.05); pat(9,0,0,1.25);"""
EV["Y9"] = {"嗖": [1.58, 2.88, 4.08], "咚": [4.62]}
# Y10 甩镜
W["Y10"] = (c3("y10a", 0, 0, 0, 780, 560, K("很多人觉得") + TT("现在时间还没到", 94) + f'<div id="y10l" class="serif" style="font-size:78px;margin-top:40px;line-height:1.25;color:#7A7266">大模型能力<br>还不够强</div>', cls="cream")
  + c3("y10b", 3200, 0, 0, 800, 520, K("我们公司一直有一个观点") + TT("但实际上", 172), cls="yel") + "".join(gh(400*i-500, (-1)**i*(400-40*(i%3)), -600-60*(i%3), 420, 280, .5, 5) for i in range(12)))
JS["Y10"] = """tl.fromTo("#s10d",{rotationY:9},{rotationY:-7,duration:D,ease:"none"},T); gsap.set("#s10w",{x:0}); tl.to("#s10w",{x:-30,duration:3.72,ease:"none"},T); tl.fromTo("#y10l",{autoAlpha:0,y:24},{autoAlpha:1,y:0,duration:0.45,ease:"power3.out"},T+2.13);
tl.to("#s10w",{x:-3240,duration:0.46,ease:"power3.inOut"},T+3.7); tl.to("#s10w",{x:-3200,duration:0.4,ease:"power2.out"},T+4.16);
tl.set("#s10s",{filter:"url(#mb)"},T+3.76); tl.fromTo("#mbg",{attr:{stdDeviation:"0.1 0"}},{attr:{stdDeviation:"70 0"},duration:0.17,ease:"power1.in",immediateRender:false},T+3.76); tl.to("#mbg",{attr:{stdDeviation:"0.1 0"},duration:0.2,ease:"power1.out"},T+3.93); tl.set("#s10s",{filter:"none"},T+4.14);
tl.to("#s10p",{x:-520,duration:0.46,ease:"power3.inOut"},T+3.7);"""
EV["Y10"] = {"啵": [2.13], "嗖": [3.72]}
# Y11 移焦
W["Y11"] = (c3("y11a", -60, -175, -260, 880, 520, K("等到") + TT("大模型能力<br>非常强", 128) + '<div class="serif" style="font-size:66px;margin-top:22px">再入行做 FDE？</div>', cls="cream") + c3("y11b", 95, 190, 170, 740, 250, K("那时候") + TT("已经轮不着你了", 90), rz=-2, cls="yel")
  + "".join(gh(x, y, z, 420, 280, .45, 6) for x, y, z in [(-720,-420,-800),(740,-380,-900),(780,300,-800)]))
JS["Y11"] = """gsap.set("#s11w",{rotationY:9,rotationX:2}); tl.to("#s11w",{rotationY:-8,duration:D,ease:"sine.inOut"},T);
tl.fromTo("#y11b",{filter:"blur(34px) brightness(.72)"},{filter:"blur(0px) brightness(1)",duration:0.62,ease:"power2.inOut"},T+3.86); tl.fromTo("#y11a",{filter:"blur(0px) brightness(1)"},{filter:"blur(11px) brightness(.5)",duration:0.62,ease:"power2.inOut"},T+3.86); pat(11,-90,-40);"""
EV["Y11"] = {"叮": [4.1]}

# 标题卡上的示意图：方框是卡片，黄色是镜头走的方向
AR = {"Y1": '<ellipse cx="150" cy="150" rx="135" ry="52"/><path d="M118 214l-30-14 26-20"/>', "Y2": '<path d="M30 262H270M242 236l28 26-28 26"/>', "Y3": '<path d="M270 262H30M58 236l-28 26 28 26"/>', "Y4": '<path d="M270 40V262M244 234l26 28 26-28"/>', "Y5": '<path d="M270 262V40M244 68l26-28 26 28"/>',
      "Y6": "", "Y7": '<path d="M10 10l54 54M64 30v34H30M290 290l-54-54M236 270v-34h34M290 10l-54 54M236 30v34h34M10 290l54-54M64 270v-34H30"/>', "Y8": '<path d="M64 64L10 10M10 44V10h34M236 236l54 54M290 256v34h-34M236 64l54-54M256 10h34v34M64 236l-54 54M44 290H10v-34"/>',
      "Y9": '<path d="M150 292V150M124 178l26-28 26 28"/><rect x="118" y="112" width="64" height="48" rx="6"/>', "Y10": '<path d="M20 262H280M250 234l30 28-30 28M60 236H190M90 288H200"/>', "Y11": '<circle cx="150" cy="150" r="124" stroke-dasharray="26 18"/>'}
# Z1 把卡片当实物拍：一张有厚度的卡固定在墙前面，卡片、墙、影子在同一个空间里，只有镜头在走。
# 镜头三层：#s1h 手持感 → #s1d 远近 z、左右绕 rotationY、俯仰 rotationX → #s1w 盯着卡片哪一点（x、y 取负）
def slab(w, h, r, n, step, edge):  # 同一个圆角矩形往后叠 n 层，叠出厚度
    return "".join(f'<i class="sl" style="width:{w}px;height:{h}px;border-radius:{r}px;background:{edge};transform:translateZ({-k*step}px)"></i>' for k in range(n, 0, -1))
W["Z1"] = ('<img class="wall" src="wall.png" alt=""><img class="wsh" src="wsh.png" alt=""><div class="z" id="z1c" style="left:-410px;top:-450px;width:820px;height:900px">'
  + slab(820, 900, 30, 12, 3, "linear-gradient(90deg,#DCCDA6 0%,#C4B286 40%,#8A774A 100%)") + '<div class="zf cream"></div><div class="glr"><u id="z1g"></u></div>'
  + '<div class="k" style="left:60px;top:58px">企业 × AI · 新职位</div>'
  + '<div class="zs" style="left:74px;top:160px;width:236px;height:280px"></div><div class="z" style="left:60px;top:140px;width:236px;height:280px;transform:translateZ(30px)">' + slab(236, 280, 22, 9, 3, "linear-gradient(90deg,#EBC04A,#A0780F)")
  + '<div class="av"><svg viewBox="0 0 236 280" width="236" height="280"><circle cx="118" cy="116" r="50" fill="#1B1A18"/><path d="M26 280c0-64 41-98 92-98s92 34 92 98z" fill="#1B1A18"/></svg></div></div>'
  + '<div class="t serif gs" style="left:338px;top:160px;font-size:146px">数据员</div><div class="t serif" style="left:330px;top:148px;font-size:146px;transform:translateZ(24px)">数据员</div>'
  + '<i class="sk" style="left:336px;top:346px;width:404px"></i><i class="sk" style="left:336px;top:392px;width:290px"></i>'
  + '<div class="chp ci" id="z1a" style="left:60px;top:470px;width:352px">不是那么值钱</div><div class="chp cy" id="z1b" style="left:434px;top:470px;width:258px">非常必然</div>'
  + '<i class="dv" style="left:60px;top:606px;width:700px"></i><div class="t serif" style="left:60px;top:650px;font-size:66px;line-height:104px;transform:translateZ(4px)">数据，</div>'
  + '<div class="zs" id="z1s" style="left:262px;top:676px;width:436px;height:104px"></div><div class="z" id="z1k" style="left:246px;top:650px;width:436px;height:104px"><div class="z" id="z1p" style="left:0;top:0;width:436px;height:104px;transform-origin:0 50%">'
  + slab(436, 104, 14, 10, 3, "linear-gradient(90deg,#EBC04A,#A0780F)") + '<div class="kp"></div></div><div class="t serif kt">需要有人维护</div></div>'
  + '<i class="sk" style="left:60px;top:802px;width:610px"></i></div>')
JS["Z1"] = """// 镜头关键点：[秒, 值]，中间用保单调的曲线连起来，走得连贯、不过冲
cam("#s1d","z",[[0,-950],[1.7,-700],[3.0,-60],[3.75,110],[4.85,560],[5.85,590],[7.15,-560],[8.05,-470],[9.2,325],[D,362]],T,D);
cam("#s1d","rotationY",[[0,-31],[1.7,-25],[3.0,-9],[3.75,6],[4.85,3],[5.85,-2],[7.15,28],[8.05,22],[9.2,-3],[D,-9]],T,D);
cam("#s1d","rotationX",[[0,-7],[1.7,-6],[3.0,-2],[4.85,0],[5.85,0],[7.15,6],[8.05,5],[9.2,4],[D,7]],T,D);
cam("#s1w","x",[[0,0],[1.7,0],[3.0,0],[3.75,-20],[4.85,-139],[5.85,-139],[7.15,0],[8.05,0],[9.2,36],[D,36]],T,D);
cam("#s1w","y",[[0,0],[1.7,0],[3.0,-30],[3.75,-20],[4.85,217],[5.85,217],[7.15,0],[8.05,0],[9.2,-252],[D,-252]],T,D);
cam("#z1g","x",[[0,-700],[1.7,-520],[3.75,120],[4.85,0],[5.85,-30],[7.15,820],[8.05,640],[9.2,0],[D,-40]],T,D);
breathe("#s1h",{x:-4},{x:4},4.9,T,D); breathe("#s1h",{y:4},{y:-5},3.7,T,D); breathe("#s1h",{rotationY:-.45},{rotationY:.45},5.3,T,D); breathe("#s1h",{rotationX:.3},{rotationX:-.3},4.3,T,D);
tl.fromTo("#z1a",{opacity:.2,z:1},{opacity:1,z:16,duration:.4,ease:"power3.out"},T+1.95); tl.fromTo("#z1b",{opacity:.2,z:1},{opacity:1,z:22,duration:.4,ease:"power3.out"},T+3.2);
tl.fromTo("#z1p",{scaleX:0},{scaleX:1,duration:.4,ease:"power2.out"},T+9.45); tl.fromTo("#z1k",{z:20},{z:66,duration:.6,ease:"back.out(1.4)"},T+9.45); tl.fromTo("#z1s",{opacity:0},{opacity:1,duration:.4,ease:"power2.out"},T+9.5);"""
EV["Z1"] = {"嗖": [4.2, 8.45], "哒": [9.5]}
ZCSS = """
#s1.dk { background:#0B101B; } #s1s { -webkit-mask-image:none; mask-image:none; } .z, .zf, .zs, .sl, .av, .kp, .kt, .chp, .dv, .glr, #z1c > .t, #z1c > .k, #z1c > .sk { position:absolute; } .z { transform-style:preserve-3d; } #z1c > .sk { margin:0; }
.wall { position:absolute; left:-2600px; top:-2500px; width:2600px; height:3200px; transform-origin:0 0; transform:translateZ(-460px) scale(2); will-change:transform; }
.wsh { position:absolute; left:-516px; top:-516px; width:1312px; height:1394px; transform:translateZ(-456px); will-change:transform; } .sl { will-change:transform; }
#s1 .vig { background:radial-gradient(85% 70% at 50% 42%, rgba(0,0,0,0) 55%, rgba(0,0,0,.45) 100%), linear-gradient(180deg, rgba(7,9,14,0) 50%, rgba(7,9,14,.92) 71%); }
.zf { inset:0; border-radius:30px; } .zf::after { content:""; position:absolute; inset:0; border-radius:30px; background:linear-gradient(125deg, rgba(255,255,255,.4), rgba(255,255,255,0) 38%, rgba(70,48,0,.17)); box-shadow:inset 0 0 0 2px rgba(255,255,255,.55); } #z1c .cream { box-shadow:none; }
.glr { inset:0; border-radius:30px; overflow:hidden; } .glr u { position:absolute; left:120px; top:-200px; width:300px; height:1300px; background:linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.55), rgba(255,255,255,0)); rotate:18deg; }
.zs { border-radius:22px; background:rgba(60,42,6,.3); box-shadow:0 0 26px 8px rgba(60,42,6,.36); } .gs { color:transparent !important; text-shadow:0 0 13px rgba(60,42,6,.6); } .av { inset:0; border-radius:22px; overflow:hidden; background:linear-gradient(150deg,#FFE07A,#FFD23F 55%,#EFBE24); }
.chp { height:88px; line-height:88px; text-align:center; font-size:48px; font-weight:600; border-radius:16px; white-space:nowrap; } .ci { background:#1B1A18; color:#F5EFE3; } .cy { background:var(--y); color:#1B1A18; } .dv { height:4px; border-radius:2px; background:rgba(27,26,24,.16); }
.kp { inset:0; border-radius:14px; background:linear-gradient(150deg,#FFE07A,#FFD23F 60%,#F3C42C); } .kt { left:20px; top:0; font-size:66px; line-height:104px; transform:translateZ(1px); }
"""
def zscene(n, m, T, D, i):
    return f'''<div class="scene dk" id="s{n}"><div class="stg" id="s{n}s"><div class="wd" id="s{n}h"><div class="wd in" id="s{n}d"><div class="wd in" id="s{n}w">{W[m["k"]]}</div></div></div></div><div class="vig"></div>
<div class="pipw"><div class="pip" id="s{n}q"><video id="v{n}" class="clip pv" src="clips/{m["clip"]}" muted playsinline data-start="{T}" data-duration="{D}" data-track-index="{i+1}"></video></div></div></div>'''
def icon(k):
    g = '<defs><linearGradient id="gw"><stop offset=".2" stop-color="#1B1A18" stop-opacity=".95"/><stop offset=".85" stop-color="#1B1A18" stop-opacity="0"/></linearGradient></defs>' if k == "Y6" else ""
    return f'<svg class="ic" viewBox="-6 -6 312 312">{g}<rect x="75" y="95" width="150" height="110" rx="12" fill="{"url(#gw)" if k=="Y6" else "#1B1A18"}" stroke="#1B1A18" stroke-width="{5 if k=="Y6" else 0}"/><g fill="none" stroke="#E0A800" stroke-width="13" stroke-linecap="round" stroke-linejoin="round">{AR[k]}</g></svg>'

H, J, subs, CT = [], [], "", []
for i, m in enumerate(M):
    n = m["k"][1:]; T, D = m["T"], m["D"]
    if m.get("world"): H.append(zscene(n, m, T, D, i))
    else: H.append(f'''<div class="scene tc" id="tc{n}"><div class="paper"></div><div class="tg">{GR[m["g"]]}</div><div class="tn">{m["k"]}</div>{icon(m["k"])}<div class="tt serif">{m["name"]}</div>
<div class="tr" style="top:1010px"><span>专业叫法</span><b>{m["term"]} <em>{m["en"]}</em></b></div><div class="tr" style="top:1090px"><span>怎么走</span><b>{m["how"]}</b></div><div class="tr" style="top:1170px"><span>适合</span><b>{m["use"]}</b></div></div>
<div class="scene dk" id="s{n}"><div class="pat" id="s{n}p">{PAT}</div><div class="stg" id="s{n}s"><div class="wd" id="s{n}d"><div class="wd in" id="s{n}w">{W[m["k"]]}</div></div></div><div class="vig"></div>
<div class="pipw"><div class="pip" id="s{n}q"><video id="v{n}" class="clip pv" src="clips/{m["clip"]}" muted playsinline data-start="{T}" data-duration="{D}" data-track-index="{i+1}"></video></div></div>
<div class="hud"><b>{m["k"]}</b>{m["name"]}<i>{m["term"]}</i></div></div>''')
    if CARD > 1: J.append(f'scene("#tc{n}",{m["C"]:.3f},{T});')
    J.append(f'(function(){{const T={T},D={D}; scene("#s{n}",T,T+D); breathe("#s{n}q",{{y:4}},{{y:-6}},3.3,T,D); breathe("#s{n}q",{{rotation:.5}},{{rotation:-.5}},4.1,T,D);\n' + "".join(f'breathe("#{b}",{{y:-4,rotation:.35}},{{y:4,rotation:-.35}},{2.7+.37*(q%4):.2f},T,D);' for q, b in enumerate(re.findall(r'class="br" id="([^"]+)"', W[m["k"]]))) + "\n" + JS[m["k"]] + "})();")
    for a, b, x in cues(m["ep"], *m["s"]):
        for w in m["hl"]: x = x.replace(w, f'<span class="hl">{w}</span>', 1)
        subs += f'<div class="cue" id="c{len(CT)}">{x}</div>'; CT.append([round(T + a, 3), round(min(T + b, T + D), 3)])
intro = f'<div class="scene" id="intro"><div class="paper"></div><div class="ik">栏目名 · 版式库</div><div class="it serif">运镜小样</div><div class="in"><b>11</b>种</div><div class="is">版式管东西怎么摆<br>运镜管镜头怎么走</div></div>' if INTRO else ""
CSS = f"""
@font-face {{ font-family:"Songti SC"; src:local("STSongti-SC-Black"), local("Songti SC Black"); font-weight:900; }}
@font-face {{ font-family:"Hiragino Sans GB"; src:local("HiraginoSansGB-W6"), local("Hiragino Sans GB W6"); font-weight:600; }}
@font-face {{ font-family:"Hiragino Sans GB"; src:local("HiraginoSansGB-W3"), local("Hiragino Sans GB W3"); font-weight:400; }}
@font-face {{ font-family:"Didot"; src:local("Didot-Bold"), local("Didot Bold"); font-weight:700; }}
* {{ margin:0; padding:0; box-sizing:border-box; }} html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }} body {{ font-family:"Hiragino Sans GB",sans-serif; }}
:root {{ --cream:#F5EFE3; --ink:#1B1A18; --bronze:#8E6A2C; --y:#FFD23F; --red:#D8432E; }} .serif {{ font-family:"Songti SC",serif; font-weight:900; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#0B0F18; }} .scene {{ position:absolute; inset:0; overflow:hidden; opacity:0; visibility:hidden; }}
.dk {{ background:radial-gradient(120% 70% at 80% 10%, rgba(255,210,63,.10) 0%, rgba(255,210,63,0) 55%), radial-gradient(90% 60% at 10% 95%, rgba(95,130,255,.12) 0%, rgba(95,130,255,0) 60%), linear-gradient(180deg,#121826 0%,#0B0F18 60%,#07090E 100%); }}
.paper {{ position:absolute; inset:0; background:{GRAIN}, #EAE2D2; }}
.pat {{ position:absolute; left:-500px; top:-700px; width:2200px; height:3400px; transform-origin:1040px 1310px; }} .pr {{ position:absolute; white-space:nowrap; display:flex; align-items:center; }}
.lk {{ display:inline-flex; align-items:center; gap:28px; margin:0 90px; opacity:.07; }} .pic {{ height:80px; }} .ptx {{ height:64px; }} .pru {{ font-family:Didot,serif; font-weight:700; font-size:96px; line-height:1; margin:0 90px; color:rgba(245,239,227,.075); }}
.stg {{ position:absolute; inset:0; perspective:1400px; perspective-origin:540px 600px; }} .wd {{ position:absolute; left:540px; top:600px; width:0; height:0; transform-style:preserve-3d; }} .wd.in {{ left:0; top:0; }}
/* 边缘渐隐：卡片走到画面边上慢慢淡掉，不硬切 */
.stg {{ --e:0px; -webkit-mask-image:linear-gradient(180deg, transparent 105px, #000 240px, #000 1010px, transparent 1420px), linear-gradient(90deg, transparent 0, #000 var(--e), #000 calc(100% - var(--e)), transparent 100%); -webkit-mask-composite:source-in; mask-image:linear-gradient(180deg, transparent 105px, #000 240px, #000 1010px, transparent 1420px), linear-gradient(90deg, transparent 0, #000 var(--e), #000 calc(100% - var(--e)), transparent 100%); mask-composite:intersect; }}
#s4s, #s5s {{ -webkit-mask-image:linear-gradient(180deg, transparent 140px, #000 190px, #000 1380px, transparent 1470px); mask-image:linear-gradient(180deg, transparent 140px, #000 190px, #000 1380px, transparent 1470px); }}
.c3 {{ position:absolute; left:0; top:0; }} .bf {{ backface-visibility:hidden; }} .br {{ position:absolute; inset:0; }}
.fc {{ position:absolute; inset:0; border-radius:26px; padding:44px 50px; color:var(--ink); display:flex; flex-direction:column; justify-content:center; align-items:flex-start; }}
.cream {{ background:{GRAIN}, var(--cream); box-shadow:0 50px 110px rgba(0,0,0,.55), 0 6px 18px rgba(0,0,0,.35); }} .yel {{ background:var(--y); box-shadow:0 50px 110px rgba(0,0,0,.55), 0 0 90px rgba(255,210,63,.18); }}
.ink {{ color:var(--cream); align-items:center; padding:0; }} .bare {{ padding:0; display:block; }}
.k {{ display:flex; align-items:center; gap:14px; font-size:34px; letter-spacing:.14em; color:var(--bronze); font-weight:600; margin-bottom:14px; white-space:nowrap; }} .k::before {{ content:""; width:44px; height:8px; border-radius:4px; background:var(--y); }} .yel .k {{ color:#6B4E10; }} .yel .k::before {{ background:var(--ink); }}
.t {{ line-height:1.14; white-space:nowrap; }} .gh {{ background:linear-gradient(160deg, rgba(150,170,215,.42), rgba(90,108,150,.22)); border-radius:22px; padding:44px 40px; }} .gh u {{ display:block; height:18px; border-radius:9px; background:rgba(220,230,255,.35); margin-bottom:26px; }} .gh u:nth-child(1) {{ width:45%; }} .gh u:nth-child(3) {{ width:70%; }}
.fg {{ background:rgba(28,36,56,.95); }} .fg u {{ background:rgba(150,170,215,.25); }}
.ln {{ position:absolute; left:0; top:0; height:4px; background:linear-gradient(90deg, rgba(255,210,63,0), rgba(255,210,63,.6) 8%, rgba(255,210,63,.6) 92%, rgba(255,210,63,0)); }} .ln.v {{ width:4px; background:linear-gradient(180deg, rgba(255,210,63,0), rgba(255,210,63,.6) 8%, rgba(255,210,63,.6) 92%, rgba(255,210,63,0)); }}
.photo {{ background:var(--cream); padding:14px; justify-content:flex-start; box-shadow:0 50px 110px rgba(0,0,0,.55); border-radius:18px; }} .photo img {{ display:block; object-fit:cover; object-position:50% 20%; border-radius:8px; }} .cp {{ font-size:40px; font-weight:600; padding:24px 14px 0; white-space:nowrap; }} .cp b {{ font-family:Didot,serif; font-weight:700; color:var(--bronze); margin-right:24px; }}
.mkw {{ position:relative; display:inline-block; z-index:0; isolation:isolate; }} .mk {{ position:absolute; left:-4px; right:-4px; bottom:6%; height:36%; background:var(--y); z-index:-1; transform-origin:0 50%; border-radius:4px; }}
#y6a {{ --p:0; -webkit-mask-image:linear-gradient(100deg, transparent calc(var(--p)*1% - 45%), #000 calc(var(--p)*1%)); mask-image:linear-gradient(100deg, transparent calc(var(--p)*1% - 45%), #000 calc(var(--p)*1%)); }}
#y6b, #y6m {{ --p:0; -webkit-mask-image:linear-gradient(100deg, #000 calc(var(--p)*1% - 45%), transparent calc(var(--p)*1%)); mask-image:linear-gradient(100deg, #000 calc(var(--p)*1% - 45%), transparent calc(var(--p)*1%)); }}
#y9b, #y9c, #y9d {{ opacity:0; }}
.rows {{ margin-top:34px; }} .sk {{ display:block; height:20px; border-radius:10px; background:rgba(27,26,24,.13); margin:22px 0; }}
.pp {{ --on:0; position:absolute; width:66px; height:66px; border-radius:14px; background:rgba(150,170,215,.16); }} .pp b, .pp s {{ position:absolute; left:50%; transform:translateX(-50%); background:color-mix(in srgb, var(--y) calc(var(--on)*100%), #8FA0C8); }} .pp b {{ top:11px; width:20px; height:20px; border-radius:50%; }} .pp s {{ top:35px; width:38px; height:20px; border-radius:19px 19px 6px 6px; }} .pp.me {{ --on:1; }}
.vig {{ position:absolute; inset:0; background:radial-gradient(85% 70% at 50% 42%, rgba(0,0,0,0) 55%, rgba(0,0,0,.5) 100%), linear-gradient(180deg, rgba(7,9,14,0) 52%, rgba(7,9,14,.75) 72%); }}
.pipw {{ position:absolute; left:56px; top:950px; width:300px; height:520px; }} .pip {{ position:absolute; inset:0; border-radius:24px; overflow:hidden; background:#000; box-shadow:0 0 0 6px var(--cream), 0 30px 70px rgba(0,0,0,.5); }} .pv {{ position:absolute; left:0; top:-6px; width:300px; height:533px; object-fit:cover; }}
.hud {{ position:absolute; left:56px; top:96px; display:flex; align-items:center; gap:18px; color:var(--cream); font-size:38px; font-weight:600; }} .hud b {{ font-family:Didot,serif; font-size:44px; color:var(--y); }} .hud i {{ font-style:normal; font-size:28px; color:rgba(245,239,227,.55); }}
.tg {{ position:absolute; left:90px; top:420px; font-size:32px; letter-spacing:.2em; color:var(--bronze); font-weight:600; }} .tn {{ position:absolute; left:82px; top:480px; font-family:Didot,serif; font-weight:700; font-size:250px; line-height:1; color:var(--ink); }} .ic {{ position:absolute; right:110px; top:470px; width:270px; height:270px; overflow:visible; }}
.tt {{ position:absolute; left:84px; top:790px; font-size:140px; line-height:1.1; color:var(--ink); white-space:nowrap; }} .tr {{ position:absolute; left:90px; display:flex; align-items:baseline; white-space:nowrap; }} .tr span {{ width:170px; font-size:30px; color:var(--bronze); font-weight:600; letter-spacing:.08em; }} .tr b {{ font-size:44px; font-weight:600; color:var(--ink); }} .tr em {{ font-style:normal; font-family:Didot,serif; font-size:40px; color:var(--bronze); margin-left:14px; }}
#intro .ik {{ position:absolute; left:0; right:0; top:500px; text-align:center; font-size:32px; letter-spacing:.3em; color:var(--bronze); font-weight:600; }} #intro .it {{ position:absolute; left:0; right:0; top:570px; text-align:center; font-size:190px; line-height:1.1; color:var(--ink); }} #intro .in {{ position:absolute; left:0; right:0; top:800px; text-align:center; font-size:64px; font-weight:600; }} #intro .in b {{ font-family:Didot,serif; font-size:220px; line-height:1; margin-right:14px; }} #intro .is {{ position:absolute; left:0; right:0; top:1080px; text-align:center; font-size:52px; line-height:1.6; font-weight:600; color:#4A453E; }}
#subs {{ position:absolute; left:0; right:0; top:1488px; height:90px; z-index:40; }} .cue {{ position:absolute; left:30px; right:30px; top:0; text-align:center; font-size:56px; font-weight:600; letter-spacing:.02em; color:#fff; opacity:0; visibility:hidden; white-space:nowrap; text-shadow:3px 0 0 #121212,-3px 0 0 #121212,0 3px 0 #121212,0 -3px 0 #121212,2px 2px 0 #121212,-2px 2px 0 #121212,2px -2px 0 #121212,-2px -2px 0 #121212,0 7px 14px rgba(0,0,0,.5); }} .cue .hl {{ color:var(--y); }}
"""
CSS += ZCSS if PART == "Z1" else ""
HEAD = """window.__timelines = window.__timelines || {}; const tl = gsap.timeline({ paused: true });
function scene(s, a, b) { tl.set(s, { autoAlpha: 1 }, a); tl.set(s, { autoAlpha: 0 }, b); }
function mark(s, t) { tl.fromTo(s, { scaleX: 0 }, { scaleX: 1, duration: 0.42, ease: "power2.out" }, t); }
function breathe(s, from, to, p, T, D) { const h = p / 2; tl.fromTo(s, from, Object.assign({}, to, { duration: h, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.ceil(D / h) - 1) }), T); }
gsap.set(".pat", { rotation: -12 });
function on(s, t) { tl.to(s, { opacity: 1, duration: 0.45, ease: "power2.out" }, t); }
function off(s, t) { tl.to(s, { opacity: 0.16, duration: 0.45, ease: "power2.inOut" }, t); }
"""
HEAD += """function spl(K) { const n = K.length, h = [], d = [], m = []; for (let i = 0; i < n - 1; i++) { h[i] = K[i+1][0] - K[i][0]; d[i] = (K[i+1][1] - K[i][1]) / h[i]; }
  m[0] = d[0]; m[n-1] = d[n-2]; for (let i = 1; i < n - 1; i++) { const a = 2 * h[i] + h[i-1], b = h[i] + 2 * h[i-1]; m[i] = d[i-1] * d[i] <= 0 ? 0 : (a + b) / (a / d[i-1] + b / d[i]); }
  return t => { let i = 0; while (i < n - 2 && t > K[i+1][0]) i++; const u = (t - K[i][0]) / h[i], w = 1 - u; return (1 + 2 * u) * w * w * K[i][1] + u * w * w * h[i] * m[i] + u * u * (3 - 2 * u) * K[i+1][1] - u * u * w * h[i] * m[i+1]; }; }
function cam(s, k, K, T, D) { const f = spl(K); tl.fromTo(s, { [k]: 0 }, { [k]: 1000, duration: D, ease: p => f(p * D) / 1000 }, T); }
"""
J = [j.replace("pat(", f'pat(T,D,') for j in J]
HEAD += 'function pat(T, D, n, x, y, s) { tl.fromTo("#s" + n + "p", { x: 0, y: 0, scale: 1 }, { x: x, y: y, scale: s || 1, duration: D, ease: "sine.inOut" }, T); }\n'
PAGE = f"""<!doctype html><html lang="zh-CN" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" /><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920"><svg width="0" height="0" style="position:absolute"><filter id="mb" x="-20%" y="0" width="140%" height="100%"><feGaussianBlur id="mbg" in="SourceGraphic" stdDeviation="0.1 0"/></filter></svg>
{intro}{"".join(H)}<div id="subs">{subs}</div><audio id="voice" src="voice.wav" data-start="0" data-duration="{TOTAL}" data-volume="1"></audio><audio id="sfx" src="sfx.wav" data-start="0" data-duration="{TOTAL}" data-volume="1"></audio></div>
<script>{HEAD}{f'scene("#intro",0,{INTRO});' if INTRO else ""}
{chr(10).join(J)}
{json.dumps(CT)}.forEach(function (c, i) {{ tl.set("#c" + i, {{ autoAlpha: 1 }}, c[0]); tl.set("#c" + i, {{ autoAlpha: 0 }}, c[1] - 0.001); }});
tl.set({{}}, {{}}, {TOTAL}); window.__timelines["main"] = tl;</script></body></html>"""
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(PAGE)
ids = re.findall(r'\bid="([^"]+)"', PAGE); dup = {x for x in ids if ids.count(x) > 1}; assert not dup, dup
SR = 48000; N = int(round(TOTAL * SR)); v = np.zeros((N + SR, 2), np.float32)
for m in M:
    raw = subprocess.run([FF, "-v", "error", "-i", os.path.join(HERE, "clips", m["clip"]), "-t", str(m["D"]), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); f = int(.012 * SR); a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]; i = int(round(m["T"] * SR)); v[i:i + len(a)] += a
with wave.open(os.path.join(OUT, "voice.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(v[:N], -1, 1) * 32767).astype("<i2").tobytes())
E2 = {}
for m in M:
    for k, xs in EV[m["k"]].items(): E2.setdefault(k, []).extend(round(m["T"] + x, 3) for x in xs)
json.dump(E2, open(os.path.join(OUT, "事件.json"), "w", encoding="utf-8"), ensure_ascii=False)
subprocess.run([sys.executable, os.path.join(SHARED, "音效轨.py"), os.path.join(OUT, "事件.json"), str(TOTAL), "-o", os.path.join(OUT, "sfx.wav")], check=True, capture_output=True)
json.dump([{k: m[k] for k in ("k", "name", "T", "D", "C")} for m in M], open(os.path.join(OUT, "时间.json"), "w"), ensure_ascii=False)
print("总长", TOTAL, [(m["k"], m["T"], m["D"]) for m in M])
