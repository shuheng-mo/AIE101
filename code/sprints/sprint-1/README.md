# Sprint 1 · Agent Loop：100 行里的 harness

> 兑现发刊词的预告：「从 Agent Loop 开始，进入 SWE-Agent 的世界」。
> 状态：**骨架已搭，实验未开始**。计划发布日期：2026-11-04。

## 目标公开

**学什么**：一个编码 agent 去掉所有包装后还剩什么。拿 [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent)（约 100 行的线性循环，工具只有 bash）当标本，把循环拆开看：消息历史、动作解析、执行环境、观察回填、刹车条件。

**为什么**：发刊词的论点是「harness 是应用层的技术含量」。如果这句话成立，那么在同一个模型上只改 harness 的一处，结果就应该明显变化；在同一个 harness 上换模型，失败的方式应该各不相同。这一期就是用实验检验这件事。

**这一期不做什么**：不做模型排行（发刊词：「不是模型发布测评」）。比的不是哪个模型更强，而是**同一个 harness 换模型，结果差多少、失败方式有什么不同**；以及**同一个模型改一处 harness，结果怎么变**。

**做到什么程度算完**：
- [ ] `toy_loop.py` 能从零跑通一个小任务，并且每一段都能和 `DefaultAgent` 对上号（文章「原理」部分的素材）
- [ ] 5 题冒烟：测出每个模型单题的成本和耗时，据此定正式子集的大小
- [ ] SWE-bench Verified 分层子集 × 2–3 个国产模型 × baseline，每个组合至少 3 次 attempt
- [ ] 一处 harness 改动（`truncate-2k`，有余量再加 `compress`）与 baseline 的配对对比
- [ ] 所有解决率都带 95% Wilson 区间，同时报告 pass@k 和 pass^k，harness 对比给出配对 bootstrap 区间
- [ ] 失败模式分类：从轨迹里归纳，不靠猜

## 实验矩阵

| | baseline | truncate-2k | compress |
|---|---|---|---|
| deepseek | ● | ● | ○ |
| glm | ● | ● | ○ |
| kimi | ● | ○ | ○ |

● 必做　○ 视预算

## 评测口径（从本期起所有 sprint 通用）

每次运行都会在 `runs/<model>/<harness>/attempt-<k>/manifest.json` 里记下：git SHA（以及工作区是否有未提交改动）、mini-swe-agent / litellm 版本、合并后配置的 sha256、模型名、数据集名和 HF revision、子集文件的 hash。文章里的每一个数字都要能追溯到其中一份 manifest。成功率**一律带置信区间**，不报裸百分比。

## 目录

```
configs/models/     每个模型一份：litellm 型号 + 采样温度（TODO：执行当天按官网填）
configs/harness/    baseline / truncate-2k / compress，叠加在内置 swebench.yaml 之上
configs/prices.yaml 每百万 token 单价，手抄官网并注明日期；成本由 analyze 自己算
src/sprint1/
  toy_loop.py       约 60 行从零写的循环，文章「原理」部分用
  agents.py         CompressingAgent（需要写代码的 harness 变体）
  sample.py         按 difficulty × repo 分层抽样，固定 seed
  run.py            统一入口：叠配置 → 注入 agent 类 → 调 mini-extra swebench → 写 manifest
  evaluate.py       判分：sb-cli 云端（默认）或本地 swebench harness，输出格式一致
  stats.py          Wilson 区间、pass@k、pass^k、配对 bootstrap
  analyze.py        汇总表、每轮上下文 token 曲线、harness 对比
data/               子集 id 清单（入库，用来复现）
runs/               原始轨迹（体积大，gitignore）
results/            判分结果、汇总表、图（入库）
```

## 复现

需要：[uv](https://docs.astral.sh/uv/)、Docker（SWE-bench 的执行镜像是 x86 的，Apple Silicon 上会走模拟）。

```bash
cd code/sprints/sprint-1
uv sync --extra dev
cp .env.example .env            # 填入各家 API key 和 SWEBENCH_API_KEY
uv run pytest                   # 统计函数自检

uv run python -m sprint1.sample --n 5 --seed 0 --out data/smoke-5.txt
uv run python -m sprint1.run --model deepseek --harness baseline --subset data/smoke-5.txt --dry-run
uv run python -m sprint1.run --model deepseek --harness baseline --subset data/smoke-5.txt
uv run python -m sprint1.evaluate runs/deepseek/baseline/attempt-1
uv run python -m sprint1.analyze summary
```

litellm 锁在 `<1.106`：1.106.x 缺少 `mcp` 模块，所有带工具的运行都会崩（mini-swe-agent issue #1003）。
