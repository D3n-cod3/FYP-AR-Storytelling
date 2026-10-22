"""Tiny helpers for writing draw.io (.drawio) files from Python.

Each diagram is built from vertices (boxes, shapes) and edges (arrows) and saved as plain
draw.io XML, so every generated file can still be opened and edited in draw.io.
"""
from pathlib import Path
from xml.sax.saxutils import escape

BLUE_FILL, BLUE_LINE = "#dae8fc", "#6c8ebf"
RED_FILL, RED_LINE = "#f8cecc", "#b85450"
FONT = "fontSize=14;"


def _attr(text):
    """Escape text for an XML attribute; newlines become draw.io line breaks."""
    return escape(str(text), {'"': "&quot;", "\n": "&#xa;"})


class Diagram:
    def __init__(self, name):
        self.name = name
        self.cells = []
        self._next = 2

    def _id(self):
        self._next += 1
        return f"c{self._next}"

    def vertex(self, value, style, x, y, w, h, parent="1"):
        cid = self._id()
        self.cells.append(
            f'<mxCell id="{cid}" value="{_attr(value)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" as="geometry"/></mxCell>'
        )
        return cid

    def edge(self, source, target, value="", style="", parent="1", points=None):
        """An arrow between two cells; draw.io routes it when the file is opened or exported."""
        cid = self._id()
        pts = ""
        if points:
            pts = "<Array as=\"points\">" + "".join(f'<mxPoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in points) + "</Array>"
        self.cells.append(
            f'<mxCell id="{cid}" value="{_attr(value)}" style="{style}" edge="1" parent="{parent}" '
            f'source="{source}" target="{target}"><mxGeometry relative="1" as="geometry">{pts}</mxGeometry></mxCell>'
        )
        return cid

    def line(self, x1, y1, x2, y2, value="", style="", points=None):
        """A free arrow between two points (used for sequence-diagram messages)."""
        cid = self._id()
        pts = ""
        if points:
            pts = "<Array as=\"points\">" + "".join(f'<mxPoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in points) + "</Array>"
        self.cells.append(
            f'<mxCell id="{cid}" value="{_attr(value)}" style="{style}" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1:.0f}" y="{y1:.0f}" as="sourcePoint"/>'
            f'<mxPoint x="{x2:.0f}" y="{y2:.0f}" as="targetPoint"/>{pts}</mxGeometry></mxCell>'
        )
        return cid

    def edge_label(self, edge_id, text, position, dy=-8, dx=0, align=None):
        """A small label at one end of an edge: position -1 = source end, 1 = target end."""
        cid = self._id()
        align = align or ("left" if position < 0 else "right")
        self.cells.append(
            f'<mxCell id="{cid}" value="{_attr(text)}" style="edgeLabel;resizable=0;html=1;align={align};'
            f'verticalAlign=bottom;{FONT}" vertex="1" connectable="0" parent="{edge_id}">'
            f'<mxGeometry x="{position}" relative="1" as="geometry"><mxPoint x="{dx}" y="{dy}" as="offset"/></mxGeometry></mxCell>'
        )

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        body = "\n        ".join(self.cells)
        xml = f"""<mxfile host="Susuyan diagram generator">
  <diagram name="{_attr(self.name)}" id="d1">
    <mxGraphModel grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        {body}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""
        path.write_text(xml, encoding="utf-8")
        return path


# ------------------------------------------------------------------ activity diagrams (swimlanes)
class Activity:
    """Swimlane activity diagram in the old diagrams' style: Actor | System | Database lanes.

    Nodes are placed one per row from top to bottom in the order they are added; pass row=
    to put a node beside an earlier one, and dx= to shift it sideways inside its lane.
    """

    ROW = 110
    TOP = 90

    def __init__(self, title, lanes, widths=None):
        self.d = Diagram(title)
        self.lanes = lanes
        self.widths = widths or [320, 400, 300][: len(lanes)]
        self.lane_x = []
        x = 0
        for w in self.widths:
            self.lane_x.append(x)
            x += w
        self.nodes = {}
        self.pos = {}
        self.flows = []
        self.row = 0
        self.max_row = 0

    def _place(self, key, lane, kind, label, row, dx, w, h):
        if row is None:
            row = self.row
            self.row += 1
        else:
            self.row = max(self.row, row + 1)
        self.max_row = max(self.max_row, row)
        cx = self.lane_x[lane] + self.widths[lane] / 2 + dx
        cy = self.TOP + row * self.ROW + self.ROW / 2
        self.nodes[key] = (kind, label, cx - w / 2, cy - h / 2, w, h)
        self.pos[key] = (lane, row)

    def start(self, key, lane, row=None, dx=0):
        self._place(key, lane, "start", "", row, dx, 44, 44)

    def end(self, key, lane, row=None, dx=0):
        self._place(key, lane, "end", "", row, dx, 50, 50)

    def action(self, key, lane, label, row=None, dx=0, w=200, h=64):
        self._place(key, lane, "action", label, row, dx, w, h)

    def db(self, key, lane, label, row=None, dx=0, w=170):
        self._place(key, lane, "db", label, row, dx, w, 74)

    def decision(self, key, lane, label, row=None, dx=0):
        self._place(key, lane, "decision", label, row, dx, 196, 88)

    def bar(self, key, lane, row=None, dx=0, w=260):
        self._place(key, lane, "bar", "", row, dx, w, 8)

    def flow(self, a, b, label="", exit=None, enter=None, points=None):
        """Arrow from a to b. exit/enter: 'left', 'right', 'top' or 'bottom' (chosen automatically
        when not given). points: optional waypoints, e.g. [(a.x_at(2, 0.97), a.y_at(3))]."""
        self.flows.append((a, b, label, exit, enter, points))

    def x_at(self, lane, frac):
        """Absolute x at a fraction (0..1) across a lane, for waypoints."""
        return self.lane_x[lane] + self.widths[lane] * frac

    def y_at(self, row, frac=0.5):
        """Absolute y at a row (frac 0 = top of the row, 1 = bottom), for waypoints."""
        return self.TOP + (row + frac) * self.ROW

    def _ports(self, a, b):
        (la, ra), (lb, rb) = self.pos[a], self.pos[b]
        if la == lb:
            return ("bottom", "top") if rb > ra else ("top", "bottom")
        facing_out = "right" if lb > la else "left"
        facing_in = "left" if lb > la else "right"
        if ra == rb:
            return facing_out, facing_in
        if rb > ra:
            # System -> user on the next row: sideways first, then down into the top.
            # Database -> System: down first (the System box on the same row is in the way).
            if lb < la and la != 2:
                return "left", "top"
            return "bottom", facing_in
        return "top", facing_in

    def chain(self, *keys):
        for a, b in zip(keys, keys[1:]):
            self.flow(a, b)

    def save(self, path):
        d = self.d
        height = self.TOP + (self.max_row + 1) * self.ROW + 30
        for name, x, w in zip(self.lanes, self.lane_x, self.widths):
            d.vertex("", f"whiteSpace=wrap;strokeWidth=2;fillColor=none;{FONT}", x, 0, w, height)
            d.vertex(name, f"whiteSpace=wrap;strokeWidth=2;{FONT}", x, 0, w, 60)
        styles = {
            "start": "ellipse;fillColor=#000000;strokeColor=#ff0000;",
            "end": "ellipse;shape=doubleEllipse;fillColor=#000000;strokeColor=#ff0000;",
            "action": f"whiteSpace=wrap;strokeWidth=2;{FONT}",
            "db": f"shape=cylinder3;whiteSpace=wrap;boundedLbl=1;backgroundOutline=1;size=12;strokeWidth=2;{FONT}",
            "decision": f"rhombus;whiteSpace=wrap;strokeWidth=2;{FONT}",
            "bar": "fillColor=#000000;strokeColor=none;",
        }
        ids = {}
        for key, (kind, label, x, y, w, h) in self.nodes.items():
            ids[key] = d.vertex(label, styles[kind], x, y, w, h)
        side = {"left": (0, 0.5), "right": (1, 0.5), "top": (0.5, 0), "bottom": (0.5, 1)}
        for a, b, label, exit, enter, points in self.flows:
            auto_exit, auto_enter = self._ports(a, b)
            ex, ey = side[exit or auto_exit]
            nx, ny = side[enter or auto_enter]
            d.edge(ids[a], ids[b], label,
                   f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;"
                   f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;entryX={nx};entryY={ny};entryDx=0;entryDy=0;"
                   f"labelBackgroundColor=#ffffff;{FONT}", points=points)
        return d.save(path)


# ------------------------------------------------------------------ sequence diagrams
class Sequence:
    """Sequence diagram in the old diagrams' style (blue lifelines, alt/opt/loop frames)."""

    STEP = 40
    TOP = 120

    def __init__(self, title, participants, spacing=270):
        """participants: list of (key, label, is_actor)."""
        self.d = Diagram(title)
        self.parts = participants
        self.x = {}
        x = 40
        for i, (key, label, is_actor) in enumerate(participants):
            self.x[key] = x
            next_is_actor = i + 1 < len(participants) and participants[i + 1][2]
            x += (170 if next_is_actor else 280) if is_actor else spacing
        last = participants[-1]
        self.right = self.x[last[0]] + (35 if last[2] else 150)
        self.y = self.TOP
        self.frames = []  # open frames: [kind, guard, y_start, depth, else_ys]
        self.items = []   # deferred drawing commands

    def _cx(self, key):
        return self.x[key] + (17 if self._is_actor(key) else 75)

    def _is_actor(self, key):
        return next(p[2] for p in self.parts if p[0] == key)

    def msg(self, a, b, text):
        self.items.append(("msg", a, b, text, self.y))
        self.y += self.STEP

    def ret(self, a, b, text):
        self.items.append(("ret", a, b, text, self.y))
        self.y += self.STEP

    def self_call(self, a, text):
        self.items.append(("self", a, None, text, self.y))
        self.y += self.STEP + 22

    def frame(self, kind, guard):
        self.y += 10
        self.frames.append([kind, guard, self.y, len(self.frames), []])
        self.y += 52

    def else_(self, guard):
        self.frames[-1][4].append((self.y, guard))
        self.y += 60

    def end(self):
        kind, guard, y0, depth, elses = self.frames.pop()
        self.y += 10
        self.items.append(("frame", kind, guard, y0, self.y, depth, elses))
        self.y += 30

    def save(self, path):
        d = self.d
        bottom = self.y + 30
        d.vertex("", "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;", 0, 0, self.right + 30, bottom + 20)
        left = self.x[self.parts[0][0]] + 50
        right = self.right - 10
        for _, kind, guard, y0, y1, depth, elses in sorted((i for i in self.items if i[0] == "frame"),
                                                           key=lambda i: i[5]):
            fx, fw = left + depth * 12, right - left - depth * 24
            d.vertex(kind, f"shape=umlFrame;dashed=1;pointerEvents=0;strokeColor={BLUE_LINE};height=20;width=30;"
                           f"fillColor={BLUE_FILL};{FONT}", fx, y0, fw, y1 - y0)
            d.vertex(guard, f"text;strokeColor={BLUE_LINE};fillColor={BLUE_FILL};align=center;verticalAlign=middle;"
                            f"whiteSpace=wrap;{FONT}", fx + 30, y0, fw - 30, 22)
            for ey, eguard in elses:
                d.line(fx, ey, fx + fw, ey, "", f"endArrow=none;dashed=1;strokeColor={BLUE_LINE};")
                d.vertex(eguard, f"text;align=center;verticalAlign=middle;{FONT}", fx + fw / 2 - 200, ey + 6, 400, 24)
        for key, label, is_actor in self.parts:
            if is_actor:
                style = ("shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;container=1;participant=umlActor;"
                         "verticalAlign=bottom;labelPosition=center;verticalLabelPosition=top;align=center;size=65;"
                         f"fillColor={BLUE_FILL};strokeColor={BLUE_LINE};{FONT}")
                d.vertex(label, style, self.x[key], 40, 35, bottom - 40)
            else:
                style = (f"shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;container=1;size=65;"
                         f"fillColor={BLUE_FILL};strokeColor={BLUE_LINE};{FONT}")
                d.vertex(label, style, self.x[key], 30, 150, bottom - 30)
        call = f"html=1;verticalAlign=bottom;endArrow=block;endFill=1;strokeColor={BLUE_LINE};{FONT}"
        back = f"html=1;verticalAlign=bottom;endArrow=open;endFill=0;dashed=1;strokeColor={BLUE_LINE};{FONT}"
        for item in self.items:
            if item[0] in ("msg", "ret"):
                _, a, b, text, y = item
                d.line(self._cx(a), y, self._cx(b), y, text, call if item[0] == "msg" else back)
            elif item[0] == "self":
                _, a, _, text, y = item
                x = self._cx(a)
                d.line(x, y, x, y + 22, text, call.replace("verticalAlign=bottom", "align=left;spacingLeft=6"),
                       points=[(x + 40, y), (x + 40, y + 22)])
        return d.save(path)
