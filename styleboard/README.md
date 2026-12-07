# Density Launch Film 风格与样片

## Blockbuster 五幕风格

暖象牙白底、超大字母遮罩、跟随节拍的标题卡和带等宽注记的照片章节，最后收进胶囊形窗口。 [五幕节拍表](../styles/blockbuster-promo-video/STYLE.md)

| 磁带架 | 无尽泳池 |
| --- | --- |
| ![原版素材中的磁带架](../films/density-launch/media/cassette-rack.jpg) | ![原版素材中的泳池拱廊](../films/density-launch/media/poolrooms-wide.jpg) |

图片来自 **Density | AI魔法师** 的广播档案，档案网站的 3D 建模由 Hi3D 制作。转载时保留作者署名，并在发布平台 @ 作者。 [上游署名条款](https://github.com/EVEDensity/Density-List/blob/62c70ba59aab0adebf2537f92b9f30e30b079580/README.zh-CN.md#建模与转载署名)

| 影片 | 片尾处理 | 制作资料 |
| --- | --- | --- |
| Density 发布片 | 同一张素材在胶囊内缓慢推进 | [原版分镜](../films/density-launch/launch-film.json) · [源图](../films/density-launch/media/) |
| Reel 01 · 无尽泳池 | 胶囊内的画面持续轮换，标题和署名留在原位 | [分镜](../films/reel-01/launch-film.json) · [素材映射](../films/reel-01/SOURCES.md) |

从仓库根目录复现 Density 发布片。要复现 Reel 01，将命令里的 `films/density-launch` 换成 `films/reel-01`。

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python core/render/render_blockbuster.py --config films/density-launch/launch-film.json --media films/density-launch/media --output films/density-launch/renders/density-launch.mp4
```

加上 `--score archive` 可以使用 Archive 配乐。渲染后用同一份分镜和图片验片。 [验片命令](../DIRECTOR.md#verify)
