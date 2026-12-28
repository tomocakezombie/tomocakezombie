"""ファイルの置き場所。"""
from pathlib import Path

GENERATOR = Path(__file__).resolve().parent.parent
REPO = GENERATOR.parent
ASSETS = REPO / "assets"           # 生成した SVG。README から assets/… で参照する
README = REPO / "README.md"
# 言語ごとの画像の置き場所と README。英語版は画像の名前を日本語版と同じにして、フォルダで分ける
ASSETS_DIRS = {"ja": ASSETS, "en": ASSETS / "en"}
READMES = {"ja": README, "en": REPO / "README.en.md"}
FONT_DIR = GENERATOR / "fonts"
PREVIEW = GENERATOR / "out" / "preview.html"
