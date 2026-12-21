"""Prepare quality-90 WebP screenshots (full + responsive) and complete, disjoint variable-font subsets.

Run when screenshot/font sources or Korean/CJK/Latin public copy change.
Source PNGs live outside this repository in store-screenshots/web (override
with SOMEWHERE_SCREENSHOTS); only the WebP output is committed.
Requires Python 3.10+ and Node.js 22+; the static build supports Python 3.9+.
Dependencies: Pillow 12.3.0, fonttools[woff] 4.60.1 (see requirements-assets.txt).
The deployment build uses the prepared files and needs neither dependency.
"""
from concurrent.futures import ThreadPoolExecutor
import html
import json
import math
import os
import re
import sys
from pathlib import Path

if sys.version_info < (3, 10):
    raise SystemExit("Asset optimization requires Python 3.10 or newer. Create the asset environment with python3.11; the static build still supports Python 3.9.")

from PIL import Image, ImageChops, ImageStat
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from site_common import IMPORT_PLACE_COPY, ROOT, catalog

# Responsive width targets matching CSS display sizes at 2x DPR (full-size WebP covers 3x/large displays).
RESPONSIVE_SCREEN_WIDTHS = {
    "tablet": 960,
    "foldable": 800,
    "default": 600,
}
GUIDE_RESPONSIVE_WIDTH = 800
FAVICON_PNG_SIZES = [48, 96, 192]
APPLE_TOUCH_SIZE = 180
ICO_SIZES = [(16, 16), (32, 32), (48, 48)]


def generate_icons():
    """Generate raster favicons (ICO + 48/96/192 PNG) and 180x180 Apple touch icon."""
    icon_source = Path(os.environ.get("SOMEWHERE_APP_ICON", ROOT.parent.parent / "resource/app-icon/png/app-icon-1024.png"))
    if not icon_source.is_file():
        return []
    generated = []
    with Image.open(icon_source) as raw:
        square = visible_rgb(raw)
        assert square.width == square.height and square.width >= 512, f"Expected square >=512px icon: {icon_source}"
        ico_target = ROOT / "favicon.ico"
        square.save(ico_target, format="ICO", sizes=ICO_SIZES)
        generated.append({"output": "favicon.ico", "sizes": [s[0] for s in ICO_SIZES], "bytes": ico_target.stat().st_size})
        apple_target = ROOT / "apple-touch-icon.png"
        square.resize((APPLE_TOUCH_SIZE, APPLE_TOUCH_SIZE), Image.Resampling.LANCZOS).save(apple_target, format="PNG", optimize=True)
        generated.append({"output": "apple-touch-icon.png", "size": APPLE_TOUCH_SIZE, "bytes": apple_target.stat().st_size})
        for size in FAVICON_PNG_SIZES:
            target = ROOT / f"assets/img/favicon-{size}x{size}.png"
            square.resize((size, size), Image.Resampling.LANCZOS).save(target, format="PNG", optimize=True)
            generated.append({"output": str(target.relative_to(ROOT)), "size": size, "bytes": target.stat().st_size})
    return generated


def unicode_ranges(points):
    runs = []
    for point in sorted(points):
        if runs and point == runs[-1][1] + 1:
            runs[-1][1] = point
        else:
            runs.append([point, point])
    return ",".join(f"U+{a:X}" if a == b else f"U+{a:X}-{b:X}" for a, b in runs)


def visible_rgb(image):
    """Composite RGBA over white so invisible RGB behind alpha=0 pixels does not skew PSNR."""
    if image.mode in ("RGBA", "LA") or "transparency" in image.info:
        rgba = image.convert("RGBA")
        return Image.alpha_composite(Image.new("RGBA", rgba.size, (255, 255, 255, 255)), rgba).convert("RGB")
    return image.convert("RGB")


def save_verified_webp(image, target, icc_profile):
    """Save lossy quality-90 WebP and guard against visibly degraded output (min 30 dB PSNR)."""
    expected = visible_rgb(image)
    image.save(target, "WEBP", quality=90, method=6, icc_profile=icc_profile)
    with Image.open(target) as optimized:
        assert image.size == optimized.size
        assert icc_profile == optimized.info.get("icc_profile", b"")
        difference = ImageChops.difference(expected, visible_rgb(optimized))
        mse = sum(ImageStat.Stat(difference).sum2) / (3 * image.width * image.height)
        assert mse == 0 or 10 * math.log10(255 ** 2 / mse) >= 30, f"Low WebP quality: {target.name}"


def responsive_width_for(stem):
    if "tablet" in stem:
        return RESPONSIVE_SCREEN_WIDTHS["tablet"]
    if "foldable" in stem:
        return RESPONSIVE_SCREEN_WIDTHS["foldable"]
    return RESPONSIVE_SCREEN_WIDTHS["default"]


def plain_html(source):
    return html.unescape(re.sub("<[^>]*>", "", source))


