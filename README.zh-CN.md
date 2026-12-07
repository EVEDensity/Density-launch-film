<h1 align="center">Density-video</h1>

<p align="center"><strong><a href="styleboard/README.md">浏览案例，选一支作为起点 →</a></strong></p>

先看照片蒙太奇的胶囊轮播片尾，或看看几何动效如何揭晓 Logo，再告诉 Agent 想沿用哪一版。每个案例都有本地预览命令，品牌揭晓支持同画面试听 A/C。

<p align="center"><a href="README.md">English</a></p>

<p align="center"><strong>选案例、看本地预览，再让 Agent 按选定的分镜和配乐出片。</strong></p>

<p align="center">Density-video 提供 Agent Skill 和命令行工具，可以把照片和短片剪成 Blockbuster 影片，也可以编排 Bauhaus 3D 动效。</p>

<p align="center">⭐ 如果你喜欢 Density-video，欢迎在 GitHub 点个 Star，让更多人发现这个项目。</p>

![年度回顾演示片的五幕关键帧，依次展示字母遮罩、撞击词、遥测章节、频闪剪辑和胶囊窗](docs/demo/five-act-preview.jpg)

[播放年度回顾演示](https://github.com/user-attachments/assets/edd64154-875a-46ec-8604-bb37e52c9020)

<p align="center">字母遮罩 → 撞击词 → 遥测章节 → 频闪剪辑 → 胶囊窗。</p>

<h2 align="center" id="安装-skill">安装 Skill</h2>

[下载 v3.0.1 独立 Skill](https://github.com/EVEDensity/Density-video/releases/download/v3.0.1/density-video-v3.0.1.zip) · [各客户端安装位置与运行依赖](docs/toolkit.md#安装-skill)

安装后可以说：「用 Density-video 给我看品牌揭晓案例的 A/C 预览，等我选好再出片。」

克隆仓库，并在 Agent 中打开仓库根目录。

```sh
git clone --depth 1 https://github.com/EVEDensity/Density-video.git
cd Density-video
```

打开新会话后，可以说「用 Density-video 渲染内置的 15 秒样片，验片后给我 MP4」。其他工作区或 WorkBuddy 桌面版可使用从源码构建的独立 ZIP。 [安装与升级方式](docs/toolkit.md#安装-skill)

<h2 align="center" id="渲染内置样片">渲染内置样片</h2>

安装 uv 和带有 ffprobe、libx264、AAC 的 FFmpeg，然后在仓库根目录执行。独立安装后，在 Skill 的 `runtime/` 下运行同一命令，将 `--out` 改成工作区里的绝对路径。[各系统首次运行指引](DIRECTOR.md#first-run)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/smoke_test.py --out films/smoke-test/renders
```

命令用两张内置图片预检、渲染并验片，生成 15 秒 MP4 和五幕验片图。默认使用 Original 合成配乐，加 `--score archive` 可试听带磁带声与四音主题的 Archive。

<h2 align="center" id="制作自己的影片">制作自己的影片</h2>

用 Blockbuster 编排照片和实拍短片，或用 Bauhaus 编排字形动效、Logo 粒子和数据网格。 [Bauhaus 制作流程](styles/bauhaus-3d-reel/STYLE.md)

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
