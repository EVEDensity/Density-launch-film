#!/usr/bin/env python3
"""Fetch high-resolution public landscape imagery from NASA Images API & Wikimedia Commons."""

import argparse
import json
import os
import time
import urllib.parse
import urllib.request

UA = "BlockbusterPromoSkill/1.0 (+https://github.com/)"


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: str) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    with open(dest, "wb") as f:
        f.write(data)
    return len(data)


def search_nasa(query: str) -> str | None:
    url = "https://images-api.nasa.gov/search?" + urllib.parse.urlencode(
        {"q": query, "media_type": "image"}
    )
    data = fetch_json(url)
    for item in data.get("collection", {}).get("items", [])[:8]:
        for link in item.get("links", []):
            if link.get("render") == "image" and link.get("href"):
                return link["href"]
    return None


def search_wikimedia(query: str) -> str | None:
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {
            "action": "query",
            "generator": "search",
            "gsrsearch": query + " filetype:bitmap",
            "gsrnamespace": "6",
            "gsrlimit": "6",
            "prop": "imageinfo",
            "iiprop": "url|size|mime",
            "iiurlwidth": "1280",
            "format": "json",
        }
    )
    data = fetch_json(url)
    for page in data.get("query", {}).get("pages", {}).values():
        ii = page.get("imageinfo", [{}])[0]
        img_url = ii.get("thumburl") or ii.get("url")
        if (
            img_url
            and "jpeg" in ii.get("mime", "")
            and ii.get("width", 0) >= 800
            and ii.get("width", 0) > ii.get("height", 0)
        ):
            return img_url
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch media assets defined in a storyboard JSON.")
    parser.add_argument("--config", required=True, help="Path to storyboard JSON config")
    parser.add_argument("--out", required=True, help="Output directory for downloaded images")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    os.makedirs(args.out, exist_ok=True)
    for item in cfg.get("media", []):
        key = item["key"]
        source = item.get("source", "nasa")
        query = item["query"]
        dest = os.path.join(args.out, f"{key}.jpg")
        try:
            if source == "wiki":
                time.sleep(1.5)
                url = search_wikimedia(query) or search_nasa(query)
            else:
                url = search_nasa(query) or search_wikimedia(query)
            if url:
                size = download_file(url, dest)
                print(f"[OK] {key}: {size:,} bytes")
            else:
                print(f"[MISS] {key}: no image found for '{query}'")
        except Exception as exc:
            print(f"[ERR] {key}: {exc}")


if __name__ == "__main__":
    main()
