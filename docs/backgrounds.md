# 背景图版权处理说明

## 结论先行

原 `ppt-brain` 生态中的 **21 张化学教学 PPT 背景图（bg01–bg21）不随本 GitHub 仓库分发**。仓库中不包含 `assets/backgrounds/img/`、`assets/backgrounds/originals/` 或任何一张原图、裁切图、拼图、总览图。

理由：**无法确认这些图片的著作权人及授权许可**。按「没把握就别放图」的原则处理。

## 核查记录

核查对象：原 `ppt-brain` 背景图库的 `assets/backgrounds/manifest.json` 与 `originals/`、`img/` 目录。

| 项目 | 实际情况 |
|---|---|
| 清单字段 | `version`、`name`、`created`、`owner`、`count`、`usage`、`original_note`、`items` |
| 每张图的元数据 | `id`、`file`、`name`、`original`、`size`、`aspect`、`tone`、`style`、`tags`、`roles`、`text_zone`、`text_color`、`accent`、`has_panel`、`has_text`、`watermark`、`luminance`、`dominant_colors`、`chem_fit`、`note` 等视觉 / 使用属性 |
| 是否记录版权信息 | **没有** `license`、`copyright`、`source`、`author`、`attribution` 或授权范围字段 |
| 原始文件 | `originals/` 下有 20 张 webp，来自用户上传素材；其中 `08.webp` 是带绿框与公众号水印的拼图（后裁成 bg09、bg10），`18.webp` 带「图片素材」水印（后裁出局部 bg21） |
| 加工后文件 | `img/` 下有 21 张 jpg，属于对上述素材的裁切 / 调色 / 拼接结果 |
| 可追溯性 | 仅凭仓库内文件，无法追溯到每张图的原始作者、发布平台与许可条款；带水印的原图也不能作为可自由分发的依据 |

因此，即使部分图片是「用户上传」，也不足以证明用户拥有再分发授权；带水印素材更不应进入公开仓库。

## 仓库中实际包含哪些图片

| 路径 | 来源 | 许可 |
|---|---|---|
| `docs/previews/01_reaction_rate.jpg`、`02_ethanol_acetic_acid.jpg`、`03_co2_properties.jpg` | 由 `pptbrain/builder.py` 生成的示例 `.pptx` 经 LibreOffice 渲染后的缩略总览 | 随本仓库代码一起以 MIT 许可提供；画面只含代码绘制的纯色块、线条、文字，不含任何第三方图片 |
| `examples/*/*.pptx` | 由 `pptbrain/builder.py` 生成 | MIT；不嵌入任何背景图片 |

除上述渲染缩略图外，仓库没有其他图片文件。

## 如果以后要重新加入背景图

建议先完成以下事项，再决定是否入库：

1. **补齐授权链**：为每张图记录 `source_url`、`author`、`license`（例如 CC0、CC BY 4.0、CC BY-NC 4.0、商业授权编号）、`license_url`、`downloaded_at` 与是否允许再分发 / 修改。
2. **排除不明来源与水印图**：无授权记录、带平台水印、来自未授权公众号 / 素材站的图片一律不进仓库；仅「仅供个人学习」的素材也不进开源仓库。
3. **区分许可类型**：CC BY 需要署名，CC BY-NC 不允许商业使用，ND 不允许修改；如果仓库采用 MIT，不代表图片也自动变成 MIT，应单独放在 `assets/backgrounds/` 并附 `LICENSES/` 说明。
4. **保留原始出处截图或链接**：在 `manifest.json` 中写明来源与核对日期，方便后续维护者复核。
5. **不确定就不放**：只要有一项无法确认，就不入库；可以在 README 中提示用户使用自己拍摄或有明确授权的图片。

## 对示例课件的影响

示例 `.pptx` 全部使用 `python-pptx` 原生形状和文字，版式不依赖任何背景图；字体仅声明「微软雅黑」和 Georgia，不打包字体文件。因此仓库不包含任何版权状态不明的图片或字体，MIT 许可可以清晰覆盖代码与示例产物。
