"""The five figures of one published guide: architecture, architecture delta, sequence, swimlane and flowchart."""

from diagram import ACC, INK, MONO, MUTED, PAPER, RULE, SANS, SOFT, WASH, Diagram, esc, han, up4, wrap

def fig1(t):
    d = Diagram("f1", t, 404)
    d.line("M152,160 H208")
    d.above(180, 160, t["f1.l.task"])
    d.line("M368,160 H424")
    d.line("M584,146 H612 Q620,146 620,138 V72 Q620,64 628,64 H656")
    d.line("M584,160 H656")
    d.line("M584,174 H612 Q620,174 620,182 V248 Q620,256 628,256 H656")
    d.line("M800,64 H848")
    d.line("M800,256 H848")
    d.line("M504,276 V188")
    d.beside(504, 232, t["f1.l.opens"], side=-1)
    d.line("M424,304 H368")
    d.above(396, 304, t["f1.l.saves"])
    d.node(24, 132, 128, 56, t["f1.main"], [t["f1.main.sub"]])
    d.node(208, 132, 160, 56, t["f1.sub"], [t["f1.sub.sub"]], tag=t["tag.new"])
    d.node(424, 132, 160, 56, "TuneAgentTools", [t["f1.tools.sub"]], kind="focal", tag=t["tag.new"])
    d.node(656, 36, 144, 56, "TuneAgentClient", [t["f1.client.sub"]], tag=t["tag.new"])
    d.node(656, 132, 144, 56, "ChatMedia", [t["f1.media.sub"]], tag=t["tag.moved"])
    d.node(656, 228, 144, 56, "TuneAgentDisplay", [t["f1.display.sub"]], tag=t["tag.new"])
    d.node(848, 36, 96, 56, "TuneAgent", [t["f1.sa.sub"]], kind="ext")
    d.node(848, 228, 96, 56, t["f1.thread"], [t["f1.thread.sub"]])
    d.node(424, 276, 160, 56, "GatewayWorker", [t["f1.worker.sub"]], tag=t["tag.changed"])
    d.node(208, 276, 160, 56, t["f1.snap"], [t["f1.snap.sub"]], tag=t["tag.new"])
    d.legend([("focal", t["f1.lg.focal"]), ("tag", t["f1.lg.tag"]), ("plain", t["f1.lg.plain"]), ("ext", t["f1.lg.ext"])])
    return d.svg()



def fig2(t):
    d = Diagram("f2", t, 480)
    gy = 48

    def panel(ox, key, after):
        d.zones.append(f'<rect x="{ox}" y="{gy}" width="320" height="360" rx="8" fill="{WASH}" stroke="{RULE}" stroke-width="0.8"/>')
        d.zones.append(d.small(ox, gy - 12, t[key], spacing=0.14, fill=MUTED))
        lines, masks, nodes = d.lines, d.masks, d.nodes
        d.lines, d.masks, d.nodes = [], [], []
        d.line("M96,88 V136")
        d.beside(96, 112, t["f2.l.makes"])
        subs_w = ["WorkerSpec: open, available"] if after else ["WorkerSpec: tools_class, presentation_class"]
        d.node(16, 24, 288, 64, "GatewayWorker", subs_w, tag=t["f2.b.changed"])
        d.node(16, 136, 160, 80, t["f2.gateway"], ["GatewayTools", "GatewayPresentation"], tag=t["f2.b.changed"])
        if after:
            d.line("M248,88 V136")
            d.beside(248, 112, t["f2.l.makes"], side=-1)
            d.line("M96,216 V264")
            d.beside(96, 240, t["f2.l.uses"])
            d.line("M248,216 V264")
            d.beside(248, 240, t["f2.l.uses"], side=-1)
            d.node(192, 136, 112, 80, "TuneAgent", ["TuneAgentTools", "TuneAgentDisplay"], tag=t["f2.b.added"])
            d.node(16, 264, 288, 80, t["f2.parts"], ["ServiceCalls · upload_to_platform", "Display · ChatMedia"], kind="focal", tag=t["f2.b.added"])
        group = f'<g transform="translate({ox} {gy})">' + "".join(d.lines + d.masks + d.nodes) + "</g>"
        d.lines, d.masks, d.nodes = lines, masks, nodes
        d.nodes.append(group)

    panel(16, "f2.before", False)
    panel(624, "f2.after", True)
    d.zones.append(d.small(352, gy - 12, t["f2.changes"], spacing=0.14, fill=MUTED))
    y = gy + 20
    entries = [
        (t["f2.w.changed"], "GatewayWorker", t["f2.e1"]),
        (t["f2.w.changed"], t["f2.gateway"], t["f2.e2"]),
        (t["f2.w.added"], t["f2.parts"], t["f2.e3"]),
        (t["f2.w.added"], "TuneAgent", t["f2.e4"]),
        (t["f2.w.added"], t["f2.e5.obj"], t["f2.e5"]),
    ]
    for word, obj, text in entries:
        d.top.append(d.small(352, y, word, fill=ACC if word == t["f2.w.added"] else MUTED, spacing=0.1))
        d.top.append(d.name(352 + up4(d.small_width(word, 0.1)) + 8, y, obj, anchor="start"))
        size = 12 if han(text) else 11
        for ln in wrap(text, size, 248):
            y += 16
            d.top.append(f'<text x="352" y="{y}" fill="{MUTED}" font-size="{size}" font-family="{SANS}">{esc(ln)}</text>')
        y += 10
        d.top.append(f'<line x1="352" y1="{y}" x2="608" y2="{y}" stroke="{RULE}" stroke-width="0.8"/>')
        y += 20
    assert y - 20 <= gy + 360, ("ledger too tall", y)
    d.legend([("focal", t["f2.lg.focal"]), ("tag", "Δ " + t["f2.lg.changed"]), ("tag", "+ " + t["f2.lg.added"])])
    return d.svg()


