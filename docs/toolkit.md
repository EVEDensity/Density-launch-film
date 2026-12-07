# 安装与独立使用

## Installation

| 使用方式 | 入口 |
| --- | --- |
| 仓库中的 Codex 或 Claude Code | 打开仓库，调用 `blockbuster-promo-video`。项目说明和 Skill 指向同一工作流。 |
| 仓库中的 Cursor | 项目级入口在 [.cursor/skills/](../.cursor/skills/blockbuster-promo-video/SKILL.md)。 |
| 单独安装 | 将整个 [blockbuster-promo-video](../plugin/skills/blockbuster-promo-video/) 文件夹复制到 Agent 的 Skills 目录。Cursor 项目可用 `.cursor/skills/`，Codex 可用 `~/.agents/skills/`。 |
| Claude Code 插件 | 有仓库读取权限时运行下方两条命令，重启会话后调用 Skill。 |

```sh
claude plugin marketplace add EVEDensity/Density-launch-film
claude plugin install blockbuster-promo-video@density-film
```

安装包内的 `runtime/` 含工具、[制作流程](../DIRECTOR.md)、依赖清单、通用分镜和两张抽象线条练习图。直接在该目录按制作流程运行，即可离线读取输入素材；首次准备 Python 依赖需联网或已有缓存。FFmpeg 和字体由系统提供。影片输出放在自己的工作目录。

## 维护安装包

仓库根目录的 `core/`、`styles/`、`tools/`、`DIRECTOR.md` 和 `requirements.txt` 是发布源。修改后运行 `python tools/package_skill.py` 更新插件快照；`python tools/package_skill.py --check` 检查遗漏。回归测试使用已安装依赖的 Python 运行 `python -m unittest discover -s tests`。
