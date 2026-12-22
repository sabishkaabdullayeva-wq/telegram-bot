
import os
import asyncio
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from google import genai

BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not BOT_TOKEN or not GEMINI_API_KEY:
    raise RuntimeError("Bot token yoki Gemini API kaliti topilmadi")

client = genai.Client(api_key=GEMINI_API_KEY)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Men sizning AI yordamchingizman. "
        "Istalgan savolingizni yozing 😊"
    )


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message.text

    history = context.user_data.get("history", [])
    prompt = "\n".join(history[-10:]) + f"\nFoydalanuvchi: {message}"

    try:
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-3.8-flash",
            contents=prompt,
        )

        answer = response.text or "Javob olinmadi."

        history.extend([
            f"Foydalanuvchi: {message}",
            f"Yordamchi: {answer}",
        ])
        context.user_data["history"] = history[-20:]

        await update.message.reply_text(answer)

    except Exception:
        await update.message.reply_text(
            "Kechirasiz, hozir javob olishda xatolik yuz berdi."
        )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, chat)
    )

    print("Bot ishga tushdi!")
    app.run_polling()


if __name__ == "__main__":
    main()
