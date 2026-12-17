from .base import Component


class Terminal(Component):
    type = "terminal"
    title = "эхлэх"
    description = ("Dark terminal card. An old line is typed, then struck through and greyed, and the new line is typed under it "
                   "with the key word on a violet pill. 'Not this, do that.'")
    needs = ["ny", "start1", "res", "nores", "start2"]
    demo = {"ny": 0.8, "start1": 2.6, "res": 1.4, "nores": 4.0, "start2": 5.2}
    dark = True
    tag = ""
    defaults = {"title": "эхлэх", "old": "Шинэ жилийн зорилго", "a": "зүгээр ", "pill": "сураад", "b": "эхэлчих"}

    def body(self):
        return ('<div style="padding:52px 52px">'
                '<div style="position:relative;display:inline-block;font-weight:700;font-size:58px;color:#9AA1B2;min-height:70px">'
                '<span id="t-res"></span><div id="t-strike" style="position:absolute;left:-10px;right:-10px;top:56%;height:7px;background:#F5F6F8;border-radius:4px"></div></div>'
                '<div id="t-box" style="margin-top:64px;border:2px solid #3A3F4C;border-radius:24px;background:#1D2028;padding:36px 40px 44px;'
                'font-weight:800;font-size:84px;color:#F5F6F8;line-height:1.22;letter-spacing:-.02em;min-height:260px">'
                '<div><span id="t-a"></span><span id="t-pill" style="background:#5440F0;color:#fff;padding:0 18px 8px;border-radius:14px"></span></div>'
                '<div><span id="t-b"></span><span id="t-caret" class="caret" style="height:78px;vertical-align:-10px"></span></div></div></div>')

    def js(self):
        return r"""function typeInto(id,text,t0,dur){const o={p:0},el=document.getElementById(id);
  tl.to(o,{p:1,duration:dur,ease:'none',onUpdate(){el.textContent=text.slice(0,Math.round(o.p*text.length))}},t0)}
"""

    def timeline(self, ctx):
        T, r3, p = ctx.T, ctx.r3, self.p
        return [f"typeInto('t-res','{p['old']}',{r3(T['ny'])},.8);",
                f"typeInto('t-a','{p['a']}',{r3(T['start1'])},.4);",
                f"typeInto('t-pill','{p['pill']}',{r3(T['start1'] + 0.4)},.4);",
                f"typeInto('t-b','{p['b']}',{r3(T['start1'] + 0.8)},.5);",
                f"tl.from('#t-strike',{{scaleX:0,transformOrigin:'0 50%',duration:.3,ease:'power3.out'}},{r3(T['nores'])});",
                f"tl.to('#t-res',{{color:'#6B7283',duration:.3,ease:'none'}},{r3(T['nores'])});",
                f"tl.fromTo('#t-pill',{{scale:1}},{{scale:1.12,duration:.16,ease:'power2.out',yoyo:true,repeat:1}},{r3(T['start2'])});"]

    def sfx(self, ctx):
        T = ctx.T
        return ([("key", T["res"] + 0.06 * k, -30) for k in range(0, 14, 2)]
                + [("key", T["start1"] + 0.07 * k, -30) for k in range(0, 14, 2)])

    def scenes(self, ctx):
        return [("start", ctx.start, ctx.end)]
