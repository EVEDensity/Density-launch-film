#!/usr/bin/env python3
"""Prepare storyboard JPEGs, MP4s and their credits in a fresh directory."""

import argparse
from html import unescape
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core/render"))
from clips import check_clip
from photos import read_photo
from storyboard import load_config, media_entries


UA = "DensityLaunchFilm/1.1 (https://github.com/EVEDensity/Density-launch-film; https://github.com/EVEDensity)"


def request(url):
    if urlsplit(url).scheme != "https":
        raise ValueError(f"Expected an HTTPS source: {url}")
    return urlopen(Request(url, headers={"User-Agent": UA}), timeout=45)


def commons_candidate(query):
    params = {"action": "query", "generator": "search", "gsrsearch": query + " filetype:bitmap",
              "gsrnamespace": 6, "gsrlimit": 12, "prop": "imageinfo", "format": "json",
              "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1280}
    with request("https://commons.wikimedia.org/w/api.php?" + urlencode(params)) as response:
        data = json.load(response)
    if "error" in data:
        raise ValueError(f"Commons API: {data['error']}")
    pages = sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    for page in pages:
        info = next(iter(page.get("imageinfo", [])), {})
        meta = info.get("extmetadata", {})
        def field(name):
            return unescape(re.sub(r"<[^>]*>", "", meta.get(name, {}).get("value", ""))).strip()
        licence = field("LicenseShortName")
        terms = field("LicenseUrl")
        # Require machine-readable terms for licenses permitting adaptations.
        match = re.fullmatch(r"https?://creativecommons\.org/(licenses/(by|by-sa)/(\d\.\d)|publicdomain/(zero|mark)/1\.0)/?", terms)
        if not match or not licence or not field("Artist") or not info.get("descriptionurl"):
            continue
        if info.get("mime") != "image/jpeg" or info.get("width", 0) < 800 or info["width"] <= info.get("height", 0):
            continue
        return {"source_url": info.get("thumburl") or info["url"], "source_page": info["descriptionurl"],
                "title": page["title"], "author": field("Artist"), "attribution": field("Attribution") or field("Artist"),
                "license": licence, "license_url": terms}
    raise ValueError(f"No credited CC BY, CC BY-SA, CC0 or public-domain landscape JPEG for {query!r}.")


def asset_record(item, default_credit):
    if "source_url" in item:
        credit = {**default_credit, **item.get("credit", {})}
        for field in ("author", "license", "license_url"):
            if not credit.get(field):
                raise ValueError(f"{item['key']}: add verified credit.{field} for direct sources")
        return {**credit, "source_url": item["source_url"], "source_page": item["source_url"]}
    if item.get("source", "wiki") != "wiki" or not item.get("query"):
        raise ValueError(f"{item['key']}: supply a Commons query (source=wiki), or a credited source_url. "
                         "For NASA use a specific source file with its checked item rights.")
    return commons_candidate(item["query"])


def download_url(url):
    parts = urlsplit(url)
    if parts.hostname == "github.com":
        match = re.fullmatch(r"/([^/]+/[^/]+)/blob/(.+)", parts.path)
        if match:
            return f"https://raw.githubusercontent.com/{match[1]}/{match[2]}"
    return url


def prepare(cfg, out, config_dir=None):
    entries = media_entries(cfg.get("media"))
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError(f"Use a new or empty output directory: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        staging = Path(temp) / "media"
        staging.mkdir()
        cache, records = {}, []
        for item, entry in zip(cfg["media"], entries):
            destination = staging / entry.filename
            if "local_file" in item:
                source = (Path(config_dir or ".") / item["local_file"]).resolve()
                if entry.format == "mp4":
                    check_clip(source, entry)
                else:
                    read_photo(source)
                shutil.copyfile(source, destination)
                records.append({**item.get("credit", {}), "file": destination.name, "local_file": item["local_file"]})
                continue
            if entry.format == "mp4" and "source_url" not in item:
                raise ValueError(f"{entry.key}: supply a local_file or credited source_url for the MP4.")
            record = asset_record(item, cfg.get("source_credit", {}))
            url = download_url(record["source_url"])
            if url not in cache:
                source = Path(temp) / f"source-{len(cache)}"
                with request(url) as response, source.open("wb") as f:
                    shutil.copyfileobj(response, f)
                cache[url] = source
            source = cache[url]
            if entry.format == "mp4":
                check_clip(source, entry)
                shutil.copyfile(source, destination)
            elif "source_second" in item:
                second = float(item["source_second"])
                if not math.isfinite(second) or second < 0:
                    raise ValueError(f"{entry.key}: invalid source_second")
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(second), "-f", "mov",
                                "-protocol_whitelist", "file", "-i", str(source), "-frames:v", "1",
                                "-q:v", "2", "-update", "1", str(destination)], check=True)
                record["source_second"] = second
            else:
                with Image.open(source) as im:
                    ImageOps.exif_transpose(im).convert("RGB").save(destination, quality=94)
            if entry.format == "jpg":
                with Image.open(destination) as image:
                    image.verify()
            records.append({**record, "file": destination.name})
        (staging / "credits.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if out.exists():
            out.rmdir()  # Only an empty destination can be replaced.
        staging.rename(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        prepare(load_config(args.config), args.out, args.config.resolve().parent)
    except (OSError, ValueError, OverflowError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Media preparation failed: {exc}\n")
    print(f"Prepared media and credits.json in {args.out}")


if __name__ == "__main__":
    main()
