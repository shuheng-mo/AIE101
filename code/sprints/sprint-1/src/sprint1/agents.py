"""Harness variants that need code, not just config.

`mini-extra swebench` hard-codes `ProgressTrackingAgent` inside
`process_instance()`, so a config file cannot swap the agent class.
`sprint1.run` reads `sprint1.agent_class` from the harness YAML and patches
`minisweagent.run.benchmarks.swebench.ProgressTrackingAgent` with the class here.

Subclass ProgressTrackingAgent (not DefaultAgent) so the batch progress UI keeps working.
"""

from __future__ import annotations

from minisweagent.agents.default import AgentConfig
from minisweagent.run.benchmarks.utils.common import ProgressTrackingAgent


class CompressingAgentConfig(AgentConfig):
    compress_after_tokens: int = 32_000
    """Compress once the previous call's prompt_tokens exceed this."""
    keep_last_n: int = 6
    """Most recent observations kept verbatim; older ones are folded."""


class CompressingAgent(ProgressTrackingAgent):
    """实验组 B：上下文压缩。

    策略（最朴素的一版，先求可解释，再求聪明）：
    - 触发：上一次模型调用的 prompt_tokens 超过 compress_after_tokens；
    - 保留：system、首条任务消息、所有 assistant 消息（动作本身很短，丢了模型会重复做事）、
      最近 keep_last_n 条观察；
    - 折叠：更早的观察替换成一行占位，写明原长度和当时执行的命令。

    这里**改写的是发给模型的视图，不动 self.messages**，轨迹文件里仍是完整历史，
    分析时才能对比「模型看到了什么」和「实际发生了什么」。

    注意 KV cache：前缀一旦被改写，之后每一轮都是 cache miss。成本对比要把这一点算进去。
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, config_class=CompressingAgentConfig, **kwargs)
        self.n_compressions = 0

    def query(self) -> dict:
        # TODO(sprint1): 实现。骨架阶段与父类行为一致，保证 compress 组在实现前也能跑通流程。
        # 计划：
        #   1. 从 self.messages[-1]["extra"]["response"]["usage"]["prompt_tokens"] 读上一轮用量；
        #   2. 超阈值 → view = self._compressed_view()；
        #   3. 用 view 临时替换 self.messages 调 super().query()，再把新消息追加回完整历史；
        #   4. self.n_compressions += 1，serialize() 时写进 info，analyze 统计触发次数。
        return super().query()

    def _compressed_view(self) -> list[dict]:
        raise NotImplementedError

    def serialize(self, *extra_dicts) -> dict:
        return super().serialize({"info": {"n_compressions": self.n_compressions}}, *extra_dicts)