def fig3(t):
    d = Diagram("f3", t, 640)
    xs = [96, 288, 480, 672, 864]
    bottom = 572
    for x in xs:
        d.zones.append(f'<line x1="{x}" y1="72" x2="{x}" y2="{bottom}" stroke="{RULE}" stroke-width="1" stroke-dasharray="3,3"/>')
    bars = {1: (112, 544), 2: (148, 508)}
    for i, (a, b) in bars.items():
        d.zones.append(f'<rect x="{xs[i] - 4}" y="{a}" width="8" height="{b - a}" fill="{WASH}" stroke="{MUTED}" stroke-width="0.8"/>')

    def msg(i, j, y, key, kind="muted", dash=False, marker="arrow", at=None):
        def edge(k, towards):
            on = k in bars and bars[k][0] <= y <= bars[k][1]
            return xs[k] + (4 if on else 0) * (1 if towards > xs[k] else -1)

        x1, x2 = edge(i, xs[j]), edge(j, xs[i])
        d.line(f"M{x1},{y} H{x2}", kind, dash, marker, 1.6 if kind == "accent" else 1.2)
        d.above(at if at else (xs[i] + xs[j]) / 2, y, t[key], ACC if kind == "accent" else SOFT)

    msg(0, 1, 112, "f3.m1")
    msg(1, 2, 148, "f3.m2")
    msg(2, 3, 184, "f3.m3")
    msg(3, 4, 220, "f3.m4")
    msg(2, 3, 256, "f3.m5")
    d.zones.append(f'<rect x="656" y="276" width="224" height="96" rx="4" fill="{WASH}" stroke="{RULE}" stroke-width="1"/>')
    d.zones.append(f'<rect x="656" y="276" width="40" height="16" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>')
    d.zones.append(d.small(676, 288, "LOOP", "middle", MUTED, 0.12))
    d.zones.append(d.small(704, 288, t["f3.guard"], fill=MUTED, spacing=0.04))
    msg(3, 4, 328, "f3.m6")
    msg(4, 3, 356, "f3.m7", dash=True)
    msg(3, 0, 400, "f3.m8", dash=True, marker="open", at=384)
    msg(2, 3, 436, "f3.m9")
    msg(3, 0, 472, "f3.m10", kind="accent", at=384)
    msg(2, 1, 508, "f3.m11", dash=True)
    msg(1, 0, 544, "f3.m12", dash=True)
    d.node(24, 24, 144, 48, t["f3.user"], [t["f3.user.sub"]])
    d.node(216, 24, 144, 48, t["f3.main"])
    d.node(408, 24, 144, 48, t["f3.sub"], [t["f3.sub.sub"]])
    d.node(600, 24, 144, 48, t["f3.tools"], [t["f3.tools.sub"]])
    d.node(792, 24, 144, 48, "TuneAgent", [t["f3.sa.sub"]], kind="ext")
    d.legend([("line", t["f3.lg.call"]), ("line-dash", t["f3.lg.ret"]), ("line-dash-open", t["f3.lg.async"]), ("line-accent", t["f3.lg.head"])])
    return d.svg()


