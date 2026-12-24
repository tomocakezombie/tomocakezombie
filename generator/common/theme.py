"""寸法・書体・配色・CSS と、コントラストの確認。

SVG の図形はライトとダークで同じで、<style> の色だけが変わる。
色は THEMES にまとめ、カードごとの色は TILE_PALETTES で上書きする。
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# 寸法
# ---------------------------------------------------------------------------
W = 840          # 全幅の画像の横幅。GitHub の README の本文幅に合わせる
SIZE_KICKER = 18  # カードの左上の英字ラベル

# ---------------------------------------------------------------------------
# 英字だけの文字列に使う書体。日本語を含む文字列は Noto Sans JP の "sans" で描く
# ---------------------------------------------------------------------------
NAME_FONT = ("jost", 500, 98, 0)  # ヘッダーの名前：書体、太さ、大きさ px、字間 px
LABEL_FONT = ("jost", 600)        # 英字ラベル：書体、太さ
LABEL_SPREAD = 1.3                # 英字ラベルの字間の倍率。各画像の字間にかける
MARK_FONT = ("jost", 700)         # 背景の大きな語：書体、太さ。薄い色でも形が残る太さにする

# ---------------------------------------------------------------------------
# 配色。キー名は theme_css() で CSS のクラスに対応づける
#   page       下に来る GitHub の地。SVG の背景は透明
#   rule       細い罫線。rule_op で透過する
#   accent     線と小さな面。accent_ink はアクセント色の文字、link はリンク風の文字
#   tile       カードの面。tile_mark は背景に敷く大きな語で、面とごく近い色
#   atcoder    AtCoder のレート色：下限、名前、色。公式色が読みにくいものは明るさを変えてある
# ---------------------------------------------------------------------------
THEMES = {
    "light": {
        "page": "#ffffff",
        "t1": "#1e3932", "t2": "#2d4741", "t3": "#5c6e68",
        "rule": "#1e3932", "rule_op": .2,
        "accent": "#00754a", "accent_ink": "#00754a", "link": "#00754a",
        "accent_soft": "#e6f2ec", "on_accent": "#ffffff",
        "tile": "#eef6f2", "tile_mark": "#dcebe4",
        "band_op": .10,
        "atcoder": [(0, "灰", "#808080"), (400, "茶", "#804000"), (800, "緑", "#008000"),
                    (1200, "水", "#008b8b"), (1600, "青", "#0000ff"), (2000, "黄", "#8a8a00"),
                    (2400, "橙", "#c45f00"), (2800, "赤", "#ff0000")],
    },
    "dark": {
        "page": "#0d1117",
        "t1": "#f2f0eb", "t2": "#dcd8cf", "t3": "#a7a39a",
        "rule": "#f2f0eb", "rule_op": .2,
        "accent": "#4fb88a", "accent_ink": "#4fb88a", "link": "#4fb88a",
        "accent_soft": "#132a21", "on_accent": "#0d1117",
        "tile": "#12211c", "tile_mark": "#1a2f27",
        "band_op": .16,
        "atcoder": [(0, "灰", "#a0a0a0"), (400, "茶", "#c2834e"), (800, "緑", "#3fb950"),
                    (1200, "水", "#00c0c0"), (1600, "青", "#6f8dff"), (2000, "黄", "#c0c000"),
                    (2400, "橙", "#ff8000"), (2800, "赤", "#ff0000")],
    },
}

# カードごとの色。Svg.palette にキーを入れると、その画像でだけ THEMES の同じキーを上書きする
#   btn_fill と btn_arrow は右下の矢印の丸の面と矢印の色。無ければ tile と accent を使う
#   game    ゲーム版のポートフォリオ。サイトの紺・青・水色・黄から作る
#   simple  シンプル版のポートフォリオ。サイトの白黒から作る
#   skills  技術・研究・実績のカード。灰色寄りの青
#   atcoder AtCoder のカード。薄い灰色で、レートの色は線や点だけに使う
TILE_PALETTES = {
    "game": {
        "light": {"tile": "#e8f3fa", "tile_mark": "#d8e9f4",
                  "t1": "#1b2a4a", "t2": "#2b3d61", "t3": "#4a5d7e", "accent_ink": "#1d6f99",
                  "accent": "#1b2a4a", "btn_fill": "#1b2a4a", "btn_arrow": "#ffd84a"},
        "dark": {"tile": "#1b2a4a", "tile_mark": "#22345a",
                 "t1": "#f4fbff", "t2": "#d5e4f0", "t3": "#a6b8cf", "accent_ink": "#51b9e3",
                 "accent": "#51b9e3", "btn_fill": "#1b2a4a", "btn_arrow": "#ffd84a"},
    },
    "simple": {
        "light": {"tile": "#f5f5f5", "tile_mark": "#e5e5e5",
                  "t1": "#111111", "t2": "#333333", "t3": "#595959", "accent_ink": "#595959",
                  "accent": "#111111"},
        "dark": {"tile": "#1c1c1c", "tile_mark": "#262626",
                 "t1": "#ffffff", "t2": "#e5e5e5", "t3": "#a3a3a3", "accent_ink": "#a3a3a3",
                 "accent": "#ffffff"},
    },
    "skills": {
        "light": {"tile": "#ecf0f6", "tile_mark": "#dbe2ec",
                  "t1": "#1e2733", "t2": "#344050", "t3": "#536173", "accent_ink": "#4a5b72",
                  "accent": "#4a5b72"},
        "dark": {"tile": "#18202c", "tile_mark": "#222b39",
                 "t1": "#e9eef4", "t2": "#cfd7e1", "t3": "#9eaab9", "accent_ink": "#a3b3c8",
                 "accent": "#a3b3c8"},
    },
    "atcoder": {
        "light": {"tile": "#f2f3f5", "tile_mark": "#e4e6ea",
                  "t1": "#1f2328", "t2": "#3b424b", "t3": "#59616b", "accent_ink": "#59616b",
                  "accent": "#1f2328", "rule": "#1f2328"},
        "dark": {"tile": "#1d2127", "tile_mark": "#272c33",
                 "t1": "#eef0f3", "t2": "#d2d6dc", "t3": "#9ca4ae", "accent_ink": "#9ca4ae",
                 "accent": "#eef0f3", "rule": "#eef0f3"},
    },
}
# ヘッダーは技術のカードと同じ色にする。名前の下の線 accent は THEMES の緑のまま
TILE_PALETTES["header"] = {
    th: {k: TILE_PALETTES["skills"][th][k] for k in ("tile", "tile_mark", "t1", "accent_ink")} for th in THEMES
}


def theme_colors(theme: str, palette: str | None = None) -> dict:
    """THEMES の色に、カードごとの色 TILE_PALETTES[palette] を上書きした辞書を返す。"""
    return {**THEMES[theme], **(TILE_PALETTES[palette][theme] if palette else {})}


# 読みやすさの確認に使う組み合わせ：文字の色、地の色、必要なコントラスト比
CONTRAST_CHECKS = [
    ("t1", "page", 4.5), ("t2", "page", 4.5), ("t3", "page", 4.5),
    ("accent_ink", "page", 4.5), ("link", "page", 4.5),
    ("t1", "accent_soft", 4.5), ("on_accent", "accent", 3.0),
    ("t1", "tile", 4.5), ("t2", "tile", 4.5), ("t3", "tile", 4.5), ("accent_ink", "tile", 4.5),
]
# カードごとの色で確かめる組み合わせ。矢印と丸の枠は図形なので 3:1 でよい
TILE_CONTRAST_CHECKS = [
    ("t1", "tile", 4.5), ("t2", "tile", 4.5), ("t3", "tile", 4.5), ("accent_ink", "tile", 4.5),
    ("btn_arrow", "btn_fill", 3.0), ("accent", "tile", 3.0),
]


def theme_css(t: dict, rating: bool = False, dots: bool = False) -> str:
    """色の辞書から CSS を作る。

    rating が真なら AtCoder のレート色のクラス、dots が真なら実績のカードの点線のクラスも入れる。
    """
    rule = f"stroke:{t['rule']};stroke-opacity:{t['rule_op']}"
    css = (
        f".rule{{{rule};stroke-width:1}}"
        f".t1{{fill:{t['t1']}}}.t2{{fill:{t['t2']}}}.t3{{fill:{t['t3']}}}"
        f".ac{{fill:{t['accent']}}}.aci{{fill:{t['accent_ink']}}}.lnk{{fill:{t['link']}}}"
        f".onac{{fill:{t['on_accent']}}}"
        f".pill{{fill:none;{rule};stroke-width:1}}"
        f".fact{{fill:none;stroke:{t['t3']};stroke-width:1.5}}"
        f".rulen{{fill:none;stroke:{t['t3']};stroke-width:1.5;stroke-dasharray:5 4}}"
        f".derived{{fill:{t['accent_soft']};stroke:{t['accent']};stroke-width:1.5}}"
        f".goal{{fill:{t['accent']};stroke:{t['accent']};stroke-width:1.5}}"
        f".edge{{stroke:{t['t3']};stroke-width:1.5;fill:none}}"
        f".arrow{{fill:{t['t3']}}}"
        f".hi{{fill:none;stroke:{t['accent']};stroke-width:5}}"
        f".flow{{stroke:{t['accent']};stroke-width:2.5;fill:none;stroke-dasharray:6 10;stroke-linecap:round}}"
        f".grid{{{rule};stroke-width:1;stroke-dasharray:4 4}}"
        f".tile{{fill:{t['tile']}}}.tmark{{fill:{t['tile_mark']}}}.tholes{{fill:{t['tile']}}}"
        f".btn{{fill:{t.get('btn_fill', t['tile'])};stroke:{t['accent']};stroke-width:1.5}}"
        f".btna{{fill:none;stroke:{t.get('btn_arrow', t['accent'])};stroke-width:2;stroke-linecap:round;"
        "stroke-linejoin:round}"
    )
    if dots:
        # .frame を使う図形は今は無いが、生成物を変えないために残している
        css += (f".frame{{fill:none;stroke:{t['accent']}}}"
                f".dots{{fill:none;stroke:{t['t3']};stroke-width:2.5;stroke-linecap:round;stroke-dasharray:0 9}}")
    for i, (_, _, c) in enumerate(t["atcoder"] if rating else []):
        css += (f".rt{i}{{fill:{c}}}.rl{i}{{stroke:{c};stroke-width:2.5;fill:none;stroke-linejoin:round}}"
                f".rd{i}{{fill:{t['tile']};stroke:{c};stroke-width:2}}.rf{i}{{fill:{c};stroke:{t['tile']};stroke-width:2}}"
                f".rb{i}{{fill:{c};fill-opacity:{t['band_op']}}}.ra{i}{{fill:{c};fill-opacity:.12}}")
    return css


# アニメーションは色と関係ないので共通。動きを減らす設定の人には止めた図を出す
ANIM_CSS = (
    "@keyframes hi{0%{opacity:0}10%{opacity:1}35%{opacity:0}100%{opacity:0}}"
    ".hi{opacity:0;animation:hi 4s infinite}"
    "@keyframes flow{to{stroke-dashoffset:-32}}"
    ".flow{animation:flow 1.2s linear infinite}"
    "@media (prefers-reduced-motion:reduce){.flow,.hi{animation:none}}"
)


def _lum(hex_color: str) -> float:
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    """2 色の WCAG のコントラスト比。"""
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check_contrast() -> list[str]:
    """コントラストが足りない色の組み合わせを、メッセージの一覧で返す。"""
    msgs = []
    for theme, t in THEMES.items():
        for fg, bg, need in CONTRAST_CHECKS:
            r = contrast(t[fg], t[bg])
            if r < need:
                msgs.append(f"{theme}: {fg} {t[fg]} / {bg} {t[bg]} = {r:.2f} < {need}")
        for _, name, c in t["atcoder"]:  # レートの数字と線は大きな文字・図形なので 3:1
            r = contrast(c, t["page"])
            if r < 3:
                msgs.append(f"{theme}: AtCoder {name} {c} / page = {r:.2f} < 3")
    for key in TILE_PALETTES:
        for theme in THEMES:
            t = theme_colors(theme, key)
            t.setdefault("btn_fill", t["tile"])
            t.setdefault("btn_arrow", t["accent"])
            for fg, bg, need in TILE_CONTRAST_CHECKS:
                r = contrast(t[fg], t[bg])
                if r < need:
                    msgs.append(f"{key} {theme}: {fg} {t[fg]} / {bg} {t[bg]} = {r:.2f} < {need}")
    for theme in THEMES:  # AtCoder のカードでは、レートの色の線と点をカードの面の上で 3:1 にする
        t = theme_colors(theme, "atcoder")
        for _, name, c in t["atcoder"]:
            r = contrast(c, t["tile"])
            if r < 3:
                msgs.append(f"atcoder {theme}: {name} {c} / tile {t['tile']} = {r:.2f} < 3")
    return msgs
