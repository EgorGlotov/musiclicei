import os
from pathlib import Path

from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)


# Файл, куда складываем все треки
TRACKS_FILE = Path("tracks.txt")


def save_track(text: str, user: Update.effective_user) -> None:  # type: ignore[name-defined]
    """Сохраняем строку трека в файл."""
    TRACKS_FILE.parent.mkdir(parents=True, exist_ok=True)
    line = f"{user.id}\t{user.full_name}\t{text.strip()}\n"
    with TRACKS_FILE.open("a", encoding="utf-8") as f:
        f.write(line)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = [[KeyboardButton("📜 Общий список")]]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(
        "Привет! Отправь мне:\n"
        "• название трека и исполнителя (например: Imagine Dragons - Believer)\n"
        "или\n"
        "• ссылку на трек.\n\n"
        "Я всё сохраню, а кнопкой «📜 Общий список» или командой /list покажу общий список.",
        reply_markup=reply_markup,
    )


async def add_track(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обрабатываем любое текстовое сообщение (не команду) как трек."""
    if update.message is None or update.message.text is None:
        return

    text = update.message.text.strip()
    if not text:
        return

    user = update.effective_user
    if user is None:
        return

    save_track(text, user)
    await update.message.reply_text("Сохранил 👍")


async def list_tracks(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляем общий список всех сохранённых треков."""
    if not TRACKS_FILE.exists() or TRACKS_FILE.stat().st_size == 0:
        await update.message.reply_text("Список пока пуст.")
        return

    with TRACKS_FILE.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    # Формируем список без служебной информации (id, имя)
    tracks = [line.strip().split("\t", 2)[-1] for line in lines if line.strip()]
    text = "Общий список треков:\n\n" + "\n".join(f"{i+1}. {t}" for i, t in enumerate(tracks))

    # Телеграм ограничивает длину сообщения, поэтому при необходимости можно резать на части
    max_len = 3500
    for i in range(0, len(text), max_len):
        await update.message.reply_text(text[i : i + max_len])


def main() -> None:
    # Безопаснее всего задавать токен через переменную окружения TELEGRAM_BOT_TOKEN.
    token = "8641847265:AAFpvvYfy3Y4N8TrMbOPt8zCFJLx54npdWY"
    if not token:
        raise RuntimeError(
            "Не задан токен бота. Установи переменную окружения TELEGRAM_BOT_TOKEN "
            "или подставь свой токен в переменную token в коде."
        )

    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("list", list_tracks))
    # Нажатие красивой кнопки "📜 Общий список"
    app.add_handler(
        MessageHandler(
            filters.TEXT & filters.Regex(r"^📜 Общий список$"),
            list_tracks,
        )
    )
    # Любой текст, который не команда — считаем треком
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, add_track))

    print("Бот запущен. Нажми Ctrl+C для остановки.")
    app.run_polling()


if __name__ == "__main__":
    main()

