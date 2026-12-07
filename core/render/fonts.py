"""Choose a font for each on-screen role and check the actual storyboard glyphs."""

import os
from pathlib import Path

from fontTools.ttLib import TTFont, TTLibError


def select_font(role, override, paths, text):
    needed = {ord(c) for c in text if not c.isspace()}
    missing = set()
    if override and not Path(override).is_file():
        raise ValueError(f"--font-{role} file does not exist: {override}")
    for path in [override] if override else paths:
        if not Path(path).is_file():
            continue
        try:
            with TTFont(path, fontNumber=0, lazy=True) as font:
                missing = needed.difference(font.getBestCmap() or {})
        except (OSError, TTLibError) as exc:
            if override:
                raise ValueError(f"Cannot read --font-{role} file {path}: {exc}") from exc
            continue
        if not missing:
            return str(path)
    detail = ", ".join(f"U+{code:04X}" for code in sorted(missing)[:8])
    raise ValueError(f"Supply --font-{role} with a font covering the storyboard text. {detail}")


def storyboard_fonts(cfg, args):
    win = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    mac = Path("/System/Library/Fonts")
    linux = Path("/usr/share/fonts")
    chapters, slams, outro = cfg["chapters"], cfg["slams"], cfg["outro"]
    display_text = [cfg["opening_word"], outro["headline"], *cfg.get("climax_stamps", ["2026"]),
                    *(c["title_en"] for c in chapters), *(s["text"] for s in slams), "0123456789"]
    caption_text = [cfg["opening_sub"], outro["brand"], *(c["title_zh"] for c in chapters),
                    *(s.get("sub", "") for s in slams)]
    mono_text = [cfg["opening_tag"], outro["path"], "0123456789/|",
                 *(c.get(k, "") for c in chapters for k in ("path", "telemetry", "badge"))]
    display = select_font("display", args.font_display, [
        linux / "opentype/inter/InterDisplay-Black.otf", linux / "truetype/dejavu/DejaVuSans-Bold.ttf",
        win / "ariblk.ttf", win / "arialbd.ttf", mac / "Supplemental/Arial Black.ttf",
        mac / "Supplemental/Arial Bold.ttf", mac / "Helvetica.ttc"], "".join(display_text))
    mono = select_font("mono", args.font_mono, [
        linux / "truetype/noto/NotoSansMono-Regular.ttf", linux / "truetype/dejavu/DejaVuSansMono.ttf",
        win / "consola.ttf", mac / "Menlo.ttc", display], "".join(mono_text))
    caption = select_font("cjk", args.font_cjk, [
        linux / "opentype/noto/NotoSansCJK-Bold.ttc", linux / "opentype/noto/NotoSansCJK-Regular.ttc",
        linux / "truetype/droid/DroidSansFallbackFull.ttf",
        win / "msyhbd.ttc", win / "msyh.ttc", win / "simhei.ttf", mac / "PingFang.ttc",
        mac / "STHeiti Medium.ttc",
        display], "".join(caption_text))
    return display, mono, caption
