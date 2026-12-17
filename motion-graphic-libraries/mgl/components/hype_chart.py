import math

from ..theme import annot
from .base import Component

HYPE = "M60,478 C130,476 190,430 235,340 C275,258 300,120 340,108 C385,96 420,250 470,350 C510,430 555,462 620,470 C700,478 780,470 860,466"
SUCC = "M60,500 C200,498 340,470 470,430 C600,385 720,230 860,60"


def succ_pt(x):
    """Point on the 2nd bezier of SUCC at chart-x = x (used to place labels on the violet line)."""
    P = [(470, 430), (600, 385), (720, 230), (860, 60)]
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2
        c = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
        bx = sum(k * px for k, (px, _) in zip(c, P))
        lo, hi = (t, hi) if bx < x else (lo, t)
    by = sum(k * py for k, (_, py) in zip(c, P))
    return round(bx), round(by)


class HypeChart(Component):
    type = "hype_chart"
    title = "AI hype"
    description = ("The persistent object: a grey hype curve that peaks, gets a dated marker, a bubble that pops, then a violet "
                   "line (dotted, then solid) that keeps climbing, ending in chips and a tag. One idea, one chart, the whole story.")
    needs = ["peak", "y2027", "cool", "bubble", "pop", "who", "fall", "skill", "succ", "chip1", "chip2", "amj"]
    demo = {"peak": 1.6, "y2027": 3.2, "cool": 4.2, "bubble": 6.0, "pop": 7.6, "who": 9.4, "fall": 11.4, "skill": 13.0,
            "succ": 14.6, "chip1": 16.4, "chip2": 17.0, "amj": 17.8}
    defaults = {
        "title": "AI hype", "tag": "ILLUSTRATIVE",
        "now": "одоо", "marker": "2027 · 3 сар",
        "labels": {"cool": "hype жоохон буурна", "bub": "нөгөө хөөс", "pop": "хөөс нь хагарлаа",
                   "who": "ямар хүмүүс их мөнгө олох вэ?", "fall": "hype унасан ч", "skill": "skill"},
        "chips": ["career", "business"], "success": "амжилт",
    }

    def body(self):
        p, lb = self.p, self.p["labels"]
        s = '<svg id="ch" width="900" height="586" viewBox="0 0 900 586" fill="none">'
        s += '<defs>'
        for cid in ("h", "s", "d"):
            s += f'<clipPath id="cp-{cid}"><rect id="cr-{cid}" x="0" y="0" width="0" height="586"/></clipPath>'
        s += ('<linearGradient id="gh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DDD8FF" stop-opacity=".75"/>'
              '<stop offset="1" stop-color="#DDD8FF" stop-opacity="0"/></linearGradient></defs>')
        s += '<line x1="40" y1="520" x2="880" y2="520" stroke="#C9CEDA" stroke-width="3"/>'
        for gy in (200, 360):
            s += f'<line x1="40" y1="{gy}" x2="880" y2="{gy}" stroke="#EEF0F5" stroke-width="2"/>'
        s += (f'<g clip-path="url(#cp-h)"><path d="{HYPE} L860,520 L60,520 Z" fill="url(#gh)"/>'
              f'<path d="{HYPE}" stroke="#4B5262" stroke-width="9" stroke-linecap="round"/></g>')
        s += f'<g id="g-dot" clip-path="url(#cp-d)"><path d="{SUCC}" stroke="#5440F0" stroke-width="12" stroke-linecap="round" stroke-dasharray="4 18"/></g>'
        s += f'<g clip-path="url(#cp-s)"><path d="{SUCC}" stroke="#5440F0" stroke-width="12" stroke-linecap="round"/></g>'
        s += ('<g id="g-mark"><line id="mk-line" x1="420" y1="70" x2="420" y2="520" stroke="#5440F0" stroke-width="3" stroke-dasharray="10 9"/>'
              '<g id="mk-tag"><rect x="326" y="534" width="188" height="44" rx="12" fill="#5440F0"/>'
              f'<text x="420" y="565" text-anchor="middle" font-family="Inter" font-weight="800" font-size="26" fill="#fff">{p["marker"]}</text></g></g>')
        s += ('<g id="g-now"><circle cx="340" cy="108" r="30" fill="#5440F0" opacity=".16"/>'
              '<circle id="now-dot" cx="340" cy="108" r="17" fill="#fff" stroke="#5440F0" stroke-width="7"/>'
              '<g id="now-lab"><rect x="372" y="40" width="108" height="44" rx="12" fill="#15171C"/>'
              f'<text x="426" y="71" text-anchor="middle" font-family="Inter" font-weight="800" font-size="26" fill="#fff">{p["now"]}</text></g></g>')
        s += ('<g id="g-bub"><circle cx="340" cy="96" r="82" fill="#DDD8FF" fill-opacity=".55" stroke="#5440F0" stroke-width="5"/>'
              '<path d="M286,70 A60,60 0 0 1 330,32" stroke="#fff" stroke-width="9" stroke-linecap="round" opacity=".95"/></g>')
        s += '<g id="g-burst">'
        for i in range(12):
            a = i * math.pi / 6
            x1, y1, x2, y2 = 340 + math.cos(a) * 74, 96 + math.sin(a) * 74, 340 + math.cos(a) * 118, 96 + math.sin(a) * 118
            s += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#5440F0" stroke-width="7" stroke-linecap="round"/>'
        for k, (px, py, pr) in enumerate(((262, 60, 9), (420, 40, 7), (410, 170, 10), (270, 170, 7), (340, 8, 6))):
            s += f'<circle class="drop" id="dr{k}" cx="{px}" cy="{py}" r="{pr}" fill="#DDD8FF" stroke="#5440F0" stroke-width="4"/>'
        s += '</g>'
        s += annot("an-cool", 500, 150, 250, lb["cool"], 450, 300)
        s += annot("an-bub", 520, 110, 170, lb["bub"], 424, 96)
        s += annot("an-pop", 540, 120, 270, lb["pop"], 470, 330, strong=True)
        s += annot("an-who", 480, 140, 330, lb["who"], 620, 465)
        s += annot("an-fall", 650, 392, 210, lb["fall"], 760, 470)
        sx, sy = succ_pt(650)
        s += annot("an-skill", 560, 160, 190, lb["skill"], sx, sy, strong=True)
        s += '<g id="g-tip"><circle id="tip-c" cx="60" cy="500" r="15" fill="#fff" stroke="#5440F0" stroke-width="7"/></g>'
        for cid, y, txt in (("chip1", 118, p["chips"][0]), ("chip2", 176, p["chips"][1])):
            s += (f'<g id="{cid}"><rect x="660" y="{y}" width="158" height="46" rx="23" fill="#fff" stroke="#5440F0" stroke-width="3"/>'
                  f'<text x="739" y="{y + 32}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="25" fill="#5440F0">{txt}</text></g>')
        s += ('<g id="amj"><rect x="590" y="34" width="150" height="46" rx="12" fill="#5440F0"/>'
              f'<text x="665" y="66" text-anchor="middle" font-family="Inter" font-weight="800" font-size="26" fill="#fff">{p["success"]}</text></g>')
        s += ('<g id="g-brk"><line x1="520" y1="556" x2="860" y2="556" stroke="#15171C" stroke-width="3"/>'
              '<line x1="520" y1="544" x2="520" y2="568" stroke="#15171C" stroke-width="3"/>'
              '<line x1="860" y1="544" x2="860" y2="568" stroke="#15171C" stroke-width="3"/></g>')
        return s + '</svg>'

    def js(self):
        return r"""const E={h:$('#cr-h'),s:$('#cr-s'),d:$('#cr-d'),tip:$('#tip-c')};
const P={h:0,s:60,d:0};
function succPt(x){const A=[[60,500],[200,498],[340,470],[470,430]],B=[[470,430],[600,385],[720,230],[860,60]],p=x<=470?A:B;
  let lo=0,hi=1,t=0,c;for(let i=0;i<40;i++){t=(lo+hi)/2;c=[(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3];
    const bx=c[0]*p[0][0]+c[1]*p[1][0]+c[2]*p[2][0]+c[3]*p[3][0];if(bx<x)lo=t;else hi=t}
  return [c[0]*p[0][0]+c[1]*p[1][0]+c[2]*p[2][0]+c[3]*p[3][0],c[0]*p[0][1]+c[1]*p[1][1]+c[2]*p[2][1]+c[3]*p[3][1]]}
function upH(){E.h.setAttribute('width',P.h)}
function upD(){E.d.setAttribute('width',P.d)}
function upS(){E.s.setAttribute('width',P.s);const q=succPt(P.s);E.tip.setAttribute('cx',q[0]);E.tip.setAttribute('cy',q[1])}
"""

    def timeline(self, ctx):
        T, r3, tl = ctx.T, ctx.r3, []
        land = r3(max(1.8, T["peak"] + 0.1))
        tl.append(f"tl.to(P,{{h:352,duration:{r3(land - 0.6)},ease:'power1.inOut',onUpdate:upH}},.6);")
        tl.append(f"tl.from('#g-now',{{opacity:0,scale:.3,svgOrigin:'340 108',duration:.4,ease:'back.out(2)'}},{land});")
        tl.append(f"tl.from('#now-lab',{{opacity:0,x:-14,duration:.3,ease:'power2.out'}},{r3(land + 0.15)});")
        tl.append(f"tl.from('#mk-line',{{opacity:0,scaleY:0,svgOrigin:'420 70',duration:.45,ease:'power2.out'}},{r3(T['y2027'])});")
        tl.append(f"tl.from('#mk-tag',{{opacity:0,y:14,duration:.3,ease:'back.out(2)'}},{r3(T['y2027'] + 0.3)});")
        tl.append(f"tl.to(P,{{h:470,duration:{r3(max(0.9, T['bubble'] - T['cool'] - 0.2))},ease:'power1.inOut',onUpdate:upH}},{r3(T['cool'] - 0.2)});")
        tl.append(f"tl.from('#an-cool',{{opacity:0,x:16,duration:.3,ease:'power3.out'}},{r3(T['cool'])});")
        tl.append(f"tl.to('#an-cool,#now-lab',{{opacity:0,duration:.2,ease:'none'}},{r3(T['bubble'] - 0.1)});")
        tl.append(f"tl.from('#g-bub',{{opacity:0,scale:.25,svgOrigin:'340 96',duration:.5,ease:'back.out(1.5)'}},{r3(T['bubble'])});")
        tl.append(f"tl.from('#an-bub',{{opacity:0,x:16,duration:.3,ease:'power3.out'}},{r3(T['bubble'] + 0.15)});")
        tp = r3(T["pop"] + 0.05)
        tl.append(f"tl.to('#an-bub',{{opacity:0,duration:.15,ease:'none'}},{r3(tp - 0.1)});")
        tl.append(f"tl.to('#g-bub',{{scale:1.35,opacity:0,svgOrigin:'340 96',duration:.14,ease:'power2.out'}},{tp});")
        tl.append(f"tl.from('#g-burst',{{opacity:0,scale:.55,svgOrigin:'340 96',duration:.12,ease:'power2.out'}},{tp});")
        tl.append(f"tl.to('#g-burst',{{opacity:0,scale:1.3,svgOrigin:'340 96',duration:.4,ease:'power2.out'}},{r3(tp + 0.12)});")
        tl.append(f"tl.to('.drop',{{x:(i)=>[-34,38,30,-28,2][i],y:(i)=>[-26,-32,34,30,-40][i],duration:.5,ease:'power2.out'}},{tp});")
        tl.append(f"tl.from('#an-pop',{{opacity:0,scale:.85,svgOrigin:'675 146',duration:.3,ease:'back.out(2)'}},{r3(tp + 0.05)});")
        tl.append(f"tl.to(P,{{h:860,duration:1.3,ease:'power2.inOut',onUpdate:upH}},{r3(tp + 0.25)});")
        tl.append(f"tl.to('#an-pop',{{opacity:0,duration:.2,ease:'none'}},{r3(T['who'] - 0.1)});")
        tl.append(f"tl.from('#an-who',{{opacity:0,x:16,duration:.3,ease:'power3.out'}},{r3(T['who'])});")
        tl.append(f"tl.to(P,{{d:420,duration:{r3(max(1.2, T['fall'] - T['who'] - 0.3))},ease:'power1.inOut',onUpdate:upD}},{r3(T['who'])});")
        tl.append(f"tl.to('#an-who',{{opacity:0,duration:.2,ease:'none'}},{r3(T['fall'] - 0.1)});")
        tl.append(f"tl.from('#an-fall',{{opacity:0,x:16,duration:.3,ease:'power3.out'}},{r3(T['fall'])});")
        tl.append(f"tl.from('#g-tip',{{opacity:0,duration:.2,ease:'none'}},{r3(T['fall'])});")
        sk_end = r3(T["skill"] + 0.3)
        tl.append(f"tl.to(P,{{s:650,duration:{r3(sk_end - T['fall'])},ease:'power1.inOut',onUpdate:upS}},{r3(T['fall'])});")
        tl.append(f"tl.to('#g-dot',{{opacity:0,duration:.6,ease:'none'}},{r3(T['fall'] + 0.3)});")
        tl.append(f"tl.from('#an-skill',{{opacity:0,scale:.85,svgOrigin:'655 186',duration:.3,ease:'back.out(2)'}},{r3(T['skill'])});")
        tl.append(f"tl.to(P,{{s:720,duration:{r3(max(0.3, T['succ'] - sk_end))},ease:'none',onUpdate:upS}},{sk_end});")
        tl.append(f"tl.to('#an-fall,#an-skill',{{opacity:0,duration:.25,ease:'none'}},{r3(T['succ'])});")
        tl.append(f"tl.to(P,{{s:860,duration:1.7,ease:'power2.inOut',onUpdate:upS}},{r3(T['succ'])});")
        tl.append(f"tl.from('#g-brk',{{opacity:0,scaleX:0,svgOrigin:'520 556',duration:.9,ease:'power2.out'}},{r3(T['succ'] + 0.3)});")
        tl.append(f"tl.from('#chip1',{{opacity:0,scale:.7,svgOrigin:'739 141',duration:.3,ease:'back.out(2)'}},{r3(T['chip1'])});")
        tl.append(f"tl.from('#chip2',{{opacity:0,scale:.7,svgOrigin:'739 199',duration:.3,ease:'back.out(2)'}},{r3(T['chip2'])});")
        tl.append(f"tl.from('#amj',{{opacity:0,scale:.7,svgOrigin:'665 57',duration:.35,ease:'back.out(2)'}},{r3(T['amj'])});")
        return tl

    def sfx(self, ctx):
        T = ctx.T
        return [("pop", ctx.fr(T["pop"] + 0.04), -20), ("tick", T["y2027"] + 0.15, -27), ("tick", T["chip1"], -26),
                ("tick", T["chip2"], -26), ("tick", T["amj"] + 0.1, -25)]

    def scenes(self, ctx):
        T, tp = ctx.T, ctx.r3(ctx.T["pop"] + 0.05)
        return [("peak", 0, T["y2027"]), ("2027", T["y2027"], T["bubble"]), ("bubble", T["bubble"], tp), ("pop", tp, T["who"]),
                ("who", T["who"], T["fall"]), ("skill", T["fall"], T["succ"]), ("success", T["succ"], ctx.end)]
