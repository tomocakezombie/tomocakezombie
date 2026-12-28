"""1 枚の SVG を組み立てる Svg クラスと、assets/ への書き出し。

文字は字形ごとに輪郭を <defs> に 1 回だけ置き、<use> で並べる。
render() にテーマの色を渡すと、その色の <style> を付けた SVG 文字列になる。
"""
from __future__ import annotations

import sys
from xml.sax.saxutils import escape

from common.font import Q, font, report_missing
from common.paths import ASSETS_DIRS
from common.text import adv_px, baseline_for_center, ink_box, measure, wrap
from common.theme import ANIM_CSS, THEMES, W, theme_colors, theme_css


def fmt(v: float) -> str:
    """数値を SVG の属性用に短く書く。小数 2 桁までで、末尾の 0 を削る。"""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def fmt_k(v: float) -> str:
    return f"{v:.5f}".rstrip("0").rstrip(".")


def _b36(n: int) -> str:
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    s = ""
    while True:
        s = digits[n % 36] + s
        n //= 36
        if n == 0:
            return s


class Svg:
    """1 枚の SVG。

    name は出力のファイル名 assets/NAME-light.svg と NAME-dark.svg に使い、aria は読み上げ文になる。
    palette に TILE_PALETTES のキーを入れると、その色で描く。
    """

    def __init__(self, name: str, aria: str, width: int = W):
        self.name = name
        self.aria = aria
        self.width = width
        self.height = 0
        self.body: list[str] = []
        self.defs: list[str] = []        # 字形以外の定義。矢印のマーカーや切り抜きなど
        self.glyphs: dict[tuple, str | None] = {}
        self.glyph_d: list[str] = []
        self.uses = 0
        self.warnings: list[str] = []
        self.palette: str | None = None
        self.rating_css = False          # AtCoder のレート色の CSS を入れる
        self.dots_css = False            # 実績のカードの点線の CSS を入れる

    def add(self, s: str):
        self.body.append(s)

    def _gid(self, family: str, wght: int, gname: str) -> str | None:
        key = (family, wght, gname)
        if key not in self.glyphs:
            d = font(family).path(gname, wght)
            if not d:  # 空白など輪郭の無い字形
                self.glyphs[key] = None
            else:
                gid = "g" + _b36(len(self.glyph_d))
                self.glyphs[key] = gid
                self.glyph_d.append(f'<path id="{gid}" d="{d}"/>')
        return self.glyphs[key]

    def run(self, chars: list[tuple[str, float]], x: float, y: float, size: float, wght: int, cls: str,
            family: str = "sans") -> str:
        """文字と x の位置の列を、1 つの <g> にする。y はベースライン。"""
        f = font(family)
        k = size * Q / f.upm  # 輪郭の 1 単位あたりの px
        uses = []
        for ch, off in chars:
            gid = self._gid(family, wght, f.gname(ch))
            if gid is None:
                continue
            ux = round(off / k)
            uses.append(f'<use href="#{gid}"' + (f' x="{ux}"' if ux else "") + "/>")
            self.uses += 1
        if not uses:
            return ""
        return (f'<g class="{cls}" transform="translate({fmt(x)} {fmt(y)}) scale({fmt_k(k)} {fmt_k(-k)})">'
                + "".join(uses) + "</g>")

    def text(self, s: str, x: float, y: float, size: float, wght: int = 400, cls: str = "t1",
             anchor: str = "start", tracking: float = 0, max_w: float | None = None, center_y: bool = False,
             family: str = "sans", clip_ok: bool = False) -> float:
        """1 行の文字列を置き、その幅を返す。

        y はベースラインで、center_y が真なら行の中心になる。max_w を超える幅や、画像の外への
        はみ出しは警告に記録する。clip_ok が真なら画像の外へのはみ出しを許す。
        """
        w = measure(s, size, wght, tracking, family)
        if max_w is not None and w > max_w + 0.5:
            self.warnings.append(f"はみ出し: 「{s}」 幅 {w:.0f}px > {max_w:.0f}px")
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        if not clip_ok and (x < -0.5 or x + w > self.width + 0.5):
            self.warnings.append(f"画像の外にはみ出し: 「{s}」")
        if center_y:
            y = baseline_for_center(y, size)
        chars, off = [], 0.0
        for c in s:
            chars.append((c, off))
            off += adv_px(c, size, wght, family) + tracking
        self.add(self.run(chars, x, y, size, wght, cls, family))
        return w

    def paragraph(self, s: str, x: float, top: float, width: float, size: float, wght: int = 400,
                  cls: str = "t2", lh: float | None = None, family: str = "sans", tracking: float = 0,
                  justify: bool = True) -> float:
        """文字列を width で折り返して置き、次の行の top を返す。

        justify が真なら、最終行以外を両端揃えにする。英文は偽にして左揃えにする。
        """
        lh = lh or size * 1.75
        y = top
        lines = wrap(s, width, size, wght, family, tracking)
        for i, toks in enumerate(lines):
            last = i == len(lines) - 1
            widths = [measure(t, size, wght, family=family) + tracking * len(t) for t in toks]
            natural = sum(widths)
            gap_extra = 0.0
            if justify and not last and len(toks) > 1:
                gap_extra = (width - natural) / (len(toks) - 1)
                if gap_extra > size * 0.3 or gap_extra < 0:  # 詰めすぎ・空きすぎになるなら揃えない
                    gap_extra = 0.0
            if natural > width + 0.5:
                self.warnings.append(f"行あふれ: 「{''.join(toks)}」 {natural:.0f}px > {width:.0f}px")
            chars, off = [], 0.0
            for t, tw in zip(toks, widths):
                for c in t:
                    chars.append((c, off))
                    off += adv_px(c, size, wght, family) + tracking
                off += gap_extra
            self.add(self.run(chars, x, baseline_for_center(y + lh / 2, size), size, wght, cls, family))
            y += lh
        return y

    def mark(self, s: str, right: float, bottom: float, size: float, wght: int, family: str,
             max_w: float | None = None, max_h: float | None = None, cls: str = "tmark") -> tuple:
        """背景の大きな語を、字面の右下の角が right, bottom に来るように置く。

        送り幅ではなく字面で合わせるので、語は切れずに全部見え、右と下の余白がそろう。
        max_w と max_h を渡すと、字面がその中に収まるまで小さくする。size は上限になる。
        戻り値は、使った大きさと字面の左・上・右・下。
        """
        x0, y0, x1, y1 = ink_box(s, size, wght, family=family)
        scale = min(1.0, (max_w / (x1 - x0)) if max_w else 1.0, (max_h / (y1 - y0)) if max_h else 1.0)
        if scale < 1.0:
            size *= scale
            x0, y0, x1, y1 = (v * scale for v in (x0, y0, x1, y1))
        x, y = right - x1, bottom - y1  # 書き始めの x とベースライン
        self.text(s, x, y, size, wght, cls, family=family)
        return size, x + x0, y + y0, right, bottom

    def render(self, t: dict) -> str:
        """色の辞書 t で、SVG の文字列にする。"""
        css = theme_css(t, self.rating_css, self.dots_css) + ANIM_CSS
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{fmt(self.height)}" '
            f'viewBox="0 0 {self.width} {fmt(self.height)}" role="img" '
            f'aria-label="{escape(self.aria, {chr(34): "&quot;"})}">'
            f"<style>{css}</style>"
            f"<defs>{''.join(self.glyph_d)}{''.join(self.defs)}</defs>"
            + "".join(b for b in self.body if b)
            + "</svg>\n"
        )


