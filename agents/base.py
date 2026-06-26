import asyncio
import sys

_NPX = "npx.cmd" if sys.platform == "win32" else "npx"


class BaseAgent:
    async def call(self, prompt: str) -> str:
        proc = await asyncio.create_subprocess_exec(
            _NPX, "--yes", "@anthropic-ai/claude-code", "-p", prompt,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            err = stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"Claude CLI error: {err}")
        return stdout.decode("utf-8", errors="replace").strip()

    # kept for backwards compat — routes to call()
    async def chat(self, system: str, user_message: str, max_tokens: int = 4096) -> str:
        return await self.call(f"{system}\n\n{user_message}")
