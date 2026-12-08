# Flamey · 简体中文汉化（Web）

网页版 **Flamey**（Bit-Box-Studio 出品，bedlender 维护的官方 WebGL 构建）的简体中文汉化复刻仓库。

| | |
| --- | --- |
| 在线试玩 | https://linlei0102.github.io/Flamey-Web/ |
| 上游仓库 | https://github.com/bedlender/Flamey-Web/ |
| 汉化基线 | `f6b74cc1dfe080f7522dac96d3d8a19a79533733` |
| 引擎 | Unity **6000.5.6f1** + IL2CPP + WebGL |
| 汉化范围 | 477 条文案表 + 206 处硬编码文案（星座树 40 节点、46 个资源堆显示名）+ 网页层提示与统计同意弹窗 |
| 中文字体 | **Fusion Pixel 12px（缝合像素字体，SIL OFL 1.1）**，按游戏原生 24px（12×2）渲染网格做像素级替换 |

![主菜单](docs/shots/01-menu-zh.png)

## 玩这个仓库

仓库根目录就是站点，直接静态托管即可（已带 `.nojekyll`，GitHub Pages 开箱可用）：

```bash
python -m http.server 8100       # 然后打开 http://127.0.0.1:8100/
```

> 不要用 `file://` 双击打开 —— Unity WebGL 需要 http(s)。
> 数据包是 Unity 标准的「带标记 Brotli」（33.3MB），无需服务器配置 `Content-Encoding`。

### 语言切换

游戏内 **主菜单 → 语言** 可在「简体中文」与「English」之间切换：中文是默认语言，English 保留为原版对照，随时切回去核对任意一条译文。

原版只有 `en` / `ru` 两个语言槽且枚举写死在 wasm 里，本汉化把 **en 槽换成中文、ru 槽留给英文原文**，因此原版俄语不再提供（需要俄语请用上游原始构建）。

## 目录结构

```
index.html analytics.js favicon.ico   ← 网页外层（已汉化：加载提示、PostHog 同意弹窗、统计按钮）
.nojekyll                            ← GitHub Pages 用
Build/                               ← Unity 构建（data.unityweb 为汉化后数据）
docs/汉化报告.md                       ← 引擎判定、字体方案、打包链路、验收数据
docs/术语表.md                         ← 译名与标点规范（唯一权威，含 Flamey→焰焰 决策记录）
docs/shots/                           ← 验收截图
locales/zh.json                      ← 文案表译文（477 条）
locales/zh_extra.json                ← 硬编码文案译文（星座节点 / 资源堆名）
tools/                               ← 整条汉化流水线（Python）
fonts_src/                           ← 字体与 OFL 许可证
```

## 汉化是怎么做的（简述）

文字既不在 HTML 也不在 DOM：解开 `Build/*.data.unityweb` 是 `UnityWebData1.0` 归档，里面是 Unity 序列化资源与 IL2CPP `global-metadata.dat`。

- 主文案表 `TextAsset/GameText`（477 条 `{key,en,ru}`）：只改 value，key/占位符/逻辑不动 → 走内置 i18n；
- 星座树与资源堆名：没有 typetree，按 Unity「int32 长度 + UTF-8 + 4 字节对齐」的字符串布局做字节级改写，从后往前处理保证对齐；
- 字体：`Font/boldpixels` 是动态字体，替换 `m_FontData` 里的 TTF 即可让引擎用 FreeType 光栅化中文；按游戏实际 24px 渲染选 12px 设计尺寸的像素字体，做到 1 设计像素 = 2 屏幕像素；
- 重打包：`UnityFS` 必须保留原压缩标志，输出必须重新带上 Unity 的 brotli metadata 标记，否则引擎会报 `Unknown data format`。

细节与踩坑全记录在 [docs/汉化报告.md](docs/汉化报告.md)。

## 重新构建

需要先把上游 checkout 到 `repo/`（本仓库不重复提交 82MB 的上游构建）：

```bash
git clone --depth 1 https://github.com/bedlender/Flamey-Web/ repo
python -m pip install UnityPy fonttools brotli pillow numpy
python tools/get_assets.py "repo/Build/2026-12-07_15-58-41-983.data.unityweb" work/raw   # 抽取文案与字体
python tools/dump.py "repo/Build/2026-12-07_15-58-41-983.data.unityweb" work              # 生成字符串清单
python tools/build_release.py        # 子集化字体 → 打补丁 → 重打包 → 组装 dist/
python tools/qa.py                   # 静态校验（覆盖/占位符/按键提示/漏翻/术语）
python tools/publish_local.py        # 把 dist/ 同步到仓库根目录（即发布目录）
```

构建脚本带有两道硬闸：**字形覆盖检查**（译文里任何字在源字体里缺失就构建失败）与**压缩回验**（带标记 Brotli 拼接后必须能完整解码，否则回退为未压缩数据）。

## 许可与署名

- 游戏本体、美术与音频 © Bit-Box-Studio；Web 构建归上游作者。本仓库只分发**汉化补丁产物**，不主张任何游戏素材版权。
- 中文像素字体 **Fusion Pixel Font** © TakWolf，SIL OFL 1.1；原版英文像素字体 **BoldPixels** © YukiPixels，CC BY-SA 4.0（已被替换，署名保留）。
- 完整第三方清单见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 已知限制

1. 游戏内「制作名单」条目是硬编码在 IL2CPP 元数据里的署名文本，不走文案表，保留英文原文。
2. 演示版后期面板（商店 / 星座 / 煤灰仔 / 火车）需较长游玩才解锁，未逐屏截图验收；文案与星座节点已完成翻译并通过静态校验与结构校验。
3. 汉化只替换文案 value，不动 key 与逻辑，玩家存档与进度完全兼容。
