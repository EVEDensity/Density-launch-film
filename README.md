# Density Launch Film

用图片、JSON 分镜和程序合成配乐制作 Density 发布片。支持固定五幕、60 秒、128 BPM、1280×720 横屏、30 fps。克隆后即可使用 [Density 原版的 8 张源图](films/density-launch/media/)和 [Reel 01 的 9 张源图](films/reel-01/media/)。先看[风格与样片目录](styleboard/README.md)，或让 Agent 从 [SKILL.md](plugin/skills/blockbuster-promo-video/SKILL.md) 开始。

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
| [LICENSE](LICENSE) · [LICENSES/](LICENSES/) | 工具的原有许可和影片素材出处 |

## 从 Agent 调用

在当前仓库中打开 Codex 或 Claude Code，可以直接说「用 blockbuster-promo-video 按 Density 原版分镜渲染发布片」。根目录的 [AGENTS.md](AGENTS.md) 和 [CLAUDE.md](CLAUDE.md) 指向同一个 Skill。有仓库读取权限的用户可从 GitHub 安装；也可以直接分发完整 Skill 文件夹。独立安装和 Claude Code 插件命令见[工具使用说明](docs/toolkit.md#installation)。

## 复现并验片

从仓库根目录运行。需要 uv、FFmpeg（含 ffprobe、libx264 和 AAC）及能显示分镜字幕的字体。Python 依赖由 requirements.txt 安装。可用 --font-display、--font-mono 和 --font-cjk 指定字体文件。[系统字体与依赖说明](DIRECTOR.md#render)

```powershell
uv run --no-project --python 3.12 --with-requirements requirements.txt python core/render/render_blockbuster.py --config films/density-launch/launch-film.json --media films/density-launch/media --output films/density-launch/renders/Density-Launch-Teaser-rerender.mp4
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/verify_render.py --config films/density-launch/launch-film.json --media films/density-launch/media --video films/density-launch/renders/Density-Launch-Teaser-rerender.mp4 --frames-dir films/density-launch/renders/review-rerender
```

省略 `--score` 时使用原配乐。对比 Archive 配乐时加上 `--score archive`，并指定另一个输出文件名。[配乐选项](DIRECTOR.md#choose-a-score)
