"""攻撃グラフ：ハムスターの例を、事実・規則・結果をつなぐ形で描く。

四角は事実、楕円は規則、ひし形は導かれた結果。README では <details> の中に置く。
枠が攻撃の順に光り、矢印の破線が流れるアニメーションを付ける。
"""
from __future__ import annotations

import math

from common.pixelart import pixel_art, pixel_size
from common.svg import Svg, fmt, run_alone
from common.text import measure

# id、種類、ラベル、中心の x と y、光る順番。種類は fact が事実、rule が規則、derived が導かれた結果、
# goal が最後の結果
NODES = [
    ("A", "fact", "ハムスターが\nケージの中にいる", 200, 60, 0),
    ("B", "fact", "ケージから部屋への\n扉が開いている", 620, 60, 0),
    ("R1", "rule", "脱走する", 410, 200, 1),
    ("P1", "derived", "ハムスターが\n部屋に出られる", 280, 344, 2),
    ("C", "fact", "ひまわりの種が\n部屋にある", 650, 344, 2),
    ("R2", "rule", "食べる", 410, 486, 3),
    ("P2", "goal", "種が\n食べられてしまう", 410, 628, 4),
]
EDGES = [("A", "R1"), ("B", "R1"), ("R1", "P1"), ("P1", "R2"), ("C", "R2"), ("R2", "P2")]
NODE_SIZE = 24
NODE_LH = 32
STEP_DELAY = 0.5   # 光る順番 1 つごとの時間差。単位は秒
TOP = 16           # 図の上の余白
BOTTOM = 16        # 画像の下の余白
SIZE_LEGEND = 22   # 凡例の文字
GRAPH_HAMSTER = (760, 636, 4)  # 添えるハムスターの中心の x と y、1 マスの大きさ px。None なら描かない

# tomocakezombie が描いたハムスターのドット絵。ライトとダークで色を変えず、元の絵の色のまま描く
HAMSTER_PALETTE = {"k": "#000000", "w": "#ffffff", "y": "#f4c44b", "b": "#d5a062", "o": "#e19f56"}
HAMSTER_PIXELS = [
    "......k..........k......",
    ".....kbk........kbk.....",
    "....kbbbk......kbbbk....",
    "....kbbbbkkkkkkbbbbk....",
    ".....kbyyybbbbyyybk.....",
    ".....kyyyybbbbyyyyk.....",
    "....kkyyyyybbyyyyyyk....",
    "....kyyyyyyyyyyyyyyk....",
    "...kyyykkyyyyyykkyyyk...",
    "...kyyykwyyyyyywkyyyk...",
    "...kyyykkyyyyyykkyyyk...",
    "...kyywwwyyyyyywwwyyk...",
    "...kywwwwwwkkwwwwwwyk...",
    "..kyywwwwkkwwkkwwwwyyk..",
    "..kyywwwwwwwwwwwwwwyyk..",
    "..kywwwwwwwwwwwwwwwwyk..",
    ".kyywwwwwwwwwwwwwwwwyyk.",
    ".kyywkkkkwwwwwwkkkkwyyk.",
    ".kyywwyyykwwwwkyyywwyyk.",
    ".kywwwyyykwwwwkyyywwwyk.",
    ".kywwwwkkwwwwwwkkwwwwyk.",
    ".kywwwwwwwwwwwwwwwwwwyk.",
    ".kywwwwwwwwwwwwwwwwwwyk.",
    ".kyywwwwwwwwwwwwwwwwyyk.",
    ".kyywwwwwwwwwwwwwwwwyyk.",
    "..kywwwwwwwwwwwwwwwwyk..",
    "..kywwwwwwwwwwwwwwwwyk..",
    "...kyyywwwwwwwwwwyyyk...",
    "....kkyyyyyyyyyyyykk....",
    "......koook..koook......",
    ".....kooook..kooook.....",
    "......kkkk....kkkk......",
]


def node_shape(kind: str, label: str) -> tuple[float, float]:
    """ラベルの大きさから、図形の半分の幅と高さを返す。"""
    lines = label.split("\n")
    tw = max(measure(s, NODE_SIZE) for s in lines)
    th = len(lines) * NODE_LH
    if kind == "fact":
        return tw / 2 + 26, th / 2 + 18
    if kind == "rule":
        return tw / 2 + 46, th / 2 + 18
    return tw + 24, th + 14  # ひし形は、文字の箱の角が辺に触れない大きさにする


def node_svg(kind: str, cls: str, x: float, cy: float, hw: float, hh: float) -> str:
    if kind == "fact":
        return f'<rect class="{cls}" x="{fmt(x - hw)}" y="{fmt(cy - hh)}" width="{fmt(hw * 2)}" height="{fmt(hh * 2)}" rx="2"/>'
    if kind == "rule":
        return f'<ellipse class="{cls}" cx="{fmt(x)}" cy="{fmt(cy)}" rx="{fmt(hw)}" ry="{fmt(hh)}"/>'
    return (f'<path class="{cls}" d="M{fmt(x)} {fmt(cy - hh)}L{fmt(x + hw)} {fmt(cy)}'
            f'L{fmt(x)} {fmt(cy + hh)}L{fmt(x - hw)} {fmt(cy)}z"/>')


