<div align="center">

https://github.com/user-attachments/assets/edd64154-875a-46ec-8604-bb37e52c9020

</div>

<h1 align="center">Density Launch Film</h1>

把 JPEG、JSON 分镜和程序配乐渲染成五幕产品发布片或照片预告。Blockbuster 风格默认输出 **60 秒 · 128 BPM · 1280×720 · 30 fps · 双声道 MP4**。修改 `duration_sec` 和 `bpm` 后，五幕切点与 Original、Archive 两套配乐会按新的节拍重排。 [风格与样片](styleboard/README.md)

## 安装 Skill

装有 Node.js 和 npm 时，在目标项目目录运行这一条命令，将最新正式版的独立 Skill 安装到 Codex。

```sh
npx --yes skills add https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip --skill density-launch-film --agent codex --copy --yes
```

打开新会话后调用 `$density-launch-film`。已安装的项目可重新运行同一条命令升级。Google Antigravity、Claude Code、Cursor 和 WorkBuddy Code CLI 可替换命令里的 `--agent codex`。WorkBuddy 桌面版可直接导入 ZIP。 [下载 ZIP](https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip) · [各客户端安装方式](docs/toolkit.md#安装-skill)

在 Agent 对话中可以说「用 Density Launch Film 渲染内置的 15 秒样片，验片后给我 MP4」。

## 在新电脑上跑通第一支片

安装 [uv](https://docs.astral.sh/uv/getting-started/installation/) 和带 `ffprobe`、`libx264`、AAC 的 [FFmpeg](https://ffmpeg.org/download.html)，让运行 Skill 的终端可以在 PATH 找到它们。Windows、macOS、Linux 的安装指引和 Python 虚拟环境用法见[首次运行](DIRECTOR.md#first-run)。

在仓库根目录运行。命令用两张内置练习图预检、渲染并验片，把 15 秒 MP4 和五幕验片图写入 `films/smoke-test/renders/`。首次解析 Python 及其依赖需要网络或已有缓存。

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/smoke_test.py --out films/smoke-test/renders
```

独立安装后，从 Skill 的 `runtime/` 运行同一命令，将 `--out` 改成自己工作区里的绝对路径。

## 制作自己的影片

1. 用模板创建 `films/<slug>/launch-film.json`，设置片长、BPM 和各幕字幕。支持 JSON Schema 的编辑器可以提示分镜字段。 [分镜字段与五幕时间表](DIRECTOR.md#storyboard)
2. 按镜头准备 JPEG，确认题材、构图及署名。把选中的图片和来源记录放进该片的 `media/`。 [抓图与来源记录](DIRECTOR.md#prepare-media)
3. 用下面的命令预检、渲染并验片。MP4 和验片图会写入该片的 `renders/`。加 `--score archive` 可使用 Archive 配乐。 [渲染](DIRECTOR.md#render) · [验片](DIRECTOR.md#verify)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/make_film.py --config films/my-film/launch-film.json
```

## 仓库结构

| 位置 | 内容 |
| --- | --- |
| [core/render/](core/render/) · [styles/](styles/) | 渲染、配乐、风格规则和用户分镜模板 |
| [tools/](tools/) | 环境检查、取图、验片、样片和打包命令 |
| [films/](films/) · [styleboard/](styleboard/README.md) | Density 原版与 Reel 01 的分镜、JPEG、署名及复现入口 |
| [plugin/skills/density-launch-film/](plugin/skills/density-launch-film/) | Skill 正文、独立运行时与发布资源 |
| [docs/toolkit.md](docs/toolkit.md) · [DIRECTOR.md](DIRECTOR.md) | 安装与维护说明、完整制作流程 |

工具、文档和通用练习素材采用 Apache 2.0。影片素材遵循各自的授权与署名要求。 [许可证](LICENSE) · [素材授权](LICENSES/media.md)
