import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from datetime import datetime
import json
import os

TOKEN = os.getenv("BOT_TOKEN")
DATA_FILE = "breaks.json"

if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        breaks_data = json.load(f)
else:
    breaks_data = {}

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(breaks_data, f, indent=4)

async def break_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Please provide break type: food, smoke, wc.\nExample: /breakstart food")
        return

    break_type = context.args[0].lower()
    if break_type not in ["food", "smoke", "wc"]:
        await update.message.reply_text("Invalid break type. Choose: food, smoke, wc.")
        return

    user = update.effective_user.username or update.effective_user.first_name
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    breaks_data[user] = breaks_data.get(user, []) + [{"type": break_type, "start": now, "end": None}]
    save_data()
    await update.message.reply_text(f"{user} started {break_type} break at {now}")

async def break_end(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.username or update.effective_user.first_name
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if user in breaks_data and breaks_data[user] and breaks_data[user][-1]["end"] is None:
        breaks_data[user][-1]["end"] = now
        save_data()
        await update.message.reply_text(f"{user} ended {breaks_data[user][-1]['type']} break at {now}")
    else:
        await update.message.reply_text("No active break found to end.")

async def report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not breaks_data:
        await update.message.reply_text("No break records yet.")
        return

    report_text = "Break Records:\n"
    for user, records in breaks_data.items():
        for rec in records:
            report_text += f"{user} - {rec['type'].capitalize()} | Start: {rec['start']} | End: {rec['end']}\n"
    await update.message.reply_text(report_text)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("breakstart", break_start))
app.add_handler(CommandHandler("breakend", break_end))
app.add_handler(CommandHandler("report", report))

app.run_polling()
