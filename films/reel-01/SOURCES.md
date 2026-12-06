# Reel 01 · 无尽泳池

这支 60 秒样片从「选带、看片、进场景」三个动作介绍 Density 的广播档案。原片素材署名为 **Density | AI魔法师**，档案网站的 3D 建模由 Hi3D 制作。作者的资料页给出了转载署名说明。[官方资料与署名](https://github.com/EVEDensity/Density-List/blob/62c70ba59aab0adebf2537f92b9f30e30b079580/README.zh-CN.md)

档案使用可互动的 3D 磁带陈列作品。档案页面可播放 Reel 01 的 32 秒原片、查阅创作提示词和分段注记，以及打开互动场景。[广播档案](https://evedensity.github.io/Density-List/) · [卷宗与注记](https://github.com/EVEDensity/Density-List/blob/62c70ba59aab0adebf2537f92b9f30e30b079580/reels/01/reel.json) · [原始提示词](https://github.com/EVEDensity/Density-List/blob/62c70ba59aab0adebf2537f92b9f30e30b079580/reels/01/prompt.txt)

## 本地复现

按下表从原片和桌面截图准备九张 JPEG。此前独立 Agent 的素材可直接从本地 `films/density-launch/renders/agent-demo/media/` 使用。重新取帧时，可把素材放在本片的 `renders/source-media/`。分镜的片尾按 `media` 顺序循环，128 BPM 时约每 0.72 秒换图。[分镜](launch-film.json) · [Skill 渲染命令](../../skills/blockbuster-promo-video/references/production.md#render)

## 素材映射

| 文件 | 素材 |
| --- | --- |
| `01-return-wide.jpg` | 原片 00:24.4，广角拱廊 |
| `02-light-well.jpg` | 原片 00:12.5，圆形天窗 |
| `03-waterline.jpg` | 原片 00:07.8，水面视角 |
| `04-tape-rack.jpg` | 作者提供的档案桌面截图，取磁带架局部 |
| `05-tiled-steps.jpg` | 原片 00:14.6，入水台阶 |
| `06-ring-detail.jpg` | 原片 00:20.4，泳圈局部 |
| `07-light-fades.jpg` | 原片 00:29.4，暗场拱廊 |
| `08-water-caustics.jpg` | 原片 00:16.5，水纹局部 |
| `09-first-frame.jpg` | 原片 00:00.4，开场拱廊 |

采样时间来自原始 32 秒作品。渲染时默认使用原配乐，加 `--score archive` 可生成带磁带机械声和四音旋律的试配版。[原片 MP4](https://github.com/EVEDensity/Density-List/blob/62c70ba59aab0adebf2537f92b9f30e30b079580/reels/01/video.mp4) · [档案界面截图](https://github.com/EVEDensity/Density-List/blob/62c70ba59aab0adebf2537f92b9f30e30b079580/.impeccable/review/desktop.png)
