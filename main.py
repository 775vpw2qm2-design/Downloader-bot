import os
import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import yt_dlp

# Botingiz kaliti
TOKEN = '8435972220:AAF5K_MH3RirQDoBH6wQRB-30cvtw4Iy8zg'

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    chat_id = update.message.chat_id

    # 1. Havola yoki qidiruv matni ekanini aniqlash
    if text.startswith(('http://', 'https://')):
        await update.message.reply_text("Video yuklanmoqda, kuting... 📥")
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': 'downloads/%(title)s.%(ext)s',
            'noplaylist': True,
        }
        query = text
    else:
        await update.message.reply_text(f"🔎 '{text}' qidirilmoqda...")
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': 'downloads/%(title)s.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'default_search': 'ytsearch1',
            'noplaylist': True,
        }
        query = f"ytsearch1:{text}"

    try:
        # Fayllar uchun papka yaratish
        if not os.path.exists('downloads'):
            os.makedirs('downloads')

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(query, download=True)
            if 'entries' in info:
                info = info['entries'][0]
            
            file_path = ydl.prepare_filename(info)
            
            # Agar musiqa qidirilgan bo'lsa kengaytmani to'g'irlash
            if not text.startswith(('http://', 'https://')):
                file_path = file_path.rsplit('.', 1)[0] + ".mp3"

            # Telegramga yuborish
            with open(file_path, 'rb') as f:
                if text.startswith(('http://', 'https://')):
                    await context.bot.send_video(chat_id=chat_id, video=f, caption="Video tayyor! ✅")
                else:
                    await context.bot.send_audio(chat_id=chat_id, audio=f, caption="Musiqa topildi! 🎵")

            # Serverni tozalash
            os.remove(file_path)

    except Exception as e:
        await update.message.reply_text(f"Xatolik yuz berdi: {str(e)}")

def main():
    # Botni ishga tushirish
    app = Application.builder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("Bot ishlamoqda...")
    app.run_polling()

if __name__ == '__main__':
    main()
