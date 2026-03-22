import os
from dotenv import load_dotenv
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from app.bot import start_bot

load_dotenv()

def main():
    print("Loading environment variables...")
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    groq_key = os.getenv('GROQ_API_KEY')
    
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN not found in environment variables")
    if not groq_key:
        raise ValueError("GROQ_API_KEY not found in environment variables")
    
    print("Creating Telegram application...")
    application = Application.builder().token(token).build()
    
    print("Setting up bot handlers...")
    start_bot(application)
    
    print("Bot is ready! Starting polling...")
    application.run_polling()

if __name__ == '__main__':
    main()