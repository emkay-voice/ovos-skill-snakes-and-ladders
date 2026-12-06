# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The board: squares 1 to 100 winding up from the bottom left, the ladders
and snakes, and every player's piece with its initial; beside it who plays,
where each one is, and whose turn it is. On your own board only the
pieces and the list are shown. One plain SVG - 800 x 500 lying, 480 x 960
standing."""
from xml.sax.saxutils import escape

from .engine import EMKAY, GOAL, LADDERS, SNAKES

BG = "#12161c"
FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
GOLD = "#ffd23f"
TILES = ["#fde68a", "#bfdbfe", "#bbf7d0", "#fecaca", "#ddd6fe"]
COLOURS = ["#e63946", "#2563eb", "#16a34a", "#f59e0b", "#9333ea", "#0f766e"]
EMKAY_COLOUR = "#111827"


def centre(n, x0, y0, cell):
    r = (n - 1) // 10
    c = (n - 1) % 10 if r % 2 == 0 else 9 - (n - 1) % 10
    return x0 + (c + 0.5) * cell, y0 + (9 - r + 0.5) * cell


def colour(g, k):
    return EMKAY_COLOUR if g["players"][k]["name"] == EMKAY else COLOURS[k % len(COLOURS)]


def _ladder(a, b, x0, y0, cell):
    (x1, y1), (x2, y2) = centre(a, x0, y0, cell), centre(b, x0, y0, cell)
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** 0.5 or 1
    ox, oy = -dy / length * cell * 0.16, dx / length * cell * 0.16
    out = [f'<line x1="{x1 + ox:.1f}" y1="{y1 + oy:.1f}" x2="{x2 + ox:.1f}" y2="{y2 + oy:.1f}" stroke="#7c4a1e" stroke-width="{cell * 0.07:.1f}" stroke-linecap="round"/>',
           f'<line x1="{x1 - ox:.1f}" y1="{y1 - oy:.1f}" x2="{x2 - ox:.1f}" y2="{y2 - oy:.1f}" stroke="#7c4a1e" stroke-width="{cell * 0.07:.1f}" stroke-linecap="round"/>']
    rungs = max(2, int(length / (cell * 0.32)))
    for k in range(1, rungs):
        t = k / rungs
        cx, cy = x1 + dx * t, y1 + dy * t
        out.append(f'<line x1="{cx + ox:.1f}" y1="{cy + oy:.1f}" x2="{cx - ox:.1f}" y2="{cy - oy:.1f}" stroke="#a16207" stroke-width="{cell * 0.05:.1f}"/>')
    return "".join(out)


def _snake(a, b, x0, y0, cell, k):
    (x1, y1), (x2, y2) = centre(a, x0, y0, cell), centre(b, x0, y0, cell)
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** 0.5 or 1
    nx, ny = -dy / length, dx / length
    w = cell * 0.55
    d = (f'M{x1:.1f},{y1:.1f} C{x1 + dx * 0.3 + nx * w:.1f},{y1 + dy * 0.3 + ny * w:.1f} '
         f'{x1 + dx * 0.7 - nx * w:.1f},{y1 + dy * 0.7 - ny * w:.1f} {x2:.1f},{y2:.1f}')
    body = ["#15803d", "#b45309", "#7e22ce", "#be123c"][k % 4]
    return (f'<path d="{d}" fill="none" stroke="{body}" stroke-width="{cell * 0.2:.1f}" stroke-linecap="round" stroke-opacity="0.9"/>'
            f'<path d="{d}" fill="none" stroke="#fef3c7" stroke-width="{cell * 0.05:.1f}" stroke-dasharray="{cell * 0.08:.1f} {cell * 0.14:.1f}" stroke-linecap="round"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{cell * 0.18:.1f}" fill="{body}"/>'
            f'<circle cx="{x1 - cell * 0.06:.1f}" cy="{y1 - cell * 0.05:.1f}" r="{cell * 0.04:.1f}" fill="#fff"/>'
            f'<circle cx="{x1 + cell * 0.06:.1f}" cy="{y1 - cell * 0.05:.1f}" r="{cell * 0.04:.1f}" fill="#fff"/>')


def board(g, x0, y0, size):
    cell = size / 10
    out = [f'<rect x="{x0 - 8}" y="{y0 - 8}" width="{size + 16}" height="{size + 16}" rx="10" fill="#3b2412"/>']
    for n in range(1, GOAL + 1):
        x, y = centre(n, x0, y0, cell)
        out.append(f'<rect x="{x - cell / 2:.1f}" y="{y - cell / 2:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{TILES[(n * 7) % 5]}"/>')
        out.append(f'<text x="{x - cell * 0.44:.1f}" y="{y - cell * 0.2:.1f}" font-size="{cell * 0.26:.0f}" fill="#334155" {FONT}>{n}</text>')
    if not g.get("own"):
        for a, b in LADDERS.items():
            out.append(_ladder(a, b, x0, y0, cell))
        for k, (a, b) in enumerate(SNAKES.items()):
            out.append(_snake(a, b, x0, y0, cell, k))
    here = {}
    for k, p in enumerate(g["players"]):
        if p["pos"] < 1:
            continue
        slot = here.get(p["pos"], 0)
        here[p["pos"]] = slot + 1
        x, y = centre(p["pos"], x0, y0, cell)
        x += (slot % 2 - 0.5) * cell * 0.36 if slot or sum(1 for q in g["players"] if q["pos"] == p["pos"]) > 1 else 0
        y += (slot // 2) * cell * 0.3
        initial = "E" if p["name"] == EMKAY else (p["name"][:1].upper() or "•")
        out.append(f'<circle cx="{x:.1f}" cy="{y + cell * 0.05:.1f}" r="{cell * 0.27:.1f}" fill="{colour(g, k)}" stroke="#fff" stroke-width="2.5"/>'
                   f'<text x="{x:.1f}" y="{y + cell * 0.15:.1f}" text-anchor="middle" font-size="{cell * 0.28:.0f}" font-weight="bold" '
                   f'fill="#fff" {FONT}>{escape(initial)}</text>')
    return "".join(out)


def players(g, words, x, y, w, step):
    p = words.get("panel", {})
    out = []
    for k, pl in enumerate(g["players"]):
        yy = y + k * step
        name = "Emkay" if pl["name"] == EMKAY else (pl["name"] or p.get("you", "You"))
        mark = not g.get("over") and k == g["turn"]
        if mark:
            out.append(f'<rect x="{x - 8}" y="{yy - 26}" width="{w + 16}" height="40" rx="10" fill="{GOLD}" fill-opacity="0.18"/>')
        out.append(f'<circle cx="{x + 14}" cy="{yy - 6}" r="13" fill="{colour(g, k)}" stroke="#fff" stroke-width="2"/>'
                   f'<text x="{x + 40}" y="{yy + 2}" font-size="24" font-weight="bold" fill="#e9edf5" {FONT}>{escape(name)}</text>'
                   f'<text x="{x + w}" y="{yy + 3}" text-anchor="end" font-size="26" font-weight="bold" fill="#e9edf5" {FONT}>{pl["pos"] or "–"}</text>')
    return "".join(out)


def _banner(g, words, x, y, w):
    p = words.get("panel", {})
    if g.get("over"):
        winner = g.get("winner")
        name = "Emkay" if winner == EMKAY else (winner or p.get("you", "You"))
        text, colour_ = p.get("wins", "{name} wins!").format(name=name), GOLD
    elif g.get("last"):
        last = g["last"]
        who = "Emkay" if last["name"] == EMKAY else (last["name"] or p.get("you", "You"))
        text, colour_ = f'{who}: {p.get("rolled", "{n}").format(n=last["roll"])}', "#a9b7d0"
    else:
        text, colour_ = "", "#a9b7d0"
    return (f'<text x="{x + w / 2}" y="{y}" text-anchor="middle" font-size="26" font-weight="bold" fill="{colour_}" '
            f'{FONT}>{escape(text)}</text>')


def compose(g, words, title="SNAKES AND LADDERS", portrait=False):
    def head(x, y, anchor, size):
        return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="bold" letter-spacing="2" '
                f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
    n = len(g["players"])
    if portrait:
        W, H = 480, 960
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head(W / 2, 56, "middle", 28 if len(title) < 20 else 22),
                 board(g, 28, 96, W - 56), players(g, words, 40, 580, W - 80, min(56, 280 / max(1, n))),
                 _banner(g, words, 0, 920, W), "</svg>"]
    else:
        W, H = 800, 500
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', board(g, 22, 22, 456),
                 head(640, 60, "middle", 26 if len(title) < 16 else 19),
                 players(g, words, 512, 130, 256, min(58, 290 / max(1, n))),
                 _banner(g, words, 500, 462, 280), "</svg>"]
    return "".join(parts)
