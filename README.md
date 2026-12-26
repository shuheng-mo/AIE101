<p align="center">
  <img src="./assets/social.png" alt="AIE101 — 面向 AI 应用工程师的深度技术专栏" width="100%">
</p>

# AIE101

面向中文 **AI 应用工程师**的深度技术专栏。把中文互联网的 AI 工程叙事，校准回行业前沿。

🔗 <https://aie101.shuheng-mo.com>

## 定位与内容线

本仓库只存放**网站与文章**（Astro 站点 + 内容管线），不托管工程实验源码。两条内容线：

| 线 | 内容 | 入口 |
| --- | --- | --- |
| 01 · Engineering Research | 独立深度技术研究：源码阅读、论文解读、方案比较、Benchmark 与消融研究 | 随文章发布 |
| 02 · Quarterly Reports | 季度行业研究报告：学术、工程、叙事与招聘市场四维校准 | [季度报告](https://aie101.shuheng-mo.com/reports/) |

## 开发与发布

```bash
cd site && npm install && npm run dev
```

- `npm run build` 是验证门（frontmatter schema 类型检查 + 文章图片断链即失败）。
- 文章内容由 Obsidian vault 经 [`tools/content-sync/`](./tools/content-sync) 同步，详见 [`AGENTS.md`](./AGENTS.md)。

## 许可

- 代码：**MIT** — [`LICENSE`](./LICENSE)
- 文章内容：**CC BY-NC-ND 4.0** — [`LICENSE-CONTENT.md`](./LICENSE-CONTENT.md)

## 历史归档

2026-12 战略重对齐前，本仓库曾在 `code/` 下公开两类研究材料。完整快照钉在提交 [`e73f69a`](https://github.com/shuheng-mo/AIE101/tree/e73f69afc1f967419cb0d0050473b0d297f0d8ee)：

- [2026 Q3 报告方法与数据公示 notebook](https://github.com/shuheng-mo/AIE101/tree/e73f69afc1f967419cb0d0050473b0d297f0d8ee/code/quarterly-report)（正文每张图均在真实数据上重算过；归档快照，不再维护，原始数据与 SHA-256 见 notebook 内说明）
- [Sprint 1 实验骨架（mini-swe-agent × SWE-bench Verified）](https://github.com/shuheng-mo/AIE101/tree/e73f69afc1f967419cb0d0050473b0d297f0d8ee/code/sprints)（骨架已搭、实验未执行）

旧实验虽未执行，其方法论仍是可复用的研究资产：控制变量、harness 消融、多模型对照、多次独立运行、实验 Manifest、置信区间、pass@k / pass^k、失败模式分类。

---

<p align="center">
  <img src="./assets/banner.png" alt="AIE101 — 判断力 &gt; 热点 · NO HYPE · NO 101" width="100%">
</p>