def collect_lang_text(data, languages, include_guides=False):
    """Collect visible copy across i18n, feature pages, What's new, notices, and optional guides."""
    chunks = []
    for lang in languages:
        chunks.append(plain_html(" ".join(data["translations"].get(lang, {}).values())))
        for page in sorted((ROOT / "features").glob(f"*/{lang}.html")):
            chunks.append(plain_html(page.read_text()))
    for release in json.loads((ROOT / "whats-new/releases.json").read_text())["releases"]:
        for item in release["items"]:
            for lang in languages:
                if lang in item:
                    chunks.append(item[lang])
    for notice in json.loads((ROOT / "notices/notices.json").read_text())["notices"]:
        for lang in languages:
            if lang in notice["title"]:
                chunks.append(notice["title"][lang])
            for block in notice["body"].get(lang, []):
                chunks.append(" ".join(block) if isinstance(block, list) else block)
            links = [notice["link"]] if "link" in notice else notice.get("links", [])
            for link in links:
                if lang in link["label"]:
                    chunks.append(link["label"][lang])
    if include_guides:
        chunks.append(plain_html((ROOT / "import-trip.html").read_text()))
        chunks.append(plain_html((ROOT / "404.html").read_text()))
        content_pages_py = ROOT / "scripts/content_pages.py"
        if content_pages_py.is_file():
            chunks.append(content_pages_py.read_text())
        content_i18n_py = ROOT / "scripts/content_i18n.py"
        if content_i18n_py.is_file():
            chunks.append(content_i18n_py.read_text())
        for lang in languages:
            if lang in IMPORT_PLACE_COPY:
                chunks.append(plain_html(" ".join(IMPORT_PLACE_COPY[lang].values())))
    return "".join(chunks)


