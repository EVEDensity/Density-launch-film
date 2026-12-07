# Density Launch Film

用图片、JSON 分镜和程序合成配乐制作 Density 发布片。默认 60 秒、128 BPM，横屏 1280×720、30 fps。可分别修改分镜中的 `duration_sec` 和 `bpm`，五幕和两套配乐随之重排，保留完整胶囊片尾。克隆后即可使用 [Density 原版的 8 张源图](films/density-launch/media/)和 [Reel 01 的 9 张源图](films/reel-01/media/)。先看[风格与样片目录](styleboard/README.md)，或让 Agent 从 [SKILL.md](plugin/skills/blockbuster-promo-video/SKILL.md) 开始。

## 仓库地图

| 位置 | 用途 |
| --- | --- |
| [plugin/](plugin/) · [.claude-plugin/](.claude-plugin/) | 可单独安装的 Skill、完整运行工具和 Claude Code 插件清单 |
| [core/render/](core/render/) | Python 渲染器和可选 Archive 配乐合成器 |
| [styles/](styles/) | 每种风格的画面规则、节拍表和分镜模板 |
| [styleboard/](styleboard/) | 按风格查看已有影片、素材和分镜 |
| [tools/](tools/) | 抓取素材、核验 MP4 和导出验片关键帧 |
| [films/](films/) | 每部影片独立的分镜和素材。成片、片尾预览和关键帧放在本片的本地 `renders/` |
| [DIRECTOR.md](DIRECTOR.md) · [docs/](docs/) | 分镜字段、制作与验片流程，以及通用示例 |
| [LICENSE](LICENSE) · [LICENSES/](LICENSES/) | 工具和独立 Skill 采用 Apache 2.0，影片素材按来源条款署名 |

## 从 Agent 调用

在当前仓库中打开 Codex 或 Claude Code，可以直接说「用 blockbuster-promo-video 按 Density 原版分镜渲染发布片」。根目录的 [AGENTS.md](AGENTS.md) 和 [CLAUDE.md](CLAUDE.md) 指向同一个 Skill。有仓库读取权限的用户可从 GitHub 安装；也可以直接分发完整 Skill 文件夹。独立安装和 Claude Code 插件命令见[工具使用说明](docs/toolkit.md#installation)。

## 在新电脑上做第一部片

1. 安装完整 Skill、uv 和 FFmpeg，使用自己的分镜运行[环境检查](DIRECTOR.md#first-run)。它会核对编码器、ffprobe 和字幕字体。
2. 新题材先联网查证上屏内容，再按镜头检索图片，打开候选图核对主体和构图。指定的本地 JPEG 或来源链接优先。抓图会同时保存作者和许可。[素材准备](DIRECTOR.md#prepare-media)
3. 用选定素材渲染，验片时核对五幕、音轨时长、字幕阅读时间和片尾轮播。快速样片也可省略 `--media` 让渲染器自动取图，素材目录会随结果打印。[渲染与验片](DIRECTOR.md#render)

## 复现并验片

从仓库根目录运行。需要 uv、FFmpeg（含 ffprobe、libx264 和 AAC）及能显示分镜字幕的字体。Python 依赖由 requirements.txt 安装。可用 --font-display、--font-mono 和 --font-cjk 指定字体文件。[系统字体与依赖说明](DIRECTOR.md#render)

```powershell
uv run --no-project --python 3.12 --with-requirements requirements.txt python core/render/render_blockbuster.py --config films/density-launch/launch-film.json --media films/density-launch/media --output films/density-launch/renders/Density-Launch-Teaser-rerender.mp4
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/verify_render.py --config films/density-launch/launch-film.json --media films/density-launch/media --video films/density-launch/renders/Density-Launch-Teaser-rerender.mp4 --frames-dir films/density-launch/renders/review-rerender
```

省略 `--score` 时使用原配乐。对比 Archive 配乐时加上 `--score archive`，并指定另一个输出文件名。[配乐选项](DIRECTOR.md#choose-a-score)
