"""The whole agent loop, from scratch, in about sixty lines — for the 原理 section.

No mini-swe-agent here: the point is to see that an "agent" is a while-loop
around an LLM call and a subprocess. Each block is labelled with the
DefaultAgent method it corresponds to (minisweagent/agents/default.py, v2.4.6),
so the article can put the two side by side.

Usage (talks to any litellm model, runs commands in a *throwaway* directory):
    python -m sprint1.toy_loop --model deepseek/<id> --task "写一个 fizzbuzz.py 并运行它"

It executes whatever the model says in bash. Only run it in a sandbox dir.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import tempfile

SYSTEM = """You are a coding agent working in a bash shell.
Reply with your reasoning, then exactly ONE command in a ```bash block.
When the task is done, reply with the single command: echo TASK_DONE"""

BASH_BLOCK = re.compile(r"```bash\n(.*?)\n```", re.DOTALL)


def run(model: str, task: str, *, step_limit: int = 20, workdir: str | None = None) -> list[dict]:
    import litellm

    workdir = workdir or tempfile.mkdtemp(prefix="toy-loop-")
    # ── run(): 消息历史就是 agent 的全部「记忆」。开头两条：规矩 + 任务 ──
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]

    for step in range(step_limit):  # ── query(): step_limit 是最朴素的刹车 ──
        reply = litellm.completion(model=model, messages=messages).choices[0].message.content
        messages.append({"role": "assistant", "content": reply})

        # ── 模型的 _parse_actions(): 从自由文本里抠出动作。抠不出来 = FormatError ──
        actions = BASH_BLOCK.findall(reply or "")
        if len(actions) != 1:
            messages.append({"role": "user", "content": "Format error: give exactly one ```bash block."})
            continue
        command = actions[0].strip()
        if command == "echo TASK_DONE":  # ── 退出条件：模型自己说完了 ──
            break

        # ── execute_actions(): 环境就是一个 subprocess。没有沙箱，这就是 harness 要补的第一课 ──
        try:
            proc = subprocess.run(
                command, shell=True, cwd=workdir, capture_output=True, text=True, timeout=60
            )
            output, code = proc.stdout + proc.stderr, proc.returncode
        except subprocess.TimeoutExpired:
            output, code = "command timed out after 60s", -1

        # ── format_observation_messages(): 观察怎么喂回去，就是 Sprint 1 要改的那一处 ──
        if len(output) > 10_000:
            output = output[:5_000] + f"\n[... {len(output) - 10_000} chars elided ...]\n" + output[-5_000:]
        messages.append({"role": "user", "content": f"<returncode>{code}</returncode>\n<output>\n{output}\n</output>"})
        print(f"[step {step + 1}] $ {command}  → rc={code}")

    return messages


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="litellm model id, e.g. deepseek/<id>")
    ap.add_argument("--task", required=True)
    ap.add_argument("--step-limit", type=int, default=20)
    args = ap.parse_args()
    messages = run(args.model, args.task, step_limit=args.step_limit)
    print(f"done after {sum(m['role'] == 'assistant' for m in messages)} model calls")


if __name__ == "__main__":
    main()
