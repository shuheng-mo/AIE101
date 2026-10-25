"""AIE101 Sprint 1 — Agent Loop：100 行里的 harness. See ../../README.md."""

from pathlib import Path

from dotenv import load_dotenv

# mini-swe-agent 只读它自己的全局 .env（~/Library/Application Support/mini-swe-agent/.env），
# 不读当前目录；这里把 sprint-1/.env 补上。override=False：shell 里显式 export 的值优先。
load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)
