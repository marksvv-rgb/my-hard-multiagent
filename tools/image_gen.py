from openai import AsyncOpenAI
from config import OPENAI_API_KEY

_client = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    return _client


async def generate_image(prompt: str, size: str = "1024x1024") -> str:
    if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here":
        raise RuntimeError("OPENAI_API_KEY не задан — добавь ключ в .env для генерации изображений")
    client = get_client()
    response = await client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size=size,
        quality="standard",
        n=1,
    )
    return response.data[0].url
