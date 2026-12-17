import subprocess

import numpy as np

from .base import Component


class PageCard(Component):
    type = "page_card"
    title = "page"
    description = ("A profile page: avatar (a still cropped from the A-roll), a Follow button that is tapped and turns into "
                   "Following, and three post tiles that pop in on the words the speaker says.")
    needs = ["where", "page", "post1", "post2", "post3"]
    demo = {"where": 0.4, "page": 1.6, "post1": 3.4, "post2": 4.4, "post3": 5.4}
    tag = ""
    defaults = {"title": "page", "tiles": ["AI-г зөв хэрэглэх", "цэгцтэй хэрэглэх", "usage багасгах"],
                "button": "Follow", "button_done": "Following", "avatar_anchor": "where", "avatar_offset": 0.4}

    def body(self):
        tiles = "".join(
            f'<div id="tile{k}" style="flex:1;height:330px;border:2px solid #E4E7EE;border-radius:20px;padding:24px 22px;background:#F9FAFC;'
            f'display:flex;flex-direction:column;justify-content:flex-end"><div style="font-weight:800;font-size:38px;line-height:1.15;letter-spacing:-.02em">{t}</div></div>'
            for k, t in enumerate(self.p["tiles"], 1))
        return ('<div style="padding:40px 44px"><div style="display:flex;align-items:center;gap:28px">'
                '<div id="avatar" style="width:112px;height:112px;border-radius:50%;overflow:hidden;border:4px solid #5440F0;position:relative;background:#15171C">'
                '<img src="assets/avatar.jpg" style="width:112px;height:112px;display:block"></div>'
                '<div style="flex:1"><div style="height:26px;width:240px;background:#E4E7EE;border-radius:13px"></div>'
                '<div style="height:20px;width:160px;background:#EEF0F5;border-radius:10px;margin-top:14px"></div></div>'
                '<div id="follow" style="position:relative;background:#5440F0;color:#fff;font-weight:800;font-size:34px;padding:16px 36px 20px;border-radius:40px;min-width:190px;text-align:center">'
                f'<span id="f1">{self.p["button"]}</span><span id="f2" style="position:absolute;left:0;right:0;top:16px;opacity:0">{self.p["button_done"]}</span></div></div>'
                f'<div style="display:flex;gap:20px;margin-top:40px">{tiles}</div></div>')

    def prepare(self, ctx):
        """Avatar still = a crop of the A-roll at the anchor (no second video element in a timed card)."""
        t = ctx.T[self.p["avatar_anchor"]] + self.p["avatar_offset"]
        acx, acy = float(np.interp(t, ctx.crop.ts, ctx.crop.cx)), float(np.interp(t, ctx.crop.ts, ctx.crop.cy))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(ctx.proj / "assets/aroll.mp4"), "-frames:v", "1",
                        "-vf", f"crop=720:720:{int(max(0, min(1080 - 720, acx - 360)))}:{int(max(0, acy - 400))},scale=224:224",
                        "-q:v", "3", str(ctx.proj / "assets/avatar.jpg")], check=True)

    def timeline(self, ctx):
        T, r3, s = ctx.T, ctx.r3, ctx.start
        tl = [f"tl.from('#avatar',{{scale:.5,opacity:0,duration:.4,ease:'back.out(1.8)'}},{r3(s + 0.25)});",
              f"tl.to('#follow',{{scale:.92,duration:.1,ease:'power2.in'}},{r3(T['page'] + 0.3)});",
              f"tl.to('#follow',{{scale:1,duration:.2,ease:'back.out(3)'}},{r3(T['page'] + 0.4)});",
              f"tl.to('#follow',{{backgroundColor:'#E4E7EE',color:'#15171C',duration:.2,ease:'none'}},{r3(T['page'] + 0.35)});",
              f"tl.to('#f1',{{opacity:0,duration:.1,ease:'none'}},{r3(T['page'] + 0.35)});",
              f"tl.to('#f2',{{opacity:1,duration:.1,ease:'none'}},{r3(T['page'] + 0.4)});"]
        for n, nm in ((1, "post1"), (2, "post2"), (3, "post3")):
            tl.append(f"tl.from('#tile{n}',{{opacity:0,y:34,scale:.94,duration:.35,ease:'back.out(1.7)'}},{r3(T[nm] - 0.1)});")
        return tl

    def sfx(self, ctx):
        T = ctx.T
        return [("tap", T["page"] + 0.35, -22), ("tick", T["post1"] - 0.05, -27), ("tick", T["post2"] - 0.05, -27),
                ("tick", T["post3"] - 0.05, -27)]

    def scenes(self, ctx):
        return [("page", ctx.start, ctx.end)]
