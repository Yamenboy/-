import os
import subprocess
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "שלום! שלח לי קובץ PDF או ePUB ואני אמיר אותו עבורך."
    )

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    file_name = document.file_name
    file_ext = os.path.splitext(file_name)[1].lower()

    if file_ext not in ['.pdf', '.epub']:
        await update.message.reply_text("אנא שלח קובץ PDF או ePUB בלבד.")
        return

    status_msg = await update.message.reply_text("מוריד את הקובץ...")

    os.makedirs("downloads", exist_ok=True)
    file = await context.bot.get_file(document.file_id)
    input_path = f"downloads/{file_name}"
    await file.download_to_drive(input_path)

    output_ext = '.epub' if file_ext == '.pdf' else '.pdf'
    output_filename = os.path.splitext(file_name)[0] + output_ext
    output_path = f"downloads/{output_filename}"

    await status_msg.edit_text("ממיר את הקובץ (זה עשוי לקחת כמה שניות)...")

    try:
        process = subprocess.run(
            ['ebook-convert', input_path, output_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        if process.returncode == 0 and os.path.exists(output_path):
            await status_msg.edit_text("הערמה הושלמה! מעלה את הקובץ...")
            with open(output_path, 'rb') as converted_file:
                await update.message.reply_document(document=converted_file, filename=output_filename)
            await status_msg.delete()
        else:
            await status_msg.edit_text("התרחשה שגיאה במהלך ההמרה. ודא שהקובץ תקין.")

    except Exception as e:
        await status_msg.edit_text(f"שגיאה במערכת: {str(e)}")

    if os.path.exists(input_path):
        os.remove(input_path)
    if os.path.exists(output_path):
        os.remove(output_path)

def main():
    if not TOKEN:
        print("Error: BOT_TOKEN environment variable not set.")
        return

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))

    print("הבוט פעיל וממתין לקבצים...")
    app.run_polling()

if __name__ == "__main__":
    main()
