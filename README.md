<p align="center">
  <img src="./assets/social.png" alt="AIE101 — 面向 AI 应用工程师的深度技术专栏" width="100%">
</p>

# AIE101

面向中文 **AI 应用工程师**的深度技术专栏。把中文互联网的 AI 工程叙事，校准回行业前沿。

🔗 <https://aie101.shuheng-mo.com>

## 定位与内容线

本仓库只存放**网站与文章**（Astro 站点 + 内容管线），不托管工程实验源码。三条内容线：

| 线 | 内容 | 入口 |
| --- | --- | --- |
| 01 · Build in Public | 旗舰项目 BlackDog.ai 的真实研发公开：工程问题、技术决策、实验结果与失败案例，按 Season / Sprint 组织 | [路线图](https://aie101.shuheng-mo.com/roadmap/) |
| 02 · Engineering Research | 独立深度技术研究：源码阅读、论文解读、方案比较、Benchmark 与消融研究 | 随文章发布 |
| 03 · Quarterly Reports | 季度行业研究报告：学术、工程、叙事与招聘市场四维校准 | [季度报告](https://aie101.shuheng-mo.com/reports/) |

## 旗舰项目 BlackDog.ai

**BlackDog.ai** — *A Lifelong Exploration of Artificial Intelligence.*

一个持续演进的个人 AI 系统与开放工程实验室。通过 AIE101，公开探索从 Chat、Agent Harness 到 AI Infrastructure 与模型研究的全过程。

- 仓库：<https://github.com/shuheng-mo/blackdog.ai>
- 当前状态：Season 01《从对话到行动》· Sprint 0 · **Planned**（全部 Sprint 如实标记，无已发布内容）

工程实现、实验与复现入口都在 BlackDog.ai 仓库；本仓库不存放、也不镜像工程源码。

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

2026-12 战略重对齐前，本仓库曾在 `code/` 下公开季度报告 notebook 与 mini-swe-agent 实验（骨架已搭、实验未执行）。完整快照钉在 tag [`archive/pre-blackdog-2026-12`](https://github.com/shuheng-mo/AIE101/tree/archive/pre-blackdog-2026-12)：

- [2026 Q3 报告方法与数据公示 notebook](https://github.com/shuheng-mo/AIE101/tree/archive/pre-blackdog-2026-12/code/quarterly-report)（归档快照，不再维护；原始数据与 SHA-256 见 notebook 内说明）
- [Sprint 1 实验骨架（mini-swe-agent × SWE-bench Verified）](https://github.com/shuheng-mo/AIE101/tree/archive/pre-blackdog-2026-12/code/sprints)

旧实验虽未执行，其方法论仍是可复用的研究资产：控制变量、harness 消融、多模型对照、多次独立运行、实验 Manifest、置信区间、pass@k / pass^k、失败模式分类——未来由 BlackDog.ai 按真实研究问题重新采用。

---

<p align="center">
  <img src="./assets/banner.png" alt="AIE101 — 判断力 &gt; 热点 · NO HYPE · NO 101" width="100%">
</p>
