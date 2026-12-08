"""Build the shared gallery and resolve curated storyboard choices."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core/render"))
from storyboard import load_config, media_entries

INDEX = "styleboard/catalog.json"
LEGACY_STYLE = "blockbuster-promo-video"
STYLE_MENU = (LEGACY_STYLE, "bauhaus-3d-reel")


def checked_file(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Missing or invalid catalog file: {name}")
    return path


def build_catalog(root=ROOT):
    styles, cases, files = {}, {}, set()
    for manifest in sorted(root.glob("styles/*/style.json")):
        style = load_config(manifest)
        key = style["id"]
        if key != manifest.parent.name or style.get("default_score") not in style["scores"]:
            raise ValueError(f"Invalid style ID or default score: {manifest}")
        for name in [*style["templates"], *style["resources"]]:
            resource = checked_file(manifest.parent, name)
            files.add(resource.relative_to(root).as_posix())
        files.update([manifest.relative_to(root).as_posix(), style["requirements"]])
        styles[key] = style
    for manifest in sorted(root.glob("films/*/case.json")):
        case = load_config(manifest)
        key = case["id"]
        if key != manifest.parent.name or case["style"] not in styles:
            raise ValueError(f"Invalid case ID or style: {manifest}")
        config = checked_file(root, case["storyboard"])
        story = load_config(config)
        if story.get("style", LEGACY_STYLE) != case["style"]:
            raise ValueError(f"Case {key} and its storyboard disagree on style")
        start, end = case["preview_sec"]
        if not 0 <= start < end:
            raise ValueError(f"Invalid preview range for {key}")
        files.update([case["storyboard"], *case.get("credits", [])])
        if "illustration" in case:
            files.add(case["illustration"])
        for item in media_entries(story["media"]) if "media" in story else ():
            media = checked_file(config.parent / "media", item.filename)
            files.add(media.relative_to(root).as_posix())
        if "logo_png" in story:
            logo = checked_file(config.parent, story["logo_png"])
            files.add(logo.relative_to(root).as_posix())
        cases[key] = case
    for name in files:
        checked_file(root, name)
        if {"renders", "candidate-media"} & set(Path(name).parts):
            raise ValueError(f"Local production output cannot be a catalog resource: {name}")
    return {"styles": styles, "cases": cases}, sorted(files)


def gallery(catalog):
    lines = ["# 浏览案例，选一支作为起点", "",
             "先挑风格和案例。复制案例下面的句子给 Agent，也可以只报案例 ID，预览会自动带上配乐。",
             "Browse by look, copy a case ID, then preview or render it with your agent.", "",
             "以下命令从仓库根目录运行。独立安装后从 Skill 的 `runtime/` 运行，"
             "将 `--out` 换成自己工作区的绝对路径。", ""]
    for case in catalog["cases"].values():
        style = catalog["styles"][case["style"]]
        scores = style["scores"]
        soundtrack = "配乐随预览播放。"
        if len(scores) > 1:
            soundtrack = "可选配乐：" + " / ".join(f"{label} (`{code}`)" for code, label in scores.items()) + "。"
        key = case["id"]
        lines.extend([f"## {case['title']}", "", f"{case['en']} · `{key}`", ""])
        if "illustration" in case:
            lines.extend([f"![{case['caption']}](../{case['illustration']})", ""])
        lines.extend([case["look"], "",
                      f"适用素材：{case['inputs']}。", "",
                      soundtrack, "",
                      f"> {case['prompt']}", "",
                      f"[分镜](../{case['storyboard']}) · [风格说明](../styles/{style['id']}/STYLE.md)", "",
                      "```sh",
                      f"uv run --no-project --python 3.12 --with-requirements {style['requirements']} "
                      f"python tools/preview_case.py --case {key} --out films/{key}/renders/preview",
                      "```", ""])
    lines.extend(["Bauhaus 首次导出前，按[浏览器安装步骤](../styles/bauhaus-3d-reel/STYLE.md)安装 Chromium。",
                  "确认预览后运行 `tools/make_film.py --case <ID> --output <工作区>/renders/film.mp4`。"
                  "如果预览时为 Blockbuster 指定了配乐，出片时沿用同一 `--score`。", "",
                  "Reel 01 的素材来自 Density | AI魔法师，档案网站的 3D 建模由 Hi3D 制作。"
                  "转载时保留署名并在发布平台 @ 作者。[素材授权](../LICENSES/media.md) · "
                  "[Reel 01 素材映射](../films/reel-01/SOURCES.md)", ""])
    return "\n".join(lines)


def read_catalog():
    return load_config(ROOT / INDEX)


def select_case(catalog, key, score=None):
    case = catalog["cases"].get(key)
    if case is None:
        raise ValueError(f"Unknown case {key!r}. Run tools/case_catalog.py to list cases.")
    style = catalog["styles"][case["style"]]
    if score is not None and score not in style["scores"]:
        raise ValueError(f"{key} accepts: {', '.join(style['scores'])}")
    return case, style


def search(catalog, brief, *, style_id=None):
    query = brief.casefold().strip()
    ranked = []
    for case in catalog["cases"].values():
        if style_id is not None and case["style"] != style_id:
            continue
        style = catalog["styles"][case["style"]]
        def matches(words):
            return sum(word.casefold() in query for word in words)
        rank = (20 * matches([case["id"], case["title"], case["en"]])
                + 3 * matches(case["tags"]) + matches([*style["aliases"], *style["inputs"]]))
        if rank or not query:
            ranked.append((rank, case))
    return [case for _, case in sorted(ranked, key=lambda pair: -pair[0])]


if __name__ == "__main__":
    # Keep Chinese labels readable when Windows redirects stdout to a pipe.
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    catalog = read_catalog()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--styles", action="store_true", help="List the two first-use style choices")
    mode.add_argument("--style", choices=catalog["styles"], help="List cases in one style")
    parser.add_argument("--query", default="", help="Brief in Chinese or English")
    args = parser.parse_args()
    if args.styles:
        for number, key in enumerate(STYLE_MENU, start=1):
            style = catalog["styles"][key]
            print(f"{number}. {style['name']} ({key}) | {style['look']}")
        sys.exit(0)
    results = search(catalog, args.query, style_id=args.style)
    if not results:
        print("没有直接匹配的案例。可从以下案例中自行选择：")
        results = search(catalog, "", style_id=args.style)
    for item in results:
        print(f"{item['id']}  {item['title']}  |  {item['inputs']}  |  {item['look']}")
