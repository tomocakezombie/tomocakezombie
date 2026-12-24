"""ファイルの置き場所。"""
from pathlib import Path

GENERATOR = Path(__file__).resolve().parent.parent
REPO = GENERATOR.parent
ASSETS = REPO / "assets"           # 生成した SVG。README から assets/… で参照する
README = REPO / "README.md"
FONT_DIR = GENERATOR / "fonts"
PREVIEW = GENERATOR / "out" / "preview.html"
