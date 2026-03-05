from telegram import Update
from telegram.ext import ContextTypes, CommandHandler

INSTRUCTION = """Добавить дедлайн:
add <предмет> | <дата YYYY-MM-DD> | <описание>

Пример: add История | 2026-02-20 | Реферат на 3 страницы

Список дедлайнов: list
Удалить: del <номер из списка>"""


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"Привет! Я помогу не забыть учебные дедлайны.\n\n{INSTRUCTION}")


def register_start(application):
    application.add_handler(CommandHandler("start", cmd_start))
