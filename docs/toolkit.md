# Density-video 安装与维护

## 安装 Skill

### 在源码仓库使用

```sh
git clone --depth 1 https://github.com/EVEDensity/Density-video.git
cd Density-video
```

用 Agent 打开仓库根目录并开始一个新会话。调用名统一为 `density-video`。项目级入口会载入仓库里的完整 Skill。

首次选片时，Agent 先让你选 `1. Blockbuster` 或 `2. Bauhaus 3D Reel`。选定后，才会列出该风格的案例和配乐。看完本地预览并确认后，再渲染完整影片。已经知道案例名称时，可直接指定它。

| 客户端 | 仓库内入口 | 调用方式 |
| --- | --- | --- |
| Codex | [.agents/skills/](../.agents/skills/density-video/SKILL.md) | 在对话中输入 `$density-video` |
| Google Antigravity（反重力） | [.agents/skills/](../.agents/skills/density-video/SKILL.md) | 在对话中选择 `/density-video` |
| WorkBuddy 项目开发模式 · WorkBuddy Code CLI | [.codebuddy/skills/](../.codebuddy/skills/density-video/SKILL.md) | 在同一项目下选择技能，或在任务中指定 Density-video |
| Cursor | [.cursor/skills/](../.cursor/skills/density-video/SKILL.md) | 在对话中按名称选择 Skill |
| Claude Code | [.claude/skills/](../.claude/skills/density-video/SKILL.md) | 在对话中选择 `/density-video` |

### 在其他工作区使用

从仓库根目录执行以下命令，在 `dist/` 生成独立 Skill ZIP。

```sh
uv run --no-project --python 3.12 python tools/package_skill.py --archive
```

