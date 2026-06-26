"""
Test mode — runs the bot with mock agent responses.
No Anthropic or OpenAI keys needed.
Tests: bot connection, topic routing, /setup, message flow.
"""
import logging
import asyncio

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from bot.router import get_role, register, ROLE_NAMES, ROLES
from config import TELEGRAM_BOT_TOKEN

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TEST_IMAGE_URL = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/PNG_transparency_demonstration_1.png/280px-PNG_transparency_demonstration_1.png"


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "TEST MODE активен. Агенты возвращают заглушки.\n\n"
        "Зарегистрируй темы командой /setup <роль>:\n"
        "/setup orchestrator\n"
        "/setup marketer\n"
        "/setup copywriter\n"
        "/setup designer"
    )


async def cmd_setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(f"Использование: /setup <роль>\nРоли: {', '.join(ROLES)}")
        return

    role = context.args[0].lower()
    thread_id = update.message.message_thread_id

    if register(thread_id, role):
        name = ROLE_NAMES.get(role, role)
        await update.message.reply_text(f"Тема зарегистрирована как: {name} (thread_id: {thread_id})")
    else:
        await update.message.reply_text(f"Неизвестная роль: {role}. Доступные: {', '.join(ROLES)}")


async def cmd_whoami(update: Update, context: ContextTypes.DEFAULT_TYPE):
    thread_id = update.message.message_thread_id
    role = get_role(thread_id)
    name = ROLE_NAMES.get(role, "не настроена") if role else "не настроена"
    await update.message.reply_text(f"Эта тема: {name} (thread_id: {thread_id})")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return

    thread_id = message.message_thread_id
    role = get_role(thread_id)

    if not role:
        await message.reply_text(
            f"Тема не настроена. Используй /setup <роль>\nДоступные: {', '.join(ROLES)}"
        )
        return

    task = message.text
    await context.bot.send_chat_action(chat_id=message.chat_id, action="typing")
    await asyncio.sleep(1)

    if role == "orchestrator":
        status = await message.reply_text("Запускаю команду...")
        await asyncio.sleep(1)
        await status.edit_text("🔍 Маркетолог изучает тему...")
        await asyncio.sleep(1)
        await status.edit_text("✍️ Копирайтер пишет текст...")
        await asyncio.sleep(1)
        await status.edit_text("🎨 Дизайнер создает изображение...")
        await asyncio.sleep(1)
        await status.delete()

        await message.reply_text(
            f"--- Маркетинговый бриф (MOCK) ---\n\n"
            f"Задача: {task}\n\n"
            "ЦА: предприниматели 30-45 лет\n"
            "Боли: нет времени, нужен быстрый результат\n"
            "Триггеры: экономия времени, конкурентное преимущество"
        )
        await message.reply_text(
            f"--- Текст поста (MOCK) ---\n\n"
            f"Устал делать всё вручную?\n\n"
            f"Тема запроса: {task}\n\n"
            "AI берёт на себя рутину — ты занимаешься стратегией.\n\n"
            "Подробнее → ссылка в описании"
        )
        await context.bot.send_photo(
            chat_id=message.chat_id,
            photo=TEST_IMAGE_URL,
            caption="Изображение (MOCK — реальное будет от DALL-E 3)",
            message_thread_id=thread_id,
        )
        await message.reply_text("Готово! (TEST MODE)")

    elif role == "marketer":
        await asyncio.sleep(1)
        await message.reply_text(
            f"MOCK-анализ для: {task}\n\n"
            "ЦА: активные пользователи 25-40 лет\n"
            "Тренд: рост спроса +34% за квартал\n"
            "Рекомендация: делать упор на быстрый результат"
        )

    elif role == "copywriter":
        await asyncio.sleep(1)
        await message.reply_text(
            f"MOCK-текст для: {task}\n\n"
            "Заголовок: Это меняет всё\n\n"
            "Текст: Представь, что задача решается сама...\n\n"
            "CTA: Попробуй бесплатно →"
        )

    elif role == "designer":
        await asyncio.sleep(1)
        await context.bot.send_photo(
            chat_id=message.chat_id,
            photo=TEST_IMAGE_URL,
            caption=f"MOCK-изображение для: {task}\n(реальное будет от DALL-E 3)",
            message_thread_id=thread_id,
        )


def main():
    if not TELEGRAM_BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN не задан в .env")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("setup", cmd_setup))
    app.add_handler(CommandHandler("whoami", cmd_whoami))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    logger.info("TEST MODE запущен. Ctrl+C для остановки.")
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
