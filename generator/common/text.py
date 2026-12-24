"""文字の幅を測り、指定した幅で折り返す。

SVG には折り返しの機能が無いので、1 文字ずつ送り幅を足して改行の位置を自分で決める。
"""
from __future__ import annotations

import re

from common.font import font

# 行頭に来てはいけない文字。来たら前の文字ごと次の行へ送る
NO_START = set("、。，．,.)）」』】〕〉》！？!?ー・：；:;ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ々〜…")
# 行末に来てはいけない文字
NO_END = set("（「『【〔〈《(")
# 英数字の連続は 1 語として分割しない
WORD_RE = re.compile(r"[A-Za-z0-9_+#.\-/'’]+|\s|.", re.S)


def adv_px(c: str, size: float, wght: int, family: str = "sans") -> float:
    """1 文字の送り幅を px で返す。"""
    f = font(family)
    return f.advance(c, wght) * size / f.upm


def measure(s: str, size: float, wght: int = 400, tracking: float = 0, family: str = "sans") -> float:
    """文字列の幅を px で返す。tracking は文字の間に足す字間。"""
    if not s:
        return 0.0
    return sum(adv_px(c, size, wght, family) for c in s) + tracking * (len(s) - 1)


def tokenize(s: str) -> list[str]:
    return WORD_RE.findall(s)


def wrap(s: str, width: float, size: float, wght: int = 400, family: str = "sans",
         tracking: float = 0) -> list[list[str]]:
    """指定した幅で折り返し、行ごとのトークンの列を返す。

    "\\n" は強制改行。tracking は 1 字ごとに足す字間で、1 行に入る字数が変わる。
    """
    lines: list[list[str]] = []
    for para in s.split("\n"):
        cur: list[str] = []
        cur_w = 0.0
        for tok in tokenize(para):
            tw = measure(tok, size, wght, family=family) + tracking * len(tok)
            if cur_w + tw <= width + 0.01 or not cur:
                if not (tok.isspace() and not cur):
                    cur.append(tok)
                    cur_w += tw
                continue
            if tok.isspace():  # 空白の位置で改行するなら空白は捨てる
                lines.append(cur)
                cur, cur_w = [], 0.0
                continue
            nxt = [tok]
            while nxt[0][0] in NO_START and len(cur) > 1:
                nxt.insert(0, cur.pop())
            while cur and cur[-1][-1] in NO_END and len(cur) > 1:
                nxt.insert(0, cur.pop())
            while cur and cur[-1].isspace():
                cur.pop()
            lines.append(cur)
            cur = nxt
            cur_w = measure("".join(cur), size, wght, family=family) + tracking * len("".join(cur))
        while cur and cur[-1].isspace():
            cur.pop()
        lines.append(cur)
    return lines


def baseline_for_center(cy: float, size: float) -> float:
    """行の中心 cy に和文の字面の中心が来るベースラインの y を返す。"""
    return cy + size * 0.38


def ink_box(s: str, size: float, wght: int = 400, tracking: float = 0,
            family: str = "sans") -> tuple[float, float, float, float]:
    """文字列の字面の範囲を左・上・右・下の px で返す。

    書き始めの x とベースラインを 0 とし、y は下向き。送り幅と違い、字の左右の空きや
    ベースラインより下に出る部分も正確に入る。
    """
    f = font(family)
    k = size / f.upm
    x0 = y0 = float("inf")
    x1 = y1 = float("-inf")
    off = 0.0
    for c in s:
        b = f.bounds(c, wght)
        if b:
            xmin, ymin, xmax, ymax = b
            x0, x1 = min(x0, off + xmin * k), max(x1, off + xmax * k)
            y0, y1 = min(y0, -ymax * k), max(y1, -ymin * k)
        off += adv_px(c, size, wght, family) + tracking
    if x0 == float("inf"):
        return 0.0, 0.0, 0.0, 0.0
    return x0, y0, x1, y1
