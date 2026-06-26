import logging

from telegram import Update
from telegram.ext import ContextTypes

from bot.router import get_role, register, ROLE_NAMES, ROLES
from agents.orchestrator import Orchestrator
from agents.marketer import Marketer
from agents.copywriter import Copywriter
from agents.designer import Designer

logger = logging.getLogger(__name__)

_orchestrator = Orchestrator()
_marketer = Marketer()
_copywriter = Copywriter()
_designer = Designer()

TELEGRAM_MAX_LENGTH = 4000


def _split_text(text: str) -> list[str]:
    """Split long text into Telegram-safe chunks."""
    if len(text) <= TELEGRAM_MAX_LENGTH:
        return [text]
    parts = []
    while text:
        parts.append(text[:TELEGRAM_MAX_LENGTH])
        text = text[TELEGRAM_MAX_LENGTH:]
    return parts


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я — команда из 4 специалистов.\n\n"
        "Настройка:\n"
        "1. Создай 4 темы (Topics) в этой группе\n"
        "2. В каждой теме напиши команду /setup с нужной ролью:\n"
        "   /setup orchestrator\n"
        "   /setup marketer\n"
        "   /setup copywriter\n"
        "   /setup designer\n\n"
        "После настройки пиши задачи прямо в нужную тему!\n"
        "/whoami — узнать роль текущей темы"
    )


async def cmd_setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        roles_list = "\n".join(f"  /setup {r}" for r in ROLES)
        await update.message.reply_text(
            f"Укажи роль для этой темы:\n{roles_list}"
        )
        return

    role = context.args[0].lower()
    thread_id = update.message.message_thread_id

    if register(thread_id, role):
        name = ROLE_NAMES.get(role, role)
        await update.message.reply_text(
            f"Готово! Эта тема зарегистрирована как: {name}\n"
            f"(thread_id: {thread_id})"
        )
    else:
        await update.message.reply_text(
            f"Неизвестная роль: {role}\n"
            f"Доступные: {', '.join(ROLES)}"
        )


async def cmd_whoami(update: Update, context: ContextTypes.DEFAULT_TYPE):
    thread_id = update.message.message_thread_id
    role = get_role(thread_id)
    name = ROLE_NAMES.get(role, "не настроена") if role else "не настроена"
    await update.message.reply_text(
        f"Эта тема: {name}\n"
        f"thread_id: {thread_id}"
    )


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    if not message or not message.text:
        return

    thread_id = message.message_thread_id
    role = get_role(thread_id)

    if not role:
        await message.reply_text(
            "Эта тема не настроена.\n"
            f"Используй /setup <роль>. Доступные роли: {', '.join(ROLES)}"
        )
        return

    task = message.text

    await context.bot.send_chat_action(chat_id=message.chat_id, action="typing")

    try:
        if role == "orchestrator":
            await _handle_orchestrator(message, context, task, thread_id)
        elif role == "marketer":
            await _handle_marketer(message, task)
        elif role == "copywriter":
            await _handle_copywriter(message, task)
        elif role == "designer":
            await _handle_designer(message, context, task, thread_id)
    except Exception as e:
        logger.exception("Ошибка при обработке сообщения")
        await message.reply_text(f"Произошла ошибка: {e}")


async def _handle_orchestrator(message, context, task: str, thread_id):
    status = await message.reply_text("Запускаю команду...")

    async def update_status(text: str):
        await status.edit_text(text)
        await context.bot.send_chat_action(chat_id=message.chat_id, action="typing")

    results = await _orchestrator.run(task, on_status=update_status)
    await status.delete()

    # Research brief (truncated preview)
    brief_preview = results["research"]
    if len(brief_preview) > 800:
        brief_preview = brief_preview[:800] + "...\n[полный бриф скрыт]"
    await message.reply_text(f"--- Маркетинговый бриф ---\n\n{brief_preview}")

    # Copywriter text (may be long)
    for chunk in _split_text(f"--- Текст поста ---\n\n{results['text']}"):
        await message.reply_text(chunk)

    # Image
    if "image_url" in results:
        try:
            await context.bot.send_photo(
                chat_id=message.chat_id,
                photo=results["image_url"],
                caption="Изображение для поста",
                message_thread_id=thread_id,
            )
        except Exception as e:
            await message.reply_text(
                f"Изображение сгенерировано, но не удалось отправить: {e}\n"
                f"URL: {results['image_url']}"
            )
    elif "image_error" in results:
        await message.reply_text(f"Изображение не создано: {results['image_error']}")

    await message.reply_text("Готово! Все материалы подготовлены.")


async def _handle_marketer(message, task: str):
    status = await message.reply_text("Ищу информацию...")
    result = await _marketer.chat_direct(task)
    await status.delete()
    for chunk in _split_text(result):
        await message.reply_text(chunk)


async def _handle_copywriter(message, task: str):
    status = await message.reply_text("Пишу текст...")
    result = await _copywriter.chat_direct(task)
    await status.delete()
    for chunk in _split_text(result):
        await message.reply_text(chunk)


async def _handle_designer(message, context, task: str, thread_id):
    status = await message.reply_text("Создаю изображение...")
    image_url, prompt_used = await _designer.design_direct(task)
    await status.delete()
    caption = f"Промпт: {prompt_used[:900]}" if len(prompt_used) > 900 else f"Промпт: {prompt_used}"
    try:
        await context.bot.send_photo(
            chat_id=message.chat_id,
            photo=image_url,
            caption=caption,
            message_thread_id=thread_id,
        )
    except Exception as e:
        await message.reply_text(
            f"Изображение создано, но не удалось отправить: {e}\n"
            f"URL: {image_url}"
        )
