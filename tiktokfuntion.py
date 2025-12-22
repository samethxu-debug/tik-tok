import os
import uuid
import traceback
from yt_dlp import YoutubeDL
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = "8275473541:AAHx1MiqAAZTHTW9NoPhbS1gzpK-4E3U_EE"
TIMEOUT = 240  # 4 minutes
BASE_DIR = os.path.join(os.getcwd(), "tmp_tiktok")
os.makedirs(BASE_DIR, exist_ok=True)

# -------- /start --------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "TikTok Downloader Bot\n\n"
        " ផ្ញើ TikTok video link តែមួយ\n"
        "Bot នឹងទាញយក video ហើយផ្ញើ MP4 ត្រឡប់ទៅអ្នក"
    )

# -------- Download Single Video --------
def download_video(url: str) -> str:
    filename = f"{uuid.uuid4().hex}.mp4"
    outpath = os.path.join(BASE_DIR, filename)

    ydl_opts = {
        "format": "mp4",  # best mp4
        "outtmpl": outpath,
        "quiet": True,
        "socket_timeout": TIMEOUT,
    }

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    return outpath

# -------- Handle Message --------
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    await update.message.reply_text("កំពុងទាញយក video...")

    try:
        video_path = download_video(url)
        if os.path.exists(video_path):
            with open(video_path, "rb") as f:
                await update.message.reply_video(f)
            os.remove(video_path)
        else:
            await update.message.reply_text(" មិនអាចទាញយក video បាន")

    except Exception:
        traceback.print_exc()
        await update.message.reply_text(" មានបញ្ហាក្នុងការទាញយក video")

# -------- Main --------
def main():
    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .connect_timeout(TIMEOUT)
        .read_timeout(TIMEOUT)
        .write_timeout(TIMEOUT)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print(" Bot is running...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
