"""ドット絵を SVG の図形にする。

ドット絵は文字列のリストで持つ。1 行が横 1 列のマスで、1 文字が 1 マスになる。
文字ごとの色は palette で決め、palette に無い文字は透明にする。
"""
from __future__ import annotations

from common.svg import fmt


def pixel_art(rows: list[str], palette: dict[str, str], x: float, y: float, cell: float, cls: str = "") -> str:
    """ドット絵を、左上 x, y、1 マス cell px で描く <g> を返す。

    同じ色が横に続くマスは 1 本の長方形にまとめ、同じ色の長方形は 1 つの <path> にまとめる。
    palette の色が "" の文字は fill を書かず、cls で <g> に付けたクラスの色を受け継ぐ。
    """
    paths: dict[str, list[str]] = {}
    for r, line in enumerate(rows):
        c = 0
        while c < len(line):
            ch = line[c]
            n = 1
            while c + n < len(line) and line[c + n] == ch:
                n += 1
            if ch in palette:
                paths.setdefault(ch, []).append(f"M{c} {r}h{n}v1h-{n}z")
            c += n
    body = ""
    for ch, ds in paths.items():
        fill = f' fill="{palette[ch]}"' if palette[ch] else ""
        body += f'<path{fill} d="{"".join(ds)}"/>'
    # マス目の座標のまま描き、translate と scale で位置と大きさを合わせる。
    # crispEdges で、拡大・縮小してもマスの境目がにじまないようにする
    cls_attr = f' class="{cls}"' if cls else ""
    return (f'<g{cls_attr} transform="translate({fmt(x)} {fmt(y)}) scale({fmt(cell)})" '
            f'shape-rendering="crispEdges">{body}</g>')


def pixel_size(rows: list[str], cell: float) -> tuple[float, float]:
    """ドット絵を 1 マス cell px で描いたときの幅と高さを返す。"""
    return max(len(line) for line in rows) * cell, len(rows) * cell
