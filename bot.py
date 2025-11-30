import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

# =============== НАСТРОЙКИ ===============
TOKEN = "8451329644:AAFDjihlodxHanXpc-VQ4ZGj0TRcsihRlCg"
ADMINS_CHAT_ID = -1003448809517
GROUP_INVITE_LINK = "https://t.me/+vHiZWXU1o1hjODJh"
# ========================================

logging.basicConfig(level=logging.INFO)

# Главное меню
MAIN_MENU = ReplyKeyboardMarkup(
    [
        ["Подать заявку"],
        ["Поддержка"]
    ],
    resize_keyboard=True
)

QUESTIONS = [
    "🔹 Введите ваш PUBG ID:",
    "🔹 Укажите ваш ник:",
    "🔹 Ваше имя:",
    "🔹 Сколько вам лет?",
    "🔹 Ваш Metro Royal KD:",
    "🔹 Опишите ваше понимание игры:",
    "🔹 Сколько времени готовы уделять?"
]

# Храним прогресс ответов
user_data = {}


# ================= ИГНОР ТЕГОВ И ОТВЕТОВ ==================
def should_ignore(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg:
        return False

    bot = context.bot

    # Игнор если сообщение — ответ боту
    if msg.reply_to_message and msg.reply_to_message.from_user.id == bot.id:
        return True

    # Игнор если тег @бота
    text = msg.text or ""
    if bot.username and bot.username.lower() in text.lower():
        return True

    return False
# ===========================================================


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if should_ignore(update, context):
        return

    await update.message.reply_text(
        "👋 Добро пожаловать! Выберите действие:",
        reply_markup=MAIN_MENU
    )


async def support_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if should_ignore(update, context):
        return

    if update.message.text == "Поддержка":
        await update.message.reply_text("📞 Поддержка: @zavik911")


async def start_application(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if should_ignore(update, context):
        return

    if update.message.text != "Подать заявку":
        return

    user_id = update.effective_user.id
    user_data[user_id] = {"step": 0, "answers": []}

    await update.message.reply_text(
        "✳ Начинаем подачу заявки.\n" + QUESTIONS[0]
    )


async def collect_answers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if should_ignore(update, context):
        return

    user_id = update.effective_user.id

    if user_id not in user_data:
        return

    step = user_data[user_id]["step"]
    answer = update.message.text

    user_data[user_id]["answers"].append(answer)

    if step + 1 < len(QUESTIONS):
        user_data[user_id]["step"] += 1
        await update.message.reply_text(QUESTIONS[step + 1])
        return

    # Все ответы собраны → Формируем заявку
    answers = user_data[user_id]["answers"]

    text = (
        f"📝 *Новая заявка:*\n\n"
        f"👤 *PUBG ID:* {answers[0]}\n"
        f"🎮 *Ник:* {answers[1]}\n"
        f"🙍 *Имя:* {answers[2]}\n"
        f"📅 *Возраст:* {answers[3]}\n"
        f"🔫 *Metro Royal KD:* {answers[4]}\n"
        f"🧠 *Понимание игры:*\n{answers[5]}\n\n"
        f"⏱ *Готов уделять:* {answers[6]}\n\n"
        f"ID пользователя: `{user_id}`"
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Принять", callback_data=f"accept_{user_id}"),
            InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_{user_id}")
        ]
    ])

    await context.bot.send_message(
        chat_id=ADMINS_CHAT_ID,
        text=text,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

    await update.message.reply_text(
        "✅ Ваша заявка отправлена. Ожидайте решения администрации.",
        reply_markup=MAIN_MENU
    )

    del user_data[user_id]


async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    action, user_id = query.data.split("_")
    user_id = int(user_id)

    if action == "accept":
        await context.bot.send_message(
            chat_id=user_id,
            text=f"🎉 Ваша заявка одобрена!\nВступайте в команду:\n{GROUP_INVITE_LINK}"
        )
        await query.edit_message_text("✔ Заявка *принята*.", parse_mode="Markdown")

    elif action == "reject":
        await context.bot.send_message(
            chat_id=user_id,
            text="❌ Ваша заявка отклонена."
        )
        await query.edit_message_text("✖ Заявка *отклонена*.", parse_mode="Markdown")


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Regex("Поддержка"), support_handler))
    app.add_handler(MessageHandler(filters.Regex("Подать заявку"), start_application))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, collect_answers))
    app.add_handler(CallbackQueryHandler(admin_callback))

    print("Bot started!")
    app.run_polling()


if __name__ == "__main__":
    main()