def boundary(kind: str, hw: float, hh: float, dx: float, dy: float) -> float:
    """中心から dx, dy の向きに進んだとき、図形の縁に当たる比率を返す。"""
    if kind == "fact":
        return min(hw / abs(dx) if dx else math.inf, hh / abs(dy) if dy else math.inf)
    if kind == "rule":
        return 1 / math.sqrt((dx / hw) ** 2 + (dy / hh) ** 2)
    return 1 / (abs(dx) / hw + abs(dy) / hh)


def build() -> Svg:
    """図を作る。"""
    by_id = {}
    for nid, kind, label, x, y, step in NODES:
        by_id[nid] = (kind, label, x, y, step, *node_shape(kind, label))
    kinds = {"fact": "事実", "rule": "規則", "derived": "導かれた結果", "goal": "導かれた結果"}
    flat = lambda n: by_id[n][1].replace("\n", "")
    aria = ("攻撃グラフの例。" + "。".join(f"{kinds[by_id[n][0]]}「{flat(n)}」" for n, *_ in NODES)
            + "。" + "。".join(f"「{flat(a)}」から「{flat(b)}」へ" for a, b in EDGES) + "。"
            + ("ハムスターのドット絵。" if GRAPH_HAMSTER else ""))
    svg = Svg("graph", aria)
    svg.defs.append('<marker id="ah" markerWidth="12" markerHeight="12" refX="11" refY="6" orient="auto" '
                    'markerUnits="userSpaceOnUse"><path class="arrow" d="M0 1L12 6L0 11z"/></marker>')
    y0 = TOP

    for a, b in EDGES:  # 矢印は先に描いて、ノードの下に潜らせる
        ka, _, ax, ay, _, ahw, ahh = by_id[a]
        kb, _, bx, by, step, bhw, bhh = by_id[b]
        dx, dy = bx - ax, by - ay
        ta = boundary(ka, ahw, ahh, dx, dy)
        tb = boundary(kb, bhw, bhh, -dx, -dy)
        x1, y1 = ax + dx * ta, ay + dy * ta
        x2, y2 = bx - dx * tb, by - dy * tb
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        x1, y1 = x1 + ux * 4, y1 + uy * 4
        x2, y2 = x2 - ux * 4, y2 - uy * 4
        fx2, fy2 = x2 - ux * 12, y2 - uy * 12  # 流れる破線は矢じりの手前まで
        pts = lambda X1, Y1, X2, Y2: f'x1="{fmt(X1)}" y1="{fmt(Y1 + y0)}" x2="{fmt(X2)}" y2="{fmt(Y2 + y0)}"'
        svg.add(f'<line class="edge" {pts(x1, y1, x2, y2)} marker-end="url(#ah)"/>'
                f'<line class="flow" {pts(x1, y1, fx2, fy2)}/>')

    for nid, kind, label, x, y, step in NODES:
        _, _, _, _, _, hw, hh = by_id[nid]
        cy = y + y0
        cls = {"fact": "fact", "rule": "rulen"}.get(kind, kind)
        svg.add(node_svg(kind, cls, x, cy, hw, hh))
        lines = label.split("\n")
        for i, s in enumerate(lines):
            ly = cy + (i - (len(lines) - 1) / 2) * NODE_LH
            svg.text(s, x, ly, NODE_SIZE, 700 if kind == "goal" else 400,
                     "onac" if kind == "goal" else "t1", anchor="middle", center_y=True)
        # 光る枠はふだん透明で、攻撃の順にノードを光らせて回る
        delay = f'style="animation-delay:{fmt(step * STEP_DELAY)}s"'
        svg.add(node_svg(kind, "hi", x, cy, hw + 3, hh + 3).replace("/>", f" {delay}/>", 1))

    if GRAPH_HAMSTER:  # ゴールの横に小さなハムスターを添える
        hx, hy, cell = GRAPH_HAMSTER
        hw, hh = pixel_size(HAMSTER_PIXELS, cell)
        if hx - hw / 2 < by_id["P2"][2] + by_id["P2"][5] + 8:
            svg.warnings.append("ハムスターがゴールのひし形に近すぎる")
        svg.add(pixel_art(HAMSTER_PIXELS, HAMSTER_PALETTE, hx - hw / 2, hy + y0 - hh / 2, cell))

    y = y0 + max(n[4] + by_id[n[0]][6] for n in NODES) + 44  # 凡例
    lx = 0
    for kind, name in [("fact", "事実"), ("rule", "規則"), ("derived", "導かれた結果")]:
        cy = y + 16
        if kind == "fact":
            svg.add(f'<rect class="fact" x="{lx + 1}" y="{fmt(cy - 11)}" width="30" height="22" rx="2"/>')
        elif kind == "rule":
            svg.add(f'<ellipse class="rulen" cx="{lx + 16}" cy="{fmt(cy)}" rx="15" ry="11"/>')
        else:
            svg.add(f'<path class="derived" d="M{lx + 16} {fmt(cy - 13)}l15 13l-15 13l-15-13z"/>')
        w = svg.text(name, lx + 42, cy, SIZE_LEGEND, 400, "t2", center_y=True)
        lx += 42 + w + 32
    svg.height = math.ceil(y + 32 + BOTTOM)
    return svg


def build_all(offline: bool = False, lang: str = "ja") -> list[Svg]:
    """このファイルが作る画像をすべて返す。英語版はまだ無いので空を返す。"""
    if lang != "ja":
        return []
    return [build()]


if __name__ == "__main__":
    run_alone(build_all)
