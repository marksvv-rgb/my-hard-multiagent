from .base import BaseAgent
from tools.web_search import search_web, format_results


class Marketer(BaseAgent):
    async def research(self, task: str) -> str:
        raw_results = search_web(task, max_results=5)
        formatted = format_results(raw_results)

        prompt = f"""Напиши подробный маркетинговый бриф для темы: "{task}"

Данные из интернета по этой теме:
{formatted}

Напиши бриф с такими разделами:
1. Целевая аудитория — кто эти люди, их возраст, профессия, боли, желания, страхи
2. Ключевые преимущества продукта/темы
3. Актуальные тренды в нише
4. Триггеры — что цепляет эту аудиторию, мотивирует к действию
5. Рекомендации копирайтеру — тон, структура, ключевые слова
6. Рекомендации дизайнеру — стиль, настроение, цвета

Отвечай на русском языке. Маркетинговый бриф:"""

        return await self.call(prompt)

    async def chat_direct(self, message: str) -> str:
        raw_results = search_web(message, max_results=3)
        formatted = format_results(raw_results)

        prompt = f"""Проведи маркетинговый анализ по запросу: "{message}"

Данные из интернета:
{formatted}

Напиши развёрнутый анализ на русском языке. Анализ:"""

        return await self.call(prompt)
