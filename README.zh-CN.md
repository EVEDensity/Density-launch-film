https://github.com/user-attachments/assets/edd64154-875a-46ec-8604-bb37e52c9020

<h1 align="center">Density Launch Film</h1>

<p align="center"><a href="README.md">English</a></p>

<p align="center"><strong>把照片和短片剪成一支跟着节拍走的五幕影片。</strong></p>

<p align="center">Density Launch Film 是一款适用于 Claude Code、Cursor 和 Codex 的技能。给它 JPEG 照片、MP4 短片和 JSON 分镜，就能制作发布片、预告或年度回顾。片长和 BPM 可调，配乐可选 Original 或 Archive。</p>

<p align="center">⭐ 如果你喜欢 Density Launch Film，欢迎在 GitHub 点个 Star，让更多人发现这个项目。</p>

[![年度回顾演示片的五幕关键帧，依次展示字母遮罩、撞击词、遥测章节、频闪剪辑和胶囊窗](docs/demo/five-act-preview.jpg)](https://github.com/EVEDensity/Density-launch-film/releases/download/v2.1.0/2026_year_in_review_blockbuster.mp4)

字母遮罩 → 撞击词 → 遥测章节 → 频闪剪辑 → 胶囊窗。[下载 2026 年度回顾演示](https://github.com/EVEDensity/Density-launch-film/releases/download/v2.1.0/2026_year_in_review_blockbuster.mp4)

## 安装 Skill

安装 Node.js 22.20 或更高版本后，在目标项目目录执行对应的一行命令。

**Claude Code**

```sh
npx -y skills add https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip -a claude-code -y --copy
```

**Cursor**

```sh
npx -y skills add https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip -a cursor -y --copy
```

**Codex**

```sh
npx -y skills add https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip -a codex -y --copy
```

打开新会话后，可以说「用 Density Launch Film 渲染内置的 15 秒样片，验片后给我 MP4」。重跑安装命令即可升级。WorkBuddy 桌面版可直接导入 ZIP。[下载 Skill ZIP](https://github.com/EVEDensity/Density-launch-film/releases/latest/download/density-launch-film.zip) · [各客户端安装方式](docs/toolkit.md#安装-skill)

## 渲染内置样片

安装 uv 和带有 ffprobe、libx264、AAC 的 FFmpeg，然后在仓库根目录执行。独立安装后，在 Skill 的 `runtime/` 下运行同一命令，将 `--out` 改成工作区里的绝对路径。[各系统首次运行指引](DIRECTOR.md#first-run)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/smoke_test.py --out films/smoke-test/renders
```

命令用两张内置图片预检、渲染并验片，生成 15 秒 MP4 和五幕验片图。默认使用 Original 合成配乐，加 `--score archive` 可试听带磁带声与四音主题的 Archive。

## 制作自己的影片

复制分镜模板到 `films/my-film/launch-film.json`，修改 `duration_sec`、`bpm` 与各幕字幕。默认 60 秒、128 BPM，输出为 1280×720、30 fps。[分镜模板](styles/blockbuster-promo-video/templates/study.json) · [五幕节拍表](styles/blockbuster-promo-video/STYLE.md)

MP4 混剪需要 v2.2.0 或更新版本。下面的示例将 `ridge.jpg` 和 `motion.mp4` 放在分镜旁的 `media/` 目录，再通过从零开始的 `media_index` 为章节选用其中一个素材。

```json
{
  "media": [
    { "key": "ridge" },
    { "key": "motion", "format": "mp4", "start_sec": 0.5, "end_sec": 4.5 }
  ]
}
```

短片按原速播放，镜头时长超过短片时停在末帧。导出音轨来自选定配乐。将选用的素材和署名与分镜一起保存。[素材准备与裁切规则](DIRECTOR.md#prepare-media)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/make_film.py --config films/my-film/launch-film.json
```

命令会预检、渲染和验片，并将 MP4 和五幕验片图写入 `renders/`。[完整制作流程](DIRECTOR.md) · [风格与样片](styleboard/README.md) · [维护与发布](docs/toolkit.md#维护与发布)

工具、文档和通用练习素材采用 Apache 2.0。影片素材遵循各自的授权与署名要求。[许可证](LICENSE) · [素材授权](LICENSES/media.md)
