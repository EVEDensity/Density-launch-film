# Density Launch Film

Density 的原版发布片，60 秒，128 BPM。

视频成片和预览保存在本地 `films/density-launch/renders/`，该目录已加入 `.gitignore`。

## 项目目录

| 目录 | 内容 |
| --- | --- |
| [`skills/blockbuster-promo-video/`](skills/blockbuster-promo-video/) | Agent 入口、风格和制作参考、素材抓取、渲染、验片和示例模板 |
| [`films/density-launch/`](films/density-launch/) | Density 的 [JSON 分镜](films/density-launch/launch-film.json)和原始素材 |
| [`films/reel-01/`](films/reel-01/) | 《无尽泳池》轮播片尾的 [JSON 分镜](films/reel-01/launch-film.json)和[素材映射](films/reel-01/SOURCES.md) |

## 从 Agent 调用

在仓库里指向 Skill 的入口。独立安装时，把整个 `blockbuster-promo-video/` 目录复制到 Agent 的 Skills 目录。Skill 目录负责提供说明和工具，每部影片的目录提供独立的分镜、素材和输出路径。[Skill 入口](skills/blockbuster-promo-video/SKILL.md) · [风格说明](skills/blockbuster-promo-video/references/style.md) · [制作流程](skills/blockbuster-promo-video/references/production.md)

## 复现原版

从仓库根目录运行以下命令。需要 `uv`、FFmpeg，以及系统里的无衬线、等宽和中文字体。

```powershell
New-Item -ItemType Directory -Force -Path films/density-launch/renders | Out-Null
uv run --no-project --python 3.12 --with numpy --with 'pillow>=9.1' python skills/blockbuster-promo-video/scripts/render_blockbuster.py --config films/density-launch/launch-film.json --media films/density-launch/media --output films/density-launch/renders/Density-Launch-Teaser-rerender.mp4
```

重渲染会写入独立的 `Density-Launch-Teaser-rerender.mp4`。通用示例见[技能说明](skills/blockbuster-promo-video/README.md)。

## 验片

从仓库根目录验片时，给脚本传入分镜、素材目录和已有 MP4。运行以下示例需要 `uv`、`ffprobe` 和 `ffmpeg`。

```powershell
uv run --no-project --python 3.12 python skills/blockbuster-promo-video/scripts/verify_render.py --config films/density-launch/launch-film.json --media films/density-launch/media --video films/density-launch/renders/Density-Launch-Teaser-v01.mp4 --frames-dir films/density-launch/renders/review-v01
```

检查结果以 JSON 输出。通过后，五幕关键帧保存在本地 `renders/review-v01/`。仅检查技术参数时可省略 `--frames-dir`。