def main():
    icons_only = "--icons-only" in sys.argv
    fonts_only = "--fonts-only" in sys.argv
    report_path = ROOT / "assets/optimized-assets.json"
    if fonts_only:
        assert report_path.is_file(), "assets/optimized-assets.json is required for --fonts-only"
    existing_report = json.loads(report_path.read_text()) if report_path.is_file() else {}
    icons = existing_report.get("icons", []) if fonts_only else generate_icons()
    if icons_only:
        assert icons, "App icon source not found; set SOMEWHERE_APP_ICON."
        report_path.write_text(json.dumps({"icons": icons, **{k: v for k, v in existing_report.items() if k != "icons"}}, indent=2) + "\n")
        print(f"Icons generated: {len(icons)} files ({sum(i['bytes'] for i in icons):,} bytes total)")
        return
    images = existing_report.get("images", []) if fonts_only else []
    if not fonts_only:
        sources = Path(os.environ.get("SOMEWHERE_SCREENSHOTS", ROOT.parent.parent / "store-screenshots/web"))
        if not list(sources.glob("*.png")):
            raise SystemExit(f"No screenshot PNGs in {sources}; set SOMEWHERE_SCREENSHOTS to the source folder.")
        screens_dir = ROOT / "assets/img/screens"
        guide_dir = ROOT / "assets/img/guide/google-maps"
        image_jobs = [(src, screens_dir, responsive_width_for(src.stem), src.name)
                      for src in sorted(sources.glob("*.png"))]
        image_jobs += [(src, guide_dir, GUIDE_RESPONSIVE_WIDTH, str(src.relative_to(ROOT)))
                       for src in sorted(guide_dir.glob("*.png"))]

        def process_image(job):
            source, out_dir, target_w, label = job
            results = []
            with Image.open(source) as image:
                icc = image.info.get("icc_profile", b"")
                full_target = out_dir / source.with_suffix(".webp").name
                save_verified_webp(image, full_target, icc)
                results.append({"source": label, "output": str(full_target.relative_to(ROOT)),
                                "before": source.stat().st_size, "after": full_target.stat().st_size})
                if image.width > target_w:
                    target_h = round(image.height * target_w / image.width)
                    resized = image.resize((target_w, target_h), Image.Resampling.LANCZOS)
                    variant = out_dir / f"{source.stem}-{target_w}w.webp"
                    save_verified_webp(resized, variant, icc)
                    results.append({"source": label, "output": str(variant.relative_to(ROOT)),
                                    "before": source.stat().st_size, "after": variant.stat().st_size})
            return results

        with ThreadPoolExecutor() as pool:
            for batch in pool.map(process_image, image_jobs):
                images.extend(batch)

    source = ROOT / "assets/fonts/PretendardVariable.woff2"
    font = TTFont(source, recalcTimestamp=False)
    cmap = font.getBestCmap()
    points = set(cmap)
    original_glyphs = font.getGlyphSet()
    data = catalog()

    # Keep Latin + shared typographic punctuation/arrows in the primary latin subset so Latin pages
    # never pull Hangul/extra shards. Split Korean into home (landing) + pages (feature/news/notices/guides)
    # so home stays minimal while Korean feature pages drop from 24-34 shard requests to 3.
    latin_base = {p for p in points if p <= 0x24F}
    latin_text = collect_lang_text(data, ["en", "fr", "de", "es"]) + "‘←→"
    latin_extra = {
        p for p in ({ord(c) for c in latin_text} & points) - latin_base
        if not (0xAC00 <= p <= 0xD7A3 or 0x3000 <= p <= 0x318F or 0xFF00 <= p <= 0xFFEF)
    }
    latin = latin_base | latin_extra

    ko_home_text = plain_html(" ".join(data["translations"]["ko"].values()))
    ko_common = ({ord(c) for c in ko_home_text} & points) - latin
    ko_pages_text = collect_lang_text(data, ["ko"], include_guides=True)
    ko_pages = ({ord(c) for c in ko_pages_text} & points) - latin - ko_common
    cjk_text = collect_lang_text(data, ["ja", "zh-CN", "zh-TW"])
    cjk_common = ({ord(c) for c in cjk_text} & points) - latin - ko_common - ko_pages

    remaining = sorted(points - latin - ko_common - ko_pages - cjk_common)
    groups = [("latin", latin), ("ko-common", ko_common), ("ko-pages", ko_pages), ("cjk-common", cjk_common)]
    groups += [(f"extra-{i // 256:02d}", set(remaining[i:i + 256])) for i in range(0, len(remaining), 256)]
    css, fonts = [], []
    covered = set()
    output = ROOT / "assets/fonts/subsets"
    output.mkdir(exist_ok=True)
    for stale in output.glob("Pretendard-*.woff2"):
        stale.unlink()
    for name, characters in groups:
        if not characters:
            continue
        assert not covered & characters
        covered |= characters
        part = TTFont(source, recalcTimestamp=False)
        options = subset.Options()
        options.name_IDs = ["*"]
        options.name_languages = ["*"]
        options.name_legacy = True
        options.layout_features = ["*"]
        options.recalc_timestamp = False
        cutter = subset.Subsetter(options=options)
        cutter.populate(unicodes=characters)
        cutter.subset(part)
        # Derivatives must use a new primary font name under the source OFL.
        for record in part["name"].names:
            names = {1: "Somewhere Sans", 3: "SomewhereSans-" + name,
                     4: "Somewhere Sans Variable", 6: "SomewhereSansVariable",
                     16: "Somewhere Sans", 25: "SomewhereSans"}
            if record.nameID in names:
                record.string = names[record.nameID].encode(record.getEncoding())
            elif record.nameID >= 256 and "PretendardVariable" in record.toUnicode():
                record.string = record.toUnicode().replace("PretendardVariable", "SomewhereSansVariable").encode(record.getEncoding())
        part.flavor = "woff2"
        target = output / f"Pretendard-{name}.woff2"
        part.save(target)
        part = TTFont(target)
        assert [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in part["fvar"].axes] == [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes]
        optimized_glyphs = part.getGlyphSet()
        assert set(part.getBestCmap()) == characters
        # Every surviving glyph keeps the original advance/side-bearing.
        for point, glyph in part.getBestCmap().items():
            original = cmap[point]
            assert part["hmtx"][glyph] == font["hmtx"][original]
            before = DecomposingRecordingPen(original_glyphs)
            after = DecomposingRecordingPen(optimized_glyphs)
            original_glyphs[original].draw(before)
            optimized_glyphs[glyph].draw(after)
            assert before.value == after.value
            assert [(v.axes, v.coordinates) for v in part["gvar"].variations.get(glyph, [])] == [(v.axes, v.coordinates) for v in font["gvar"].variations.get(original, [])]
        css.append('@font-face {\n  font-family: "Somewhere Sans";\n  font-weight: 100 900;\n'
                   '  font-display: swap;\n  font-style: normal;\n'
                   f'  src: url("../fonts/subsets/{target.name}") format("woff2-variations");\n'
                   f'  unicode-range: {unicode_ranges(characters)};\n}}\n')
        fonts.append({"output": str(target.relative_to(ROOT)), "bytes": target.stat().st_size,
                      "codepointCount": len(characters)})
    assert covered == points
    (ROOT / "assets/css/fonts.css").write_text("/* Generated by scripts/optimize-assets.py; preserves the original font's complete coverage. */\n" + "\n".join(css))
    report = {"icons": icons, "images": images, "font": {"sourceBytes": source.stat().st_size, "subsets": fonts}}
    (ROOT / "assets/optimized-assets.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Images generated: {len(images)} WebP files (quality 90)")
    print(f"Primary font subsets: latin={fonts[0]['bytes']:,}, ko-common={fonts[1]['bytes']:,}, ko-pages={fonts[2]['bytes']:,}, cjk-common={fonts[3]['bytes']:,} bytes; all {len(points):,} codepoints retained")


if __name__ == "__main__":
    main()
