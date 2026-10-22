"""Grid layout and gutter routing for box diagrams (class diagram and ERD).

Boxes sit in a grid of rows and columns. Arrows between neighbouring boxes go straight across;
all other arrows travel along the empty gutters between rows and columns, so they never cut
through a box. Arrows sharing a gutter are spread a few pixels apart.
"""
from collections import defaultdict


class Grid:
    def __init__(self, layout, sizes, col_w, gap_x=90, gap_y=110, left=20, top=20):
        """layout: {name: (row, col)}; sizes: {name: height}."""
        self.layout, self.sizes = layout, sizes
        self.col_w, self.gap_x, self.gap_y = col_w, gap_x, gap_y
        rows = max(r for r, _ in layout.values()) + 1
        self.row_h = [max([sizes[n] for n, (r, _) in layout.items() if r == i] or [0]) for i in range(rows)]
        self.row_y = []
        y = top
        for h in self.row_h:
            self.row_y.append(y)
            y += h + gap_y
        self.left = left
        self._used = defaultdict(int)

    def box(self, name):
        r, c = self.layout[name]
        return self.left + c * (self.col_w + self.gap_x), self.row_y[r], self.col_w, self.sizes[name]

    def _spread(self, key, step=9, limit=4):
        """0, +step, -step, +2*step, ... for each new arrow using the same gutter or port."""
        n = self._used[key] % (2 * limit + 1)
        self._used[key] += 1
        return ((n + 1) // 2) * step * (1 if n % 2 else -1)

    def _gutter_below(self, row):
        return self.row_y[row] + self.row_h[row] + self.gap_y / 2

    def _gutter_beside(self, col, side):
        x = self.left + col * (self.col_w + self.gap_x)
        return x - self.gap_x / 2 if side == "left" else x + self.col_w + self.gap_x / 2

    def route(self, a, b):
        """Returns (style fragment with exit/entry ports, waypoints) for an arrow from a to b."""
        (ra, ca), (rb, cb) = self.layout[a], self.layout[b]
        ax, ay, aw, ah = self.box(a)
        bx, by, bw, bh = self.box(b)
        acx, bcx = ax + aw / 2, bx + bw / 2

        def ports(ex, ey, nx, ny):
            return f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;entryX={nx};entryY={ny};entryDx=0;entryDy=0;"

        if ra == rb and abs(ca - cb) == 1:                      # side by side
            y = 0.5 + self._spread(("pair", min(a, b), max(a, b))) / 60
            if cb > ca:
                return ports(1, y, 0, y), None
            return ports(0, y, 1, y), None
        if ca == cb and abs(ra - rb) == 1:                      # directly above / below
            x = 0.5 + self._spread(("vpair", min(a, b), max(a, b))) / 120
            if rb > ra:
                return ports(x, 1, x, 0), None
            return ports(x, 0, x, 1), None
        if abs(ra - rb) == 1:                                   # neighbouring rows: one horizontal gutter
            gy = self._gutter_below(min(ra, rb)) + self._spread(("h", min(ra, rb)))
            sx = acx + self._spread(("col", ca), step=26)
            tx = bcx + self._spread(("col", cb), step=26)
            if rb > ra:
                return ports((sx - ax) / aw, 1, (tx - bx) / bw, 0), [(sx, gy), (tx, gy)]
            return ports((sx - ax) / aw, 0, (tx - bx) / bw, 1), [(sx, gy), (tx, gy)]
        # far apart: horizontal gutter next to a, then the vertical gutter beside b, then into b's side
        if rb > ra:
            gy, exit_y = self._gutter_below(ra), 1
        else:
            gy, exit_y = self._gutter_below(ra - 1) if ra > 0 else self.row_y[0] - self.gap_y / 2, 0
        gy += self._spread(("h", gy))
        side = "left" if cb > ca else "right"
        vx = self._gutter_beside(cb, side) + self._spread(("v", cb, side))
        ty = by + bh / 2 + self._spread(("in", b))
        sx = acx + self._spread(("col", ca), step=26)
        entry_x = 0 if side == "left" else 1
        return ports((sx - ax) / aw, exit_y, entry_x, (ty - by) / bh), [(sx, gy), (vx, gy), (vx, ty)]