解压 `density-video-v<版本>.zip` 后得到 `density-video/`，其中有 `SKILL.md`、`runtime/` 和客户端元数据。使用正式版时，请在 Releases 中选择 v3.0.2 或更新版本的同名 ZIP。表中的 `~` 指当前系统用户的主目录。 [Releases](https://github.com/EVEDensity/Density-video/releases) · [首次运行](../DIRECTOR.md#first-run)

| 客户端 | 独立安装 |
| --- | --- |
| Codex | 将完整目录复制到用户目录的 `~/.agents/skills/`，或目标仓库的 `.agents/skills/`。[Codex Skills](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) |
| Google Antigravity | 将完整目录复制到 `~/.gemini/config/skills/`，或目标工作区的 `.agents/skills/`。[Antigravity Skills](https://antigravity.google/docs/skills/) |
| WorkBuddy 桌面版 | 打开「技能 → 添加技能 → 上传技能」，选择 ZIP，再在本地任务中选择安装的技能。[WorkBuddy 技能](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) |
| WorkBuddy Code CLI | 将完整目录复制到 `~/.codebuddy/skills/`，或目标仓库的 `.codebuddy/skills/`。[WorkBuddy Code CLI Skills](https://www.codebuddy.cn/docs/cli/skills) |
| Cursor | 将完整目录复制到目标项目的 `.cursor/skills/`。 |
| Claude Code | 将完整目录复制到 `~/.claude/skills/`，或按下方说明加载插件。 |

正式版的 `density-video.zip` 发布后，可用 Node.js 22.20+ 在目标项目目录安装。按需要调整 `-a` 后的客户端，可选 `claude-code`、`cursor`、`codex`、`antigravity` 和 `codebuddy`。

```sh
npx -y skills add https://github.com/EVEDensity/Density-video/releases/latest/download/density-video.zip -a claude-code cursor codex -y --copy
```

### 安装 Claude Code 插件

从源码运行 `uv run --no-project --python 3.12 python tools/package_skill.py --plugin-archive`，解压插件 ZIP，再用 `claude --plugin-dir` 加载包含 `.claude-plugin/plugin.json` 的目录。会话内可用 `/density-video:density-video` 调用。 [Claude Code 插件文档](https://code.claude.com/docs/en/plugins/overview)

Claude Code 2.1.224 或更新版本也可通过 marketplace 安装。

```sh
claude plugin marketplace add EVEDensity/Density-video
claude plugin install density-video@density-video
```

### 从旧名称升级

手动安装过 `density-launch-film` 或 `blockbuster-promo-video` 时，用完整的 `density-video/` 包替换旧目录，再打开新会话。Claude Code 的 marketplace 也已改名为 `density-video`。使用正式版插件时，卸载旧插件并移除旧 marketplace，再按上面的命令添加新 marketplace。发布历史中的旧版本仍对应当时的安装名。

本地脚本若设置了运行时目录，可使用 `DENSITY_VIDEO_ROOT`。定位脚本也识别原有的 `DENSITY_FILM_ROOT`。

### 验收客户端安装

打开新会话，在项目入口或安装列表中确认能找到 `density-video`，然后发出「用 Density-video 渲染内置的 15 秒样片，验片后给我 MP4」。跨工作区独立安装时，把输出目录设在可写的工作区。验收时确认有一个 15 秒 MP4、五张验片图，以及值为 `true` 的 `ok` 字段。三平台 CI 验证独立运行时，Skill 菜单和 WorkBuddy 桌面导入可以在对应客户端用同一请求验收。

## 维护与发布

风格在 `styles/<id>/style.json` 登记名称、别名、素材类型、配乐、依赖、模板和包内资源。精选案例在 `films/<id>/case.json` 登记真实分镜、片段起止秒数、可复制指令与可选的示意图和署名文件。目录扫描只收录有案例条目的作品。运行打包器即可同步生成仓库风格板和独立 Skill 使用的 `styleboard/catalog.json`。新增案例时，编辑它自己的条目，确保分镜引用的素材和署名可按原条款分发。

仓库根目录的 `core/`、`styles/`、`tools/`、`requirements.txt` 和 `DIRECTOR.md` 是运行时的源文件。打包器在构建 ZIP 时直接从这里生成 `runtime/`，平时运行打包工具会刷新客户端的项目入口。 [Skill 正文](../plugin/skills/density-video/SKILL.md) · [制作流程](../DIRECTOR.md)

1. 从仓库根目录执行 `python tools/package_skill.py`，提交源文件和生成的客户端项目入口。
2. 执行 `python tools/package_skill.py --check`，并用装好 `requirements.txt` 的 Python 执行 `python -m unittest discover -s tests -v`。
3. 发布时同步更新 `plugin/.claude-plugin/plugin.json` 的版本和 `.claude-plugin/marketplace.json` 中的插件 ZIP 链接。用 `python tools/package_skill.py --archive` 和 `python tools/package_skill.py --plugin-archive` 本地构建。两条命令默认写入 `dist/`，也可以传入输出目录。
4. 在包含该版本的提交上推送对应的 `v<版本>` 标签。三平台均通过后，工作流会把固定版本的 Skill ZIP、README 使用的 `density-video.zip` 和固定版本的 Claude Code 插件 ZIP 附到 GitHub Release。

GitHub Actions 在 Windows、macOS、Linux runner 上将 Skill 解压到仓库外，渲染内置 JPEG 样片并跑混剪回归测试。Linux 额外预检一份中文分镜并渲染 Bauhaus Logo 样片。选片预览、成片和验片关键帧存入本机 `films/<slug>/renders/`。案例页可以引用已获准公开的源图。[检查工作流](../.github/workflows/check.yml)

`films/<slug>/media/` 保存用于复现的选定素材和署名。`films/<slug>/candidate-media/`、`films/<slug>/renders/` 和 `dist/` 是本机生成目录。仓库根目录的 `.local/` 可放临时工作素材和试验输出。若某部影片是本机草稿，可在本机的 `.git/info/exclude` 加上它的完整影片目录路径。 [Git 忽略规则](../.gitignore) · [素材授权](../LICENSES/media.md)
