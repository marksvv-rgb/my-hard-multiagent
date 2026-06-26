from .base import BaseAgent
from tools.image_gen import generate_image


class Designer(BaseAgent):
    async def design(self, task: str, brief: str) -> tuple[str, str]:
        prompt = f"""Create a detailed DALL-E 3 image generation prompt for this marketing task: "{task}"

Marketing brief context:
{brief[:500]}

Write a detailed image prompt in English describing: visual style, composition, colors, mood, lighting, main subject.
The image should look professional and suitable for social media marketing.
Write only the image prompt, nothing else. Image prompt:"""

        image_prompt = await self.call(prompt)
        image_url = await generate_image(image_prompt)
        return image_url, image_prompt

    async def design_direct(self, message: str) -> tuple[str, str]:
        prompt = f"""Create a detailed DALL-E 3 image generation prompt for: "{message}"

Write a detailed image prompt in English describing: visual style, composition, colors, mood, lighting, main subject.
Write only the image prompt, nothing else. Image prompt:"""

        image_prompt = await self.call(prompt)
        image_url = await generate_image(image_prompt)
        return image_url, image_prompt
