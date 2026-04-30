import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, CallbackQueryHandler

import os
TOKEN = os.getenv("8236101434:AAE4lJsQKu47q78hS5igIEzRCFYQpeuHDGM")

session = None
last_digit = 0
last_size = "small"
last_color = "red"

running = False

def calculate():
    global session, last_digit

    digits = [int(d) for d in str(session)[-3:]]
    s = sum(digits)

    score = (s + last_digit*2) % 10

    size = "small" if score <= 4 else "big"
    color = "green" if score % 2 == 0 else "red"

    if size == "small":
        d1 = score % 5
        d2 = (score + 2) % 5
    else:
        d1 = 5 + (score % 5)
        d2 = 5 + ((score + 2) % 5)

    nums = [d1, d2]

    confidence = 50 + ((score + s + last_digit) % 46)

    last_digit = d1

    return size, color, nums, confidence

# 🔁 LOOP
async def auto_loop(chat_id, context):
    global running, session

    while running:
        size, color, nums, conf = calculate()
        time_now = datetime.now().strftime("%H:%M:%S")

        await context.bot.send_message(
            chat_id=chat_id,
            text=f"⏰ {time_now}\nSession: {session}\nSize: {size}\nColor: {color}\nDigits: {nums}\nConfidence: {conf}%"
        )

        session += 1
        await asyncio.sleep(60)

# 🎛 BUTTON HANDLER
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global running

    query = update.callback_query
    await query.answer()

    if query.data == "start":
        if not running:
            running = True
            asyncio.create_task(auto_loop(query.message.chat.id, context))
            await query.edit_message_text("▶️ Started")

    elif query.data == "stop":
        running = False
        await query.edit_message_text("⏹ Stopped")

# 🧾 MESSAGE HANDLER
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global session, last_digit, last_size, last_color

    text = update.message.text.lower()

    if text.startswith("session"):
        lines = update.message.text.split("\n")

        for line in lines:
            if "session" in line.lower():
                session = int(line.split(":")[1].strip())
            elif "digit" in line.lower():
                last_digit = int(line.split(":")[1].strip())
            elif "size" in line.lower():
                last_size = line.split(":")[1].strip()
            elif "color" in line.lower():
                last_color = "green" if "green" in line else "red"

        size, color, nums, conf = calculate()

        keyboard = [
            [InlineKeyboardButton("▶️ Start", callback_data="start"),
             InlineKeyboardButton("⏹ Stop", callback_data="stop")]
        ]

        await update.message.reply_text(
            f"Session: {session}\nSize: {size}\nColor: {color}\nDigits: {nums}\nConfidence: {conf}%",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(MessageHandler(filters.TEXT, handle))
app.add_handler(CallbackQueryHandler(button))

app.run_polling()
