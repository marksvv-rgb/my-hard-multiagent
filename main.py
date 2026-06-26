import logging

from telegram.ext import Application, CommandHandler, MessageHandler, filters

import config
from bot.handlers import cmd_start, cmd_setup, cmd_whoami, on_message

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main():
    config.validate()

    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("setup", cmd_setup))
    app.add_handler(CommandHandler("whoami", cmd_whoami))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    logger.info("Бот запущен. Ожидаю сообщения...")
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
