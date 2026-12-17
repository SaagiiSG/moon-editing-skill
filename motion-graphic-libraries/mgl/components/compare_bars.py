from .base import Component


class CompareBars(Component):
    type = "compare_bars"
    title = "comment"
    description = ("Dark card: a long grey bar for 'it took me this long' ending in a violet money chip, then a dashed empty bar "
                   "for 'faster', then a comment box where the keyword is typed and sent.")
    needs = ["bars", "two", "three", "money", "cta", "ai_end"]
    demo = {"bars": 0.4, "two": 1.2, "three": 3.0, "money": 4.0, "cta": 5.0, "ai_end": 7.0}
    dark = True
    defaults = {"title": "comment", "tag": "ILLUSTRATIVE", "label1": "надад", "bar1": "2–3 жил", "chip": "мөнгө",
                "label2": "хурдлуулах", "keyword": "AI"}

    def body(self):
        p = self.p
        return ('<div style="padding:40px 48px">'
                f'<div style="font-weight:600;font-size:23px;letter-spacing:.09em;color:#9AA1B2;text-transform:uppercase">{p["label1"]}</div>'
                f'<div style="position:relative;margin-top:12px"><div id="bar1" style="height:58px;border-radius:29px;background:#4B5262;color:#fff;font-weight:800;font-size:30px;display:flex;align-items:center;padding-left:28px;transform-origin:0 50%;width:700px">{p["bar1"]}</div>'
                f'<div id="money" style="position:absolute;left:660px;top:-2px;height:62px;border-radius:31px;background:#5440F0;color:#fff;font-weight:800;font-size:30px;display:flex;align-items:center;padding:0 26px">{p["chip"]}</div></div>'
                f'<div style="margin-top:34px;font-weight:600;font-size:23px;letter-spacing:.09em;color:#9AA1B2;text-transform:uppercase">{p["label2"]}</div>'
                '<div id="bar2" style="margin-top:12px;height:58px;width:290px;border-radius:29px;border:3px dashed #5440F0;transform-origin:0 50%"></div>'
                '<div id="cbox" style="margin-top:56px;border:2px solid #3A3F4C;border-radius:22px;background:#1D2028;padding:26px 30px;display:flex;align-items:center;gap:20px">'
                f'<div style="flex:1;font-weight:700;font-size:54px;color:#F5F6F8;min-height:70px"><span id="ctyp" style="background:#5440F0;padding:0 18px 6px;border-radius:12px;opacity:0">{p["keyword"]}</span>'
                '<span class="caret" id="ccaret" style="height:54px;vertical-align:-8px"></span></div>'
                '<div id="send" style="width:74px;height:74px;border-radius:50%;background:#5440F0;display:flex;align-items:center;justify-content:center">'
                '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg></div></div></div>')

    def timeline(self, ctx):
        T, r3 = ctx.T, ctx.r3
        return [f"tl.from('#bar1',{{scaleX:0,duration:{r3(max(1.0, T['three'] - T['two'] + 1.0))},ease:'power2.inOut'}},{r3(T['two'] - 0.2)});",
                f"tl.from('#money',{{opacity:0,scale:.7,duration:.35,ease:'back.out(2)'}},{r3(T['money'])});",
                f"tl.from('#bar2',{{scaleX:0,duration:.5,ease:'power2.out'}},{r3(T['cta'])});",
                f"tl.from('#cbox',{{opacity:0,y:20,duration:.35,ease:'power3.out'}},{r3(T['cta'] + 0.2)});",
                f"tl.fromTo('#ctyp',{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.25,ease:'back.out(2.4)'}},{r3(T['ai_end'] - 0.1)});",
                f"tl.fromTo('#send',{{scale:1}},{{scale:1.18,duration:.18,ease:'power2.out',yoyo:true,repeat:1}},{r3(T['ai_end'] + 0.35)});"]

    def sfx(self, ctx):
        T = ctx.T
        return [("key", T["ai_end"] - 0.45, -30), ("key", T["ai_end"] - 0.3, -30), ("ding", T["ai_end"] + 0.05, -24)]

    def scenes(self, ctx):
        return [("years", ctx.start, ctx.end)]
