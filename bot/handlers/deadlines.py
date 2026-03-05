import re
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from bot.storage import DeadlineStorage

ADD_PATTERN = re.compile(r"^\s*add\s+(.+?)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*(.*)$", re.DOTALL | re.IGNORECASE)
DEL_PATTERN = re.compile(r"^\s*del\s+(\d+)\s*$", re.IGNORECASE)
LIST_PATTERN = re.compile(r"^\s*list\s*$", re.IGNORECASE)


def _parse_date(s: str) -> bool:
    try:
        datetime.strptime(s, "%Y-%m-%d")
        return True
    except ValueError:
        return False


async def handle_add(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> bool:
    m = ADD_PATTERN.match(text.strip())
    if not m:
        return False
    subject, date_str, description = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
    if not _parse_date(date_str):
        await update.message.reply_text("Неверный формат даты. Используй YYYY-MM-DD.")
        return True
    store = DeadlineStorage(update.effective_user.id)
    store.add(subject, date_str, description)
    await update.message.reply_text(f"Добавлено: {subject} — {date_str}")
    return True


async def handle_list(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> bool:
    if not LIST_PATTERN.match(text.strip()):
        return False
    store = DeadlineStorage(update.effective_user.id)
    items = store.list_sorted()
    if not items:
        await update.message.reply_text("Дедлайнов пока нет.")
        return True
    lines = [f"{i}. {d['subject']} | {d['date']} | {d['description']}" for i, d in enumerate(items, 1)]
    await update.message.reply_text("\n".join(lines))
    return True


async def handle_del(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> bool:
    m = DEL_PATTERN.match(text.strip())
    if not m:
        return False
    num = int(m.group(1))
    store = DeadlineStorage(update.effective_user.id)
    entry = store.delete(num)
    if entry is None:
        await update.message.reply_text("Нет дедлайна с таким номером.")
    else:
        await update.message.reply_text(f"Удалено: {entry['subject']} — {entry['date']}")
    return True


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    text = update.message.text
    if await handle_list(update, context, text):
        return
    if await handle_add(update, context, text):
        return
    if await handle_del(update, context, text):
        return
    if text.strip().lower().startswith("add ") or text.strip().lower().startswith("del ") or text.strip().lower() == "list":
        await update.message.reply_text("Неверный формат. Напиши /start для инструкции.")


def register_deadlines(application):
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
