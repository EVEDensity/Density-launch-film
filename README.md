# Density Launch Film

用图片、JSON 分镜和程序合成配乐制作 Density 发布片。仓库自带 60 秒、128 BPM 的原版分镜和素材，可以直接复现。先看[风格与样片目录](styleboard/README.md)，或让 Agent 从 [SKILL.md](plugin/skills/blockbuster-promo-video/SKILL.md) 开始。

## 仓库地图

| 位置 | 用途 |
| --- | --- |
| [plugin/](plugin/) · [.claude-plugin/](.claude-plugin/) | Agent Skill 入口、项目定位脚本和 Claude Code 插件清单 |
| [core/render/](core/render/) | Python 渲染器和可选 Archive 配乐合成器 |
| [styles/](styles/) | 每种风格的画面规则、节拍表和分镜模板 |
| [styleboard/](styleboard/) | 按风格查看已有影片、素材和分镜 |
| [tools/](tools/) | 抓取素材、核验 MP4 和导出验片关键帧 |
| [films/](films/) | 每部影片独立的分镜和素材。成片、片尾预览和关键帧放在本片的本地 `renders/` |
| [DIRECTOR.md](DIRECTOR.md) · [docs/](docs/) | 分镜字段、制作与验片流程，以及通用示例 |
| [LICENSE](LICENSE) · [LICENSES/](LICENSES/) | 工具的原有许可和影片素材出处 |

## 从 Agent 调用

在当前仓库中打开 Codex 或 Claude Code，可以直接说「用 blockbuster-promo-video 按 Density 原版分镜渲染发布片」。根目录的 [AGENTS.md](AGENTS.md) 和 [CLAUDE.md](CLAUDE.md) 指向同一个 Skill。独立安装和 Claude Code 插件命令见[工具使用说明](docs/toolkit.md#installation)。

## 复现并验片

从仓库根目录运行，需要 uv、FFmpeg（含 ffprobe）及系统中可用的中文字体。输出使用独立文件名。

```powershell
New-Item -ItemType Directory -Force -Path films/density-launch/renders | Out-Null
uv run --no-project --python 3.12 --with numpy --with 'pillow>=9.1' python core/render/render_blockbuster.py --config films/density-launch/launch-film.json --media films/density-launch/media --output films/density-launch/renders/Density-Launch-Teaser-rerender.mp4
uv run --no-project --python 3.12 python tools/verify_render.py --config films/density-launch/launch-film.json --media films/density-launch/media --video films/density-launch/renders/Density-Launch-Teaser-rerender.mp4 --frames-dir films/density-launch/renders/review-rerender
```

省略 `--score` 时使用原配乐。对比 Archive 配乐时加上 `--score archive`，并指定另一个输出文件名。[配乐选项](DIRECTOR.md#choose-a-score)
