from .base import BaseAgent


class Copywriter(BaseAgent):
    async def write_post(self, task: str, research: str) -> str:
        prompt = f"""Напиши готовый пост для социальных сетей на тему: "{task}"

Маркетинговый бриф (используй эти данные):
{research}

Структура поста:
- Цепляющий заголовок (до 10 слов)
- Основной текст (говори на языке аудитории, конкретика без воды, 3-5 абзацев)
- Призыв к действию

Отвечай на русском языке. Готовый пост:"""

        return await self.call(prompt)

    async def chat_direct(self, message: str) -> str:
        prompt = f"""Напиши готовый текст по запросу: "{message}"

Требования: цепляющий заголовок, основной текст, призыв к действию.
Отвечай на русском языке. Готовый текст:"""

        return await self.call(prompt)
