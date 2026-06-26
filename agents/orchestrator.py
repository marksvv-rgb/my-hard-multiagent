from typing import Callable, Awaitable

from .marketer import Marketer
from .copywriter import Copywriter
from .designer import Designer

StatusCallback = Callable[[str], Awaitable[None]]


class Orchestrator:
    def __init__(self):
        self.marketer = Marketer()
        self.copywriter = Copywriter()
        self.designer = Designer()

    async def run(self, task: str, on_status: StatusCallback | None = None) -> dict:
        results: dict = {}

        if on_status:
            await on_status("🔍 Маркетолог изучает тему и аудиторию...")
        results["research"] = await self.marketer.research(task)

        if on_status:
            await on_status("✍️ Копирайтер пишет текст...")
        results["text"] = await self.copywriter.write_post(task, results["research"])

        if on_status:
            await on_status("🎨 Дизайнер создает изображение...")
        try:
            image_url, image_prompt = await self.designer.design(task, results["research"])
            results["image_url"] = image_url
            results["image_prompt"] = image_prompt
        except Exception as e:
            results["image_error"] = str(e)

        return results
