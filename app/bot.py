from telegram.ext import CommandHandler, MessageHandler, filters
from app.handlers import handle_ask, handle_help, handle_summarize, handle_message, handle_upload, initialize_handlers

def start_bot(application):
    # Initialize handlers after environment is loaded
    initialize_handlers()
    
    application.add_handler(CommandHandler("ask", handle_ask))
    application.add_handler(CommandHandler("help", handle_help))
    application.add_handler(CommandHandler("summarize", handle_summarize))
    application.add_handler(CommandHandler("upload", handle_upload))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))