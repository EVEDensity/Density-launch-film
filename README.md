# Density Launch Film

Density 的原版发布片，60 秒，128 BPM。

视频成片和预览保存在本地 `films/density-launch/renders/`，该目录已加入 `.gitignore`。

## 项目目录

| 目录 | 内容 |
| --- | --- |
| [`skills/blockbuster-promo-video/`](skills/blockbuster-promo-video/) | 可复用的技能说明、素材抓取脚本、渲染器和示例模板 |
| [`films/density-launch/`](films/density-launch/) | Density 的 [JSON 分镜](films/density-launch/launch-film.json)和原始素材 |

## 复现原版

从仓库根目录运行以下命令。需要 `uv`、FFmpeg，以及系统里的无衬线、等宽和中文字体。

```powershell
New-Item -ItemType Directory -Force -Path films/density-launch/renders | Out-Null
uv run --no-project --python 3.12 --with numpy --with 'pillow>=9.1' python skills/blockbuster-promo-video/scripts/render_blockbuster.py --config films/density-launch/launch-film.json --media films/density-launch/media --output films/density-launch/renders/Density-Launch-Teaser-rerender.mp4
```

重渲染会写入独立的 `Density-Launch-Teaser-rerender.mp4`。通用示例见[技能说明](skills/blockbuster-promo-video/README.md)。
