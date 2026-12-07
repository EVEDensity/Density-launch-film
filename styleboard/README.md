# 浏览案例，选一支作为起点

先挑画面或片尾，再选配乐。复制案例下面的句子给 Agent，也可以只报案例 ID，沿用原配乐。
Browse by look, copy a case ID, then preview or render it with your agent.

以下命令从仓库根目录运行。独立安装后从 Skill 的 `runtime/` 运行，将 `--out` 换成自己工作区的绝对路径。

## 几何动效 · Logo 揭晓

Geometry · logo reveal · `brand-reveal`

![示例输入 · 用于粒子揭晓的透明标记](../styles/bauhaus-3d-reel/templates/media/demo-mark.png)

粒子先聚成 Logo，片尾整行 MOTION 从颗粒和短暂的横向错位中收稳。红圆占据第二个 O 的位置，外圈扩散后淡出。A/C 可在同一段画面上试听。

适用素材：品牌名和透明 Logo PNG，可先用内置示例。

可选配乐：A · 原配乐 (`original`) / C · 切分低音与鼓边声 (`groove`)。

> 按 brand-reveal 做，用 C 版节奏揭晓我的 Logo。

[分镜](../styles/bauhaus-3d-reel/templates/brand-reveal.json) · [风格说明](../styles/bauhaus-3d-reel/STYLE.md)

```sh
uv run --no-project --python 3.12 --with-requirements requirements-bauhaus.txt python tools/preview_case.py --case brand-reveal --out films/brand-reveal/renders/preview
```

## 档案发布片 · 胶囊缓推

Archive launch · single-image finale · `density-launch`

![档案源图 · 磁带架](../films/density-launch/media/cassette-rack.jpg)

磁带架与泳池组成档案章节，最后一张画面在胶囊中缓慢推进。

适用素材：照片或视频，以及品牌名和标题。

可选配乐：Original · 原配乐 (`original`) / Archive · 磁带声与四音主题 (`archive`)。

> 按 Density 发布片做，保留档案章节和单图缓推的片尾。

[分镜](../films/density-launch/launch-film.json) · [风格说明](../styles/blockbuster-promo-video/STYLE.md)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/preview_case.py --case density-launch --out films/density-launch/renders/preview
```

## 立体网格 · 数据回顾

Data grid · project recap · `project-recap`

网格随数值起伏，中段切到流动字形，片尾接回开头。

适用素材：一组真实数值和项目名称，可先用示例数据。

可选配乐：A · 原配乐 (`original`) / C · 切分低音与鼓边声 (`groove`)。

> 按 project-recap 做，用我的季度数字驱动网格，保留循环结尾。

[分镜](../styles/bauhaus-3d-reel/templates/project-recap.json) · [风格说明](../styles/bauhaus-3d-reel/STYLE.md)

```sh
uv run --no-project --python 3.12 --with-requirements requirements-bauhaus.txt python tools/preview_case.py --case project-recap --out films/project-recap/renders/preview
```

## 照片快切 · 胶囊轮播

Photo montage · rotating capsule · `reel-01`

![档案源图 · 泳池拱廊](../films/reel-01/media/01-return-wide.jpg)

大字快切后，胶囊里的照片持续轮换，标题和署名停在原位。

适用素材：一组照片或几段视频。

可选配乐：Original · 原配乐 (`original`) / Archive · 磁带声与四音主题 (`archive`)。

> 按 Reel 01 做，保留胶囊内连续换图，把素材换成我的。

[分镜](../films/reel-01/launch-film.json) · [风格说明](../styles/blockbuster-promo-video/STYLE.md)

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python tools/preview_case.py --case reel-01 --out films/reel-01/renders/preview
```

Bauhaus 首次导出前，按[浏览器安装步骤](../styles/bauhaus-3d-reel/STYLE.md)安装 Chromium。本地预览可以用 `--score groove` 单听 C，或用 `--compare` 对比同画面的两个配乐。
选定后运行 `tools/make_film.py --case <ID> --score <配乐> --output <工作区>/renders/film.mp4`。

Density 发布片与 Reel 01 的素材来自 Density | AI魔法师，档案网站的 3D 建模由 Hi3D 制作。转载时保留署名并在发布平台 @ 作者。[素材授权](../LICENSES/media.md) · [Reel 01 素材映射](../films/reel-01/SOURCES.md)