def write_svgs(svgs: list[Svg], lang: str = "ja") -> tuple[dict[str, str], bool]:
    """Svg をライトとダークの 2 枚ずつ、言語ごとの置き場所に書き出し、サイズと警告を表示する。

    戻り値は、画像の名前から読み上げ文への辞書と、警告が無ければ True。
    """
    out = ASSETS_DIRS[lang]
    out.mkdir(parents=True, exist_ok=True)
    print(f"{'file':<32}{'size':>9}  glyphs  uses")
    ok = True
    alts = {}
    for svg in svgs:
        alts[svg.name] = svg.aria
        for theme in THEMES:
            data = svg.render(theme_colors(theme, svg.palette)).encode("utf-8")
            path = out / f"{svg.name}-{theme}.svg"
            path.write_bytes(data)
            print(f"{path.name:<32}{len(data) / 1024:>7.1f}KB  {len(svg.glyph_d):>6}  {svg.uses:>4}")
        for w in svg.warnings:
            ok = False
            print(f"  ! {svg.name}: {w}")
    if not report_missing():
        ok = False
    return alts, ok


def run_alone(build_all) -> None:
    """images/*.py を単体で実行したときに、その画像だけを全部の言語で書き出す。

    generator/ で uv run python -m images.header のように実行する。--offline を付けると
    AtCoder を取得しない。alt の同期と preview.html の作成は build.py が行う。
    """
    offline = "--offline" in sys.argv[1:]
    ok = all([write_svgs(build_all(offline, lang), lang)[1] for lang in ASSETS_DIRS])
    sys.exit(0 if ok else 1)
