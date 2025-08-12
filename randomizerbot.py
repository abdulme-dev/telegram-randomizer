import random
import json
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import dotenv

dotenv.load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

DATA_FILE = "user_lists.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(user_lists, f)


user_lists = load_data()

# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    user_lists[user_id] = {"original": [], "current": []}
    save_data()
    await update.message.reply_text(
        "Send me up to 15 items (one per message). When ready, type 'start random'.\n"
        "-- you can use /clr to clear your list.\n"
        "-- you can use /slist to show your current list.\n"
        "-- you can use /soriginal to show your original list."
    )

# Add item
async def add_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    text = update.message.text.strip()

    if text.lower() == "start random":
        await start_random(update, context)
        return

    if user_id not in user_lists:
        user_lists[user_id] = {"original": [], "current": []}

    if len(user_lists[user_id]["original"]) >= 15:
        await update.message.reply_text("You already have 15 items. Type 'start random' to begin." )
        return

    user_lists[user_id]["original"].append(text)
    user_lists[user_id]["current"].append(text)
    save_data()
    await update.message.reply_text(f"Added: {text} (Total: {len(user_lists[user_id]['original'])})")

async def start_random(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    if user_id not in user_lists or not user_lists[user_id]["current"]:
        await update.message.reply_text("Your current list is empty. Add items first.")
        return

    choice = random.choice(user_lists[user_id]["current"])
    user_lists[user_id]["current"].remove(choice)
    save_data()
    await update.message.reply_text(f"Random choice: {choice}")

    if not user_lists[user_id]["current"]:
        await update.message.reply_text("All items have been chosen! Current list is now empty.")

async def show_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    if user_id not in user_lists or not user_lists[user_id]["current"]:
        await update.message.reply_text("Your current list is empty.")
        return

    list_text = "\n".join(f"{i+1}. {item}" for i, item in enumerate(user_lists[user_id]["current"]))
    await update.message.reply_text(f"Current list:\n{list_text}")

async def show_original(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    if user_id not in user_lists or not user_lists[user_id]["original"]:
        await update.message.reply_text("No original list found. Add items first.")
        return

    list_text = "\n".join(f"{i+1}. {item}" for i, item in enumerate(user_lists[user_id]["original"]))
    await update.message.reply_text(f"Original list (static):\n{list_text}")

async def clear_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    if user_id in user_lists:
        user_lists[user_id] = {"original": [], "current": []}
        save_data()
        await update.message.reply_text("Your list has been cleared.")
    else:
        await update.message.reply_text("Your list is already empty.")

# Main
def main():
    app = ApplicationBuilder().token(os.getenv("TELEGRAM_TOKEN")).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("slist", show_list))
    app.add_handler(CommandHandler("soriginal", show_original))
    app.add_handler(CommandHandler("clr", clear_list))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, add_item))

    app.run_polling()

if __name__ == "__main__":
    main()
