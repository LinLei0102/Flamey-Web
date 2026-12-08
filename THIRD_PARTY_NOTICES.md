# 第三方素材与许可

本仓库是 Flamey（Bit-Box-Studio 出品、bedlender 维护的官方 WebGL 构建）的**简体中文汉化复刻**。

## 原版游戏

- 游戏：Flamey © Bit-Box-Studio
- Web 构建上游：https://github.com/bedlender/Flamey-Web/
- 汉化基线 commit：`f6b74cc1dfe080f7522dac96d3d8a19a79533733`

## 音效 / 素材（沿用上游）

- **AMBPark_Winter.Late Evening.Snowy.Muffled City Background Noise 1_EM** — newlocknew，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，重命名并压缩用于本游戏。
  来源：https://freesound.org/people/newlocknew/sounds/883833/
- **BoldPixels** — Юки / YukiPixels（[@YukiPixels](https://linktr.ee/yukipixels)），[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，原字体未修改。
  原版作为游戏内英文像素字体使用；本汉化在运行时把该字体替换为下方中文字体，原字体署名保留。

## 汉化新增字体

- **Fusion Pixel Font 12px（缝合像素字体）** — TakWolf，[SIL Open Font License 1.1](fonts_src/OFL-fusion-pixel.txt)
  项目地址：https://github.com/TakWolf/fusion-pixel-font
  用途：替换游戏运行时字体（`boldpixels` 的 `m_FontData`），并按其 12px 设计网格在游戏原生 24px（2×）渲染下做像素级贴合。
- **Ark Pixel Font 12px（方舟像素字体）** — TakWolf，[SIL Open Font License 1.1](fonts_src/OFL-ark-pixel.txt)
  首版曾使用，因缺 9 个常用字（即廊搬概滚热燃缘遥）已弃用，许可证随仓库保留以备查。

## 汉化内容

汉化文本、构建脚本、文档由本仓库维护者编写，随本仓库一并提供；游戏本体与美术、音频资源版权归原作者所有。
