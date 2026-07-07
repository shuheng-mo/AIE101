# AIE101 设计系统规范（内部归档）

> 内部技术文档，供未来回顾（spec §3 要求 `docs/design-system-spec.md` 存在）。
> 权威约束的**唯一真相来源**是仓库根的 `AGENTS.md`「Brand design system — non-negotiable rules」一节；本文件是它的展开归档，若两者冲突以 `AGENTS.md` 为准。

## 1. 品牌铁律（违反 = 真实回归，不是风格挑刺）

- **单一「Grape」紫色家族**（hue ~258–270°）。深夜紫为底，靠明度 / 饱和度分层，**绝不跳到蓝或粉**。亮色仅用于标题 / 标记：金 `#e7b64b`、纸白 `#f4f1fb`、同族亮紫 `#c4a8ff`。
- **克制优先于装饰**：1px 发丝线、**直角（`--radius: 0`）**、对齐网格。渐变只定情绪，信息由字体承载。
- **禁止**：卡通插画、手绘标签、圆角+阴影的「糖果」UI、**emoji**。图标 = 极简线条 / 抽象技术示意图。
- 字体：Space Grotesk（拉丁 / 数字，自托管可变）、Noto Sans SC（中文，标题 900）、JetBrains Mono（代码 / 标签）。全部自托管于 served `design-system/fonts/`。
- **字标是切面几何 SVG 字标，不是字体**（`logotype/aie101-wordmark-final.svg`；`aie101-icon-a1.svg` 是 ≤32px 衍生小图标）。旧的「A1 monogram + I-bar 读作 AI」构想**已废弃 / 移除，不得重新引入**。

## 2. 色板（`tokens/colors.json` 为机读镜像）

家族：Grape violet，hue 262–270°，单一家族。

**Ramp（明度阶梯，1000 最深 → 100 最浅）**

| Token | Hex | HSL（程序算出） | 语义角色 |
|---|---|---|---|
| grape-1000 | `#100819` | H268 S52 L6 | `bg-void` 页面最底 |
| grape-950 | `#150c26` | H261 S52 L10 | `bg-base` 页面底 |
| grape-900 | `#1b0f33` | H260 S55 L13 | `surface` |
| grape-800 | `#22123f` | H261 S56 L16 | `surface-raised` |
| grape-700 | `#2c1852` | H261 S55 L21 | |
| grape-600 | `#341a5e` | H263 S57 L24 | |
| grape-500 | `#4d2a86` | H263 S52 L35 | `border-strong` |
| grape-400 | `#6a45ad` | H261 S43 L47 | |
| grape-300 | `#8f6fd4` | H259 S54 L63 | |
| grape-200 | `#c4a8ff` | H259 S100 L83 | `text-accent` |
| grape-100 | `#e2d6ff` | H258 S100 L92 | |

**Accents**

| Token | Hex | HSL | 用途 |
|---|---|---|---|
| gold | `#e7b64b` | H41 S76 L60 | `text-gold`，标题 / 标记专用 |
| gold-deep | `#c8952b` | H41 S65 L48 | |
| paper | `#f4f1fb` | H258 S56 L96 | `text-strong` |
| paper-dim | `#b3a9d4` | H254 S33 L75 | `text-body` |
| paper-mute | `#8479a8` | H254 S21 L57 | `text-muted` |

**发丝线 / 渐变**：`line` / `line-soft` / `line-gold` 均为紫 / 金低透明度 rgba；`grad-cover`、`grad-panel` 为紫色径向+线性叠加，仅用于氛围。

## 3. Token 纪律 —— HSL 必须程序算出

- `tokens/*.css` 是人读 token；`colors.json` / `typography.json` 是机读镜像。
- **HSL 标注必须由 hex 程序计算，绝不手写**（本项目有注释色相偏离实际值的历史教训）。新增 / 改动色值时用 `colorsys`（Python）算出 HSL，同时写进 CSS 注释和 `colors.json`。**`colors.json` 的 HSL 以「计算结果」为权威。**
- `colors.json` 顶部已写明 `Do not hand-edit HSL`；改色板走「改 hex → 重算 HSL → 两处同写」的流程。

## 4. 字体（`tokens/typography.json`）

| 家族 | 栈 | 角色 | 文件 |
|---|---|---|---|
| display | `"Space Grotesk", system-ui` | 拉丁 / 数字，tracking −0.03em | `SpaceGrotesk-Variable.ttf`（~137KB）|
| cjk | `"Noto Sans SC", "PingFang SC"` | 中文标题 / 正文，标题 900，可变 100–900 | `NotoSansSC-Variable.ttf`（~4.1MB）|
| mono | `"JetBrains Mono", ui-monospace` | 代码 / 标签 / 期号 | `JetBrainsMono-{Regular,Medium,SemiBold,Bold,Italic}.ttf`（各 ~270KB）|

**Noto 子集**：`NotoSansSC-Variable.ttf` 是完整 17.7MB 可变字体的 **GB2312 子集（~4.1MB）**，压在 5MB 提交阈值下、覆盖几乎全部现代中文散文、保留权重轴（100–900）。若某篇文章需 GB2312 外的字，用 fonttools 扩字符集重新子集化（`pyftsubset --text-file=...`，去 hinting，留 `fvar`）。**单文件 >5MB 一律先暂停问用户**（`.gitignore` §4.3）。

字号 scale（px）：hero 78 / title 62 / h1 46 / h2 32 / h3 24 / lead 20 / body 16 / sm 14 / xs 12 / micro 11。行高：tight 1.02 / snug 1.15 / body 1.65。

## 5. 字标资产（`logotype/`）

| 文件 | 说明 |
|---|---|
| `aie101-wordmark-final.svg` | **唯一权威字标**，切面几何六字符字标 |
| `aie101-icon-a1.svg` | ≤32px 衍生小图标 |
| `aie101-wordmark-bg.svg` / `aie101-icon-bg.svg` | 带背景版本 |

字标是 SVG，**不是字体**；不允许在别处出现未经审核的替代版本。

## 6. 两份副本机制 & CSS 分层（关键，别搞混）

**权威源 vs 追踪副本：**

- **顶层 `design-system/`** = 权威源，但**已 gitignore（local-only）**，故意不进 remote。
- **`site/public/design-system/`** = git **唯一追踪**的那份，Astro 从这里静态 serve。fresh clone 上它**就是**设计系统。
- 在有源的机器上：改 `design-system/` 源 → `cp` 进 `site/public/design-system/`（AGENTS.md 有命令）。fresh clone 上（无源）：直接改 `site/public/design-system/`。
- `tokens/fonts.css` 里的 `@font-face url("../fonts/...")` 相对 served CSS 解析，所以 `public/` 下的目录树必须保持完整。

**CSS 两套机制（刻意为之）：**

1. `/design-system/styles.css` —— `<head>` 里 `<link>`（`BaseLayout.astro`）。从 `public/` 静态 serve（不打包，保证相对字体 URL 可解析）。定义 `@font-face` 和全部 CSS 自定义属性。
2. `site/src/styles/site.css` —— 在 `BaseLayout.astro` 里 `import`，交给 Astro 打包 / 加 hash。把 token 变成真正的元素样式。
3. `.astro` 组件内的 scoped `<style>` —— Astro 处理。

自定义属性解析与顺序无关，故（1）静态 serve + （2）打包可共存无冲突。
