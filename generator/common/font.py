"""フォントの字形を SVG の path に変える。

<img> で表示する SVG では外部フォントを使えないので、文字はすべて輪郭の path にして埋め込む。
ほかのファイルは font("sans") のように書体の名前から Font を得て使う。
"""
from __future__ import annotations

import sys

from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from common.paths import FONT_DIR

# 書体の名前とファイル。どれも可変フォントで、取得元の URL と sha256 は docs/NOTES.md にある
FONT_FILES = {
    "sans": FONT_DIR / "NotoSansJP[wght].ttf",     # 日本語を含む文字列
    "jost": FONT_DIR / "Jost[wght].ttf",           # 英字だけの名前・ラベル・背景の語
    "mono": FONT_DIR / "JetBrainsMono[wght].ttf",  # シンプル版のタイルの背景の語
}
Q = 2  # 輪郭の座標を Q フォント単位で丸める。大きいほど軽く、粗くなる


class CompactPen(BasePen):
    """字形の輪郭を、相対座標と短縮命令を使った短い path 文字列にするペン。

    fontTools の SVGPathPen に比べて、出力が約 1/5 の長さになる。
    """

    def __init__(self, glyph_set, q: int):
        super().__init__(glyph_set)
        self.q = q
        self.buf: list[str] = []
        self.cur = (0, 0)      # 丸めた後の現在位置
        self.start = (0, 0)
        self.last_cmd = ""

    def _r(self, pt):
        return (round(pt[0] / self.q), round(pt[1] / self.q))

    def _emit(self, cmd: str, nums: list[int]):
        out = ""
        if cmd != self.last_cmd or cmd == "m":
            out += cmd
            need_sep = False
        else:
            need_sep = True  # 同じ命令が続くときは命令文字を省く
        for n in nums:
            s = str(n)
            if need_sep and not s.startswith("-"):
                out += " "
            out += s
            need_sep = True
        self.buf.append(out)
        self.last_cmd = cmd

    def _moveTo(self, pt):
        p = self._r(pt)
        self._emit("m", [p[0] - self.cur[0], p[1] - self.cur[1]])
        self.last_cmd = "m!"  # m の直後の座標は暗黙の l になるので、次は必ず命令文字を書く
        self.cur = self.start = p

    def _lineTo(self, pt):
        p = self._r(pt)
        dx, dy = p[0] - self.cur[0], p[1] - self.cur[1]
        if dx == 0 and dy == 0:
            return
        if dy == 0:
            self._emit("h", [dx])
        elif dx == 0:
            self._emit("v", [dy])
        else:
            self._emit("l", [dx, dy])
        self.cur = p

    def _qCurveToOne(self, p1, p2):
        a, b = self._r(p1), self._r(p2)
        self._emit("q", [a[0] - self.cur[0], a[1] - self.cur[1], b[0] - self.cur[0], b[1] - self.cur[1]])
        self.cur = b

    def _curveToOne(self, p1, p2, p3):
        a, b, c = self._r(p1), self._r(p2), self._r(p3)
        cx, cy = self.cur
        self._emit("c", [a[0] - cx, a[1] - cy, b[0] - cx, b[1] - cy, c[0] - cx, c[1] - cy])
        self.cur = c

    def _closePath(self):
        self.buf.append("z")
        self.last_cmd = "z"
        self.cur = self.start

    def d(self) -> str:
        return "".join(self.buf)


class Font:
    """可変フォントから、指定した太さの字形の送り幅・輪郭・字面を取り出す。

    getGlyphSet(location=...) で、使う字形だけをその太さに補間する。
    """

    def __init__(self, family: str):
        path = FONT_FILES[family]
        if not path.exists():
            sys.exit(f"フォントがありません: {path.name}\n"
                     "  docs/NOTES.md の「フォントの取得」の curl で generator/fonts/ に置いてください。")
        self.tt = TTFont(path)
        self.cmap = self.tt.getBestCmap()
        self.upm = self.tt["head"].unitsPerEm
        self._gs: dict[int, object] = {}
        self._adv: dict[tuple, float] = {}
        self._path: dict[tuple, str] = {}
        self._bounds: dict[tuple, tuple | None] = {}
        self.missing: set[str] = set()

    def glyph_set(self, wght: int):
        if wght not in self._gs:
            self._gs[wght] = self.tt.getGlyphSet(location={"wght": wght})
        return self._gs[wght]

    def gname(self, ch: str) -> str:
        """文字の字形名。フォントに無い文字は記録して .notdef を返す。"""
        g = self.cmap.get(ord(ch))
        if g is None:
            self.missing.add(ch)
            return ".notdef"
        return g

    def advance(self, ch: str, wght: int) -> float:
        """送り幅をフォント単位で返す。"""
        key = (ch, wght)
        if key not in self._adv:
            self._adv[key] = self.glyph_set(wght)[self.gname(ch)].width
        return self._adv[key]

    def path(self, gname: str, wght: int) -> str:
        """字形の輪郭を path の d 属性の文字列で返す。"""
        key = (gname, wght)
        if key not in self._path:
            pen = CompactPen(self.glyph_set(wght), Q)
            self.glyph_set(wght)[gname].draw(pen)
            self._path[key] = pen.d()
        return self._path[key]

    def bounds(self, ch: str, wght: int) -> tuple[float, float, float, float] | None:
        """字面の範囲を左・下・右・上のフォント単位で返す。y は上向き。輪郭の無い字は None。"""
        key = (ch, wght)
        if key not in self._bounds:
            pen = BoundsPen(self.glyph_set(wght))
            self.glyph_set(wght)[self.gname(ch)].draw(pen)
            self._bounds[key] = pen.bounds
        return self._bounds[key]


FONTS: dict[str, Font] = {}


def font(family: str = "sans") -> Font:
    """書体の名前から Font を返す。ファイルは最初に使うときに 1 回だけ読む。"""
    if family not in FONTS:
        FONTS[family] = Font(family)
    return FONTS[family]


def report_missing() -> bool:
    """フォントに無い文字を表示する。無ければ True を返す。"""
    ok = True
    for fam, f in FONTS.items():
        if f.missing:
            ok = False
            print(f"  ! {fam} に無い文字: {''.join(sorted(f.missing))}")
    return ok
