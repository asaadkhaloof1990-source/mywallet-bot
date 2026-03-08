import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import replicate
import requests
from io import BytesIO
from flask import Flask
import threading

app = Flask(__name__)

@app.route('/')
def home():
    return "بوت MyWallet يعمل!"

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
REPLICATE_API_TOKEN = os.environ.get('REPLICATE_API_TOKEN')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome = """
🎨 أهلاً بك في بوت MyWallet للصور!

✍️ أرسل أي وصف وسأرسمه لك خلال ثواني

مثال: "قط يرتدي نظارة شمسية"
    """
    await update.message.reply_text(welcome)

async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        prompt = update.message.text
        waiting = await update.message.reply_text("🖼 جاري الرسم... (15 ثانية)")
        
        output = replicate.run(
            "stability-ai/sdxl:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
            input={
                "prompt": prompt,
                "width": 768,
                "height": 768,
                "num_outputs": 1,
                "num_inference_steps": 25
            }
        )
        
        image_url = output[0]
        response = requests.get(image_url)
        img = BytesIO(response.content)
        
        await update.message.reply_photo(photo=img, caption=f"✅ تم: {prompt[:50]}...")
        await waiting.delete()
        
    except Exception as e:
        await update.message.reply_text("❌ خطأ: الرجاء المحاولة مرة أخرى")

def run_bot():
    app_bot = Application.builder().token(TELEGRAM_TOKEN).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, generate_image))
    print("✅ البوت شغال...")
    app_bot.run_polling()

def run_flask():
    app.run(host='0.0.0.0', port=10000)

if __name__ == '__main__':
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    run_bot()