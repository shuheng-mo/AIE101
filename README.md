# AIE101

**AIE101** 是一个面向中文 **AI 应用工程师**（区别于 ML 研究者）的独立深度技术内容专栏，
独立于作者的个人主站 [shuheng-mo.com](https://shuheng-mo.com)。这是一个**个人项目**，
不隶属于任何公司或组织。

本仓库承载专栏的技术载体：静态站点、品牌设计系统与内容管线。文章正文在别处创作、定稿后
以最终版 Markdown 收录进本仓库。

- 站点：<https://aie101.shuheng-mo.com>
- 技术栈：Astro 5 · 静态输出 · 默认零 JS · 自托管字体与设计系统

## 目录结构

克隆本仓库后你会看到：

| 路径 | 用途 |
|------|------|
| `site/` | Astro 站点源码（组件、布局、页面、内容集合） |
| `site/src/content/posts/` | 文章（Markdown），schema 见 `site/src/content.config.ts` |
| `site/public/design-system/` | **品牌设计系统**：设计 token（CSS + JSON 镜像）、自托管字体、字标 SVG。Astro 从这里静态提供；在克隆中，这份**就是**设计系统 |
| `docs/` | 技术规范归档（设计系统规范、分发/部署规范等） |

## 本地开发

```bash
cd site
npm install
npm run dev       # 本地开发服务器
npm run build     # 静态构建 → site/dist/
npm run preview   # 预览构建产物
```

站点当前**不需要任何运行时密钥**；`.env.example` 是空模板。

## 设计系统

单一「Grape」紫色家族、直角、发丝线、克制排版。约束的唯一真相来源是仓库根的
[`AGENTS.md`](./AGENTS.md)「Brand design system — non-negotiable rules」一节，
展开归档见 [`docs/design-system-spec.md`](./docs/design-system-spec.md)。

## 部署

静态构建产物部署到 Vercel，自定义域名 `aie101.shuheng-mo.com`（DNS 经 Cloudflare
CNAME 接入，DNS-only）。

## 许可

代码与内容分开授权：

- **代码**（站点、组件、构建配置、设计系统 token、工具）：**MIT**，见 [`LICENSE`](./LICENSE)。
- **文章内容**（`site/src/content/` 下正文及随文品牌资产）：**CC BY-NC-ND 4.0**
  （署名 · 非商业 · 禁止演绎），见 [`LICENSE-CONTENT.md`](./LICENSE-CONTENT.md)。

## 安全

- 站点无运行时密钥；任何密钥永不进入 git 历史。
- 本地 `gitleaks` pre-commit hook 拦截误提交的密钥（不在版本库内，克隆后需
  `brew install gitleaks` 并重装 hook）。转 public 后由 GitHub 原生 Secret Scanning
  与 Push Protection 接管。
