import sqlite3
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("TOKEN")

# قاعدة البيانات
conn = sqlite3.connect("roles.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS participants (
    user_id INTEGER PRIMARY KEY,
    name TEXT,
    done INTEGER DEFAULT 0
)
""")
conn.commit()

def keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📝 سجل اسمي", callback_data="register")],
        [InlineKeyboardButton("❌ احذف اسمي", callback_data="remove")],
        [InlineKeyboardButton("✅ قرأت", callback_data="done")],
        [InlineKeyboardButton("🔄 إعادة ضبط", callback_data="reset")]
    ])

def build_text():
    cursor.execute("SELECT name, done FROM participants")
    rows = cursor.fetchall()

    text = "📚 قائمة القراءة:\n\n"

    if not rows:
        return text + "لا يوجد طالبات مسجلات 🌸"

    for i, (name, done) in enumerate(rows, 1):
        mark = "✅ " if done else ""
        text += f"{i}- {mark}{name}\n"

    return text

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        build_text(),
        reply_markup=keyboard()
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    name = query.from_user.first_name

    if query.data == "register":
        cursor.execute(
            "INSERT OR IGNORE INTO participants (user_id, name) VALUES (?, ?)",
            (user_id, name)
        )
        conn.commit()

    elif query.data == "remove":
        cursor.execute("DELETE FROM participants WHERE user_id=?", (user_id,))
        conn.commit()

    elif query.data == "done":
        cursor.execute("UPDATE participants SET done=1 WHERE user_id=?", (user_id,))
        conn.commit()

    elif query.data == "reset":
        cursor.execute("DELETE FROM participants")
        conn.commit()

    await query.edit_message_text(
        build_text(),
        reply_markup=keyboard()
    )

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))

app.run_polling()