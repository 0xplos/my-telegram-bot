from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# قائمة أصناف الطعام
food_items = ["bread", "meat (beef)", "maet (cheken)", "potatos", "tomatos", "pickle", "cheese", "sauce", "wrapping paper"]

# متغير لحفظ العملية المختارة
user_data = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Add", callback_data="add"),
         InlineKeyboardButton("Remove", callback_data="remove")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Select the operation type:", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data in ["add", "remove"]:
        # حفظ العملية
        user_data[query.from_user.id] = {"action": query.data}
        # عرض قائمة الطعام
        keyboard = [[InlineKeyboardButton(item, callback_data=f"item_{item}")] for item in food_items]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("Select the item:", reply_markup=reply_markup)

    elif query.data.startswith("item_"):
        item = query.data.replace("item_", "")
        # حفظ الصنف
        user_data[query.from_user.id]["item"] = item
        await query.edit_message_text("Please put the number:")

        # الدخول بانتظار الرقم من المستخدم
        context.user_data["awaiting_number"] = True

async def number_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("awaiting_number"):
        try:
            number = int(update.message.text)
        except ValueError:
            await update.message.reply_text("Please enter a valid number!")
            return

        action = user_data[update.message.from_user.id]["action"]
        item = user_data[update.message.from_user.id]["item"]

        await update.message.reply_text(
            f"✅ {number} has been {action}ed to {item}."
        )

        # إنهاء وضع انتظار الرقم
        context.user_data["awaiting_number"] = False


def main():
    application = Application.builder().token("YOUR_TELEGRAM_BOT_TOKEN").build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, number_handler))

    application.run_polling()

if name == "__main__":
    main()