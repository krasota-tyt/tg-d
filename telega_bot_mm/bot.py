import logging
import random
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from telegram.error import ChatMigrated, TelegramError

# 🔑 Токен бота
TOKEN = "8504734618:AAFoucg0hfIoDtLE0MZXBftV6VkIIAM4Obw"

# 🔑 Початковий ID групи (старий, буде оновлений автоматично при міграції)
GROUP_ID = -5219038258

logging.basicConfig(level=logging.INFO)

# Кнопка для відправки контакту
contact_button = KeyboardButton(
    text="📱 Поділитися контактом",
    request_contact=True
)

keyboard = ReplyKeyboardMarkup(
    [[contact_button]],
    resize_keyboard=True,
    one_time_keyboard=True
)

# Список випадкових передбачень
predictions = [
    "Дуже скоро ти станеш мільйонером 💰✨",
    "Сьогодні на тебе чекає приємний сюрприз 🎁",
    "Незабаром зустрінеш людину, яка змінить твоє життя ❤️",
    "У тебе попереду великий успіх у справах 🚀",
    "Скоро ти знайдеш нове хобі, яке принесе радість 🎨",
    "На тебе чекає несподівана подорож 🌍",
    "Твоя креативність допоможе досягти нових вершин 🎯",
    "У найближчі дні ти отримаєш важливе повідомлення 📩",
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Стартова команда"""
    await update.message.reply_text(
        "Для використання бота необхідно пройти перевірку.\n"
        "Натисни кнопку нижче та поділися своїм контактом 👇",
        reply_markup=keyboard
    )

async def safe_send(bot, chat_id, text):
    """
    Відправка повідомлення з автоматичною обробкою міграції групи
    """
    try:
        await bot.send_message(chat_id=chat_id, text=text)
        return chat_id
    except ChatMigrated as e:
        # Новий chat_id після перетворення групи у супергрупу
        new_chat_id = e.new_chat_id
        await bot.send_message(chat_id=new_chat_id, text=text)
        return new_chat_id
    except TelegramError as e:
        print(f"Помилка Telegram: {e}")
        return chat_id

async def contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обробка отриманого контакту користувача"""
    global GROUP_ID  # дозволяє оновлювати ID групи при міграції

    user = update.message.from_user
    contact = update.message.contact

    now = datetime.now()
    formatted_time = now.strftime("%d.%m.%Y %H:%M:%S")

    # Текст для групи
    text = (
        f"📥 Новий користувач\n\n"
        f"👤 Ім'я: {user.first_name}\n"
        f"🔗 Username: @{user.username}\n"
        f"🆔 ID: {user.id}\n"
        f"📱 Телефон: {contact.phone_number}\n"
        f"⏰ Дата та час: {formatted_time}"
    )

    # Відправка в групу з автоматичним оновленням chat_id
    GROUP_ID = await safe_send(context.bot, GROUP_ID, text)

    # Випадкове передбачення користувачу
    prediction = random.choice(predictions)
    await update.message.reply_text(
        f"✅ Дякуємо! Перевірку пройдено.\n\n"
        f"🔮 Передбачення:\n{prediction}"
    )

def main():
    """Запуск бота"""
    app = ApplicationBuilder().token(TOKEN).build()

    # Обробники команд та повідомлень
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.CONTACT, contact_handler))

    print("Бот запущено...")
    app.run_polling()

if __name__ == "__main__":
    main()
