# AIE101

> ⚠️ **初版 README（开发笔记级）。** 仓库当前为 **Private**。转 Public 前必须按
> `docs/pre-public-checklist.md` 重写成对外可读的完整版本（spec §7.4）。

**AIE101** 是面向中文 AI 应用工程师的深度技术内容专栏，独立于个人主站
（shuheng-mo.com）。本仓库承载：内容管线、网站骨架（Astro）、品牌设计系统、首批文章。

## 目录

| 路径 | 用途 |
|------|------|
| `site/` | Astro 站点源码 |
| `design-system/` | 品牌设计系统权威源文件（tokens / logotype / fonts / assets） |
| `tools/` | 辅助脚本（内容同步等），与网站运行时分离 |
| `docs/` | 内部技术文档与 spec 归档 |

## 本地开发

```bash
cd site
npm install
npm run dev
```

密钥配置：复制 `.env.example` 为 `.env.local` 填入真实值（`.env.local` 不入库）。

## 安全

- Secret Scanning + Push Protection 已开启（spec §4.2）。
- 任何密钥永不进入 git 历史（spec §4.1）。
- 转 Public 前的强制检查清单见 `docs/pre-public-checklist.md`。