def fig4(t):
    d = Diagram("f4", t, 420)
    for y in (40, 136, 248, 344):
        d.zones.append(f'<line x1="24" y1="{y}" x2="936" y2="{y}" stroke="{RULE}" stroke-width="1"/>')
    d.zones.append(f'<line x1="512" y1="24" x2="512" y2="344" stroke="{RULE}" stroke-width="1" stroke-dasharray="4,3"/>')
    for key, y in (("f4.lane.user", 92), ("f4.lane.host", 196), ("f4.lane.sa", 300)):
        d.zones.append(d.small(24, y, t[key], spacing=0.14, fill=INK))
    marks = "".join(
        f'<text x="720" y="{y}" fill="{MUTED}" fill-opacity="0.30" font-size="16" font-family="{SANS if han(t[key]) else MONO}" letter-spacing="0.18em">{esc(t[key])}</text>'
        for key, y in (("f4.lane.user", 94), ("f4.lane.host", 240), ("f4.lane.sa", 302))
    )
    d.zones.append(f'<g aria-hidden="true">{marks}</g>')
    d.zones.append(d.small(136, 30, t["f4.turn1"], spacing=0.14, fill=MUTED))
    d.zones.append(d.small(528, 30, t["f4.turn2"], spacing=0.14, fill=MUTED))
    d.line("M208,116 V164")
    d.line("M208,220 V268")
    d.line("M400,116 V164")
    d.line("M624,116 V164")
    d.line("M472,296 H616 Q624,296 624,288 V220", "accent", width_=1.6)
    d.above(544, 296, t["f4.l.song"], ACC)
    d.line("M696,192 H760")
    d.node(136, 60, 144, 56, t["f4.u1"])
    d.node(328, 60, 144, 56, t["f4.u2"])
    d.node(552, 60, 144, 56, t["f4.u3"])
    d.node(136, 164, 144, 56, t["f4.h4"], [t["f4.h4.sub"]])
    d.node(328, 164, 144, 56, t["f4.h5"], [t["f4.h5.sub"]])
    d.node(552, 164, 144, 56, t["f4.h6"], ["tuneagent_check"], kind="focal")
    d.node(760, 164, 160, 56, t["f4.h7"])
    d.node(136, 268, 336, 56, t["f4.s8"], [t["f4.s8.sub"]])
    d.legend([("focal", t["f4.lg.focal"]), ("line-accent", t["f4.lg.line"])])
    return d.svg()


def fig5(t):
    d = Diagram("f5", t, 452)
    d.line("M384,64 V96")
    d.line("M384,144 V176")
    d.line("M312,216 H200")
    d.above(256, 216, t["f5.l.other"])
    d.line("M456,216 H544")
    d.above(500, 216, t["f5.l.picture"])
    d.line("M384,256 V336")
    d.beside(384, 296, t["f5.l.song"])
    d.line("M688,216 H784")
    d.above(736, 216, t["f5.l.excluded"])
    d.line("M616,256 V352 Q616,360 608,360 H484")
    d.beside(616, 300, t["f5.l.passes"])
    d.node(304, 24, 160, 40, "tuneagent_upload", rx=20)
    d.node(304, 96, 160, 48, t["f5.step"], [t["f5.step.sub"]])
    d.diamond(384, 216, 72, 40, t["f5.d1"])
    d.diamond(616, 216, 72, 40, t["f5.d2"], kind="focal")
    d.node(40, 192, 160, 48, t["f5.refused"], rx=24)
    d.node(784, 192, 160, 48, t["f5.excluded"], [t["f5.excluded.sub"]], rx=24)
    d.node(284, 336, 200, 48, t["f5.join"], rx=24)
    d.legend([("oval", t["f5.lg.oval"]), ("plain", t["f5.lg.rect"]), ("diamond", t["f5.lg.diamond"]), ("focal", t["f5.lg.focal"])])
    return d.svg()


def figures(t):
    return {"f1": fig1(t), "f2": fig2(t), "f3": fig3(t), "f4": fig4(t), "f5": fig5(t)}
