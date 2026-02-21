import telebot
import requests
import threading
import os
from flask import Flask

# ==========================================
TELEGRAM_BOT_TOKEN = '8368930153:AAG_SzPTVNQrXORCI79eMHCWqPZ2lF5YXYQ'
OPENROUTER_API_KEY = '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'
# ==========================================

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
user_memory = {}

def get_ai_response(chat_id, user_text):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    if chat_id not in user_memory:
        user_memory[chat_id] = [{"role": "system", "content": "شما یک دستیار هوشمند و دوستانه هستید."}]
    
    user_memory[chat_id].append({"role": "user", "content": user_text})
    
    if len(user_memory[chat_id]) > 11:
        user_memory[chat_id] = [user_memory[chat_id][0]] + user_memory[chat_id][-10:]
    
    data = {
        "model": "openrouter/free", 
        "messages": user_memory[chat_id]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        ai_message = response.json()['choices'][0]['message']['content']
        user_memory[chat_id].append({"role": "assistant", "content": ai_message})
        return ai_message
    except Exception as e:
        print(f"Error: {e}")
        user_memory[chat_id].pop()
        return "ارتباط با هوش مصنوعی قطع شد. لطفاً دوباره بپرس! 😔"

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "سلام! من به یک سرور جدید منتقل شدم و آماده‌ام. هر سوالی داری بپرس 🤖✨")

@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    msg = bot.reply_to(message, "در حال فکر کردن... 🤔")
    ai_reply = get_ai_response(message.chat.id, message.text)
    bot.edit_message_text(chat_id=message.chat.id, message_id=msg.message_id, text=ai_reply)

# --- بخش جدید: ساخت وب‌سرور برای زنده ماندن در هاست خارجی ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive and running perfectly!"

def run_bot():
    print("ربات روشن شد و به تلگرام متصل است...")
    bot.infinity_polling()

if __name__ == "__main__":
    # ربات را در یک پردازش موازی (Thread) اجرا می‌کنیم تا وب‌سرور قفل نشود
    threading.Thread(target=run_bot).start()
    
    # وب‌سرور را روی پورتی که سرور Render به ما می‌دهد روشن می‌کنیم
    port = int(os.environ.get('PORT', 8080))
    app.run(host="0.0.0.0", port=port)