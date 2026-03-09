import logging
import schedule
import time
import threading
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = "8764027172:AAE55t5KSphPvxfvIELeEjaNUCfAhLLEA68"

countdowns = {}
logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "Привет! Используй команду:\n/setdate ДД.ММ.ГГГГ Название\n\nНапример:\n/setdate 31.12.2025 Новый год\n\nКаждый день в 9:00 буду напоминать!"
    await update.message.reply_text(text)

async def setdate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if len(context.args) < 1:
        await update.message.reply_text("Пример: /setdate 31.12.2025 Новый год")
        return
    date_str = context.args[0]
    label = "Событие"
    if len(context.args) > 1:
        label = " ".join(context.args[1:])
    try:
        target_date = datetime.strptime(date_str, "%d.%m.%Y")
    except ValueError:
        await update.message.reply_text("Неверный формат. Используй ДД.ММ.ГГГГ")
        return
    countdowns[chat_id] = {"date": target_date, "label": label}
    days_left = (target_date - datetime.now()).days
    text = "Сохранено!\n" + label + ": " + target_date.strftime("%d.%m.%Y") + "\nОсталось: " + str(days_left) + " дн."
    await update.message.reply_text(text)

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in countdowns:
        await update.message.reply_text("Сначала задай дату: /setdate")
        return
    data = countdowns[chat_id]
    days_left = (data["date"] - datetime.now()).days
    if days_left > 0:
        msg = "До " + data["label"] + " осталось: " + str(days_left) + " дн."
    elif days_left == 0:
        msg = "Сегодня " + data["label"] + "!"
    else:
        msg = data["label"] + " прошло " + str(abs(days_left)) + " дн. назад."
    await update.message.reply_text(msg)

async def remove(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id in countdowns:
        del countdowns[chat_id]
        await update.message.reply_text("Напоминание удалено.")
    else:
        await update.message.reply_text("У тебя нет активных напоминаний.")

def send_daily_reminders(app):
    import asyncio
    for chat_id, data in list(countdowns.items()):
        days_left = (data["date"] - datetime.now()).days
        if days_left > 0:
            msg = "Доброе утро! До " + data["label"] + " осталось: " + str(days_left) + " дн."
        elif days_left == 0:
            msg = "Сегодня " + data["label"] + "!"
        else:
            msg = data["label"] + " прошло " + str(abs(days_left)) + " дн. назад."
        asyncio.run(app.bot.send_message(chat_id=chat_id, text=msg))

def run_scheduler(app):
    schedule.every().day.at("09:00").do(send_daily_reminders, app)
    while True:
        schedule.run_pending()
        time.sleep(60)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("setdate", setdate))
    app.add_handler(CommandHandler("check", check))
    app.add_handler(CommandHandler("remove", remove))
    threading.Thread(target=run_scheduler, args=(app,), daemon=True).start()
    print("Bot started!")
    app.run_polling()

if __name__ == "__main__":
    main()
