import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from pdf2docx import Converter
from docx2pdf import convert as docx2pdf_convert

TOKEN = "8237436936:AAFUVNl3JdFRBJnL7Z3fqI43Hiosj78UqAw"
DIR = "files"
os.makedirs(DIR, exist_ok=True)

# ===== /start =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(" PDF ➜ DOCX", callback_data="pdf2docx")],
        [InlineKeyboardButton(" DOCX ➜ PDF", callback_data="docx2pdf")],
    ]
    await update.message.reply_text(
        "Choose convert type:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ===== Button =====
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    #  save user secret/state
    context.user_data["mode"] = query.data

    if query.data == "pdf2docx":
        await query.message.reply_text(" Send PDF file")
    else:
        await query.message.reply_text("Send DOCX file")

# ===== File Handler =====
async def file_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")

    if not mode:
        await update.message.reply_text(" Please press /start and choose convert type first")
        return

    doc = update.message.document
    name = doc.file_name.lower()

    file_path = os.path.join(DIR, doc.file_name)
    tg_file = await context.bot.get_file(doc.file_id)
    await tg_file.download_to_drive(file_path)

    # ===== PDF ➜ DOCX =====
    if mode == "pdf2docx" and name.endswith(".pdf"):
        out = file_path.replace(".pdf", ".docx")
        cv = Converter(file_path)
        cv.convert(out)
        cv.close()

    # ===== DOCX ➜ PDF =====
    elif mode == "docx2pdf" and name.endswith(".docx"):
        out = file_path.replace(".docx", ".pdf")
        docx2pdf_convert(file_path, out)

    else:
        await update.message.reply_text(" File type not match your selection")
        os.remove(file_path)
        return

    await update.message.reply_document(open(out, "rb"))

    os.remove(file_path)
    os.remove(out)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.Document.ALL, file_handler))
    print(" Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
