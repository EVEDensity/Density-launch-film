# Density Launch Film 安装与维护

## 安装 Skill

### 一条命令安装

在目标项目目录运行 README 的安装命令。命令使用 Node.js 22.20+ 的 `npx` 下载最新正式版 ZIP 并复制完整运行时。按客户端选择 `-a` 参数。 [一行安装命令](../README.zh-CN.md#安装-skill)

| 客户端 | 参数 |
| --- | --- |
| Codex | `-a codex` |
| Google Antigravity | `-a antigravity` |
| Claude Code | `-a claude-code` |
| Cursor | `-a cursor` |
| WorkBuddy Code CLI · WorkBuddy 项目开发模式 | `-a codebuddy` |

可以一次指定多个客户端，例如 `-a codex antigravity codebuddy`。一行命令会将 Cursor 和 Codex 安装到共享的 `.agents/skills/`。WorkBuddy 桌面版的普通任务使用下方的 ZIP 导入方式。首次渲染所需的 Python 和 FFmpeg 环境见[首次运行](../DIRECTOR.md#first-run)。

### 在源码仓库使用

```sh
git clone --depth 1 https://github.com/EVEDensity/Density-launch-film.git
cd Density-launch-film
```

用 Agent 打开仓库根目录并开始一个新会话。调用名统一为 `density-launch-film`。项目级入口会载入仓库里的完整 Skill。

| 客户端 | 仓库内入口 | 调用方式 |
| --- | --- | --- |
| Codex | [.agents/skills/](../.agents/skills/density-launch-film/SKILL.md) | 在对话中输入 `$density-launch-film` |
| Google Antigravity（反重力） | [.agents/skills/](../.agents/skills/density-launch-film/SKILL.md) | 在对话中选择 `/density-launch-film` |
| WorkBuddy 项目开发模式 · WorkBuddy Code CLI | [.codebuddy/skills/](../.codebuddy/skills/density-launch-film/SKILL.md) | 在同一项目下选择技能，或在任务中指定 Density Launch Film |
| Cursor | [.cursor/skills/](../.cursor/skills/density-launch-film/SKILL.md) | 在对话中按名称选择 Skill |
| Claude Code | [.claude/skills/](../.claude/skills/density-launch-film/SKILL.md) | 在对话中选择 `/density-launch-film` |

### 在其他工作区使用

从 GitHub Releases 下载 `density-launch-film-v<版本>.zip`。测试开发版时，从通过检查的 Actions 运行下载 `density-release` 构件，或在源码仓库运行 `python tools/package_skill.py --archive`。Skill ZIP 解压后的顶层目录为 `density-launch-film/`，其中有 `SKILL.md`、`runtime/` 和客户端元数据。表中的 `~` 指当前系统用户的主目录。 [Releases](https://github.com/EVEDensity/Density-launch-film/releases) · [首次运行](../DIRECTOR.md#first-run)

| 客户端 | 独立安装 |
| --- | --- |
| Codex | 将完整目录复制到用户目录的 `~/.agents/skills/`，或目标仓库的 `.agents/skills/`。[Codex Skills](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) |
| Google Antigravity | 将完整目录复制到 `~/.gemini/config/skills/`，或目标工作区的 `.agents/skills/`。[Antigravity Skills](https://antigravity.google/docs/skills/) |
| WorkBuddy 桌面版 | 打开「技能 → 添加技能 → 上传技能」，选择 ZIP，再在本地任务中选择安装的技能。[WorkBuddy 技能](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) |
| WorkBuddy Code CLI | 将完整目录复制到 `~/.codebuddy/skills/`，或目标仓库的 `.codebuddy/skills/`。[WorkBuddy Code CLI Skills](https://www.codebuddy.cn/docs/cli/skills) |
| Cursor | 将完整目录复制到目标项目的 `.cursor/skills/`。 |
| Claude Code | 运行下方的插件安装命令，也可以把完整目录复制到 `~/.claude/skills/`。 |

Claude Code 2.1.224 或更新版本可通过 marketplace 安装插件。插件从该版本对应的 GitHub Release ZIP 安装。安装后可用 `/density-launch-film:density-launch-film` 调用 Skill。

```sh
claude plugin marketplace add EVEDensity/Density-launch-film
claude plugin install density-launch-film@density-film
```

将手动安装的旧版 `blockbuster-promo-video` 目录替换成新包即可升级。通过 Claude 安装的旧版可以卸载原插件，运行 `claude plugin marketplace update density-film` 后按新名称安装。

### 验收客户端安装

打开新会话，在项目入口或安装列表中确认能找到 `density-launch-film`，然后发出「用 Density Launch Film 渲染内置的 15 秒样片，验片后给我 MP4」。跨工作区独立安装时，把输出目录设在可写的工作区。验收时确认有一个 15 秒 MP4、五张验片图，以及值为 `true` 的 `ok` 字段。三平台 CI 验证独立运行时，Skill 菜单和 WorkBuddy 桌面导入可以在对应客户端用同一请求验收。

## 维护与发布

仓库根目录的 `core/`、`styles/`、`tools/`、`requirements.txt` 和 `DIRECTOR.md` 是运行时的源文件。打包器在构建 ZIP 时直接从这里生成 `runtime/`，平时运行打包工具会刷新客户端的项目入口。 [Skill 正文](../plugin/skills/density-launch-film/SKILL.md) · [制作流程](../DIRECTOR.md)

1. 从仓库根目录执行 `python tools/package_skill.py`，提交源文件和生成的客户端项目入口。
2. 执行 `python tools/package_skill.py --check`，并用装好 `requirements.txt` 的 Python 执行 `python -m unittest discover -s tests -v`。
3. 发布时同步更新 `plugin/.claude-plugin/plugin.json` 的版本和 `.claude-plugin/marketplace.json` 中的插件 ZIP 链接。用 `python tools/package_skill.py --archive` 和 `python tools/package_skill.py --plugin-archive` 本地构建。两条命令默认写入 `dist/`，也可以传入输出目录。
4. 在包含该版本的提交上推送对应的 `v<版本>` 标签。三平台均通过后，工作流会把固定版本的 Skill ZIP、README 使用的 `density-launch-film.zip` 和固定版本的 Claude Code 插件 ZIP 附到 GitHub Release。

GitHub Actions 在 Windows、macOS、Linux runner 上将 Skill 解压到仓库外，渲染内置 JPEG 样片并跑混剪回归测试。Linux 额外预检一份中文分镜。发布演示 MP4 时，将它上传到对应的 GitHub Release，再在 README 引用附件。预览关键帧可以提交到 `docs/demo/`。CI 检查 Git 跟踪的运行时副本和演示 MP4。 [检查工作流](../.github/workflows/check.yml)

`films/<slug>/media/` 保存用于复现的选定素材和署名。`films/<slug>/candidate-media/`、`films/<slug>/renders/` 和 `dist/` 是本机生成目录。仓库根目录的 `.local/` 可放临时工作素材和试验输出。若某部影片是本机草稿，可在本机的 `.git/info/exclude` 加上它的完整影片目录路径。 [Git 忽略规则](../.gitignore) · [素材授权](../LICENSES/media.md)
