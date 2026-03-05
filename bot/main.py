import os
from pathlib import Path
from dotenv import load_dotenv
from telegram.ext import Application
from bot.handlers import register_handlers

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise SystemExit("BOT_TOKEN не задан. Скопируй .env.example в .env и укажи токен.")


def main() -> None:
    app = Application.builder().token(TOKEN).build()
    register_handlers(app)
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
