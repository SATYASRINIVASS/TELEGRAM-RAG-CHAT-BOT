from telegram import Update
from telegram.ext import ContextTypes
from app.rag_pipeline import RAGPipeline
from app.history_manager import HistoryManager
from app.cache_db import CacheDB

# Initialize these as None, will be set up when bot starts
rag = None
history = None
cache = None

def initialize_handlers():
    """Initialize handlers after environment variables are loaded"""
    global rag, history, cache
    print("Initializing RAG pipeline...")
    rag = RAGPipeline()
    print("Initializing history manager...")
    history = HistoryManager()
    print("Initializing cache database...")
    cache = CacheDB()
    
    # Clear cache to ensure fresh responses with current format
    print("Clearing all cache entries...")
    cache.clear_cache()
    
    print("All handlers initialized successfully!")

async def handle_ask(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username = update.effective_user.username or "Unknown"
    query = ' '.join(context.args) if context.args else ""
    
    print(f"Received /ask command from user {username} (ID: {user_id}): {query}")
    
    if not query:
        await update.message.reply_text("Please provide a question after /ask")
        return
    
    # Check cache first
    print("Checking cache for query...")
    cached_response = cache.get_cached_response(query)
    if cached_response:
        print(f"Found cached response: {cached_response[:100]}...")
        await update.message.reply_text(cached_response)
        history.add_message(user_id, f"Q: {query}", cached_response)
        return
    
    print("No cached response found, processing with RAG...")
    try:
        response = rag.process_query(query)
        print(f"RAG response: {response[:100]}...")
        cache.cache_response(query, response)
        history.add_message(user_id, f"Q: {query}", response)
        await update.message.reply_text(response)
    except Exception as e:
        print(f"Error in handle_ask: {e}")
        import traceback
        traceback.print_exc()
        await update.message.reply_text(f"Error processing query: {str(e)}")

async def handle_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.effective_user.username or "Unknown"
    print(f"Received /help command from user {username}")
    
    help_text = """
🤖 Mini-RAG Bot Commands:

/ask <question> - Ask a question about your documents
/upload <pdf_url> - Upload and process a PDF from URL
/help - Show this help message
/summarize - Summarize your last conversation

📁 Add PDF files to data/documents/ folder or use /upload command to process PDFs from URLs.
    """
    await update.message.reply_text(help_text)

async def handle_summarize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_history = history.get_user_history(user_id)
    
    if not user_history:
        await update.message.reply_text("No conversation history found.")
        return
    
    summary = "📝 Last conversation summary:\n\n"
    for i, (question, answer) in enumerate(user_history, 1):
        summary += f"{i}. {question}\n{answer}\n\n"
    
    await update.message.reply_text(summary)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Use /ask <question> to ask about your documents or /help for commands.")

async def handle_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    username = update.effective_user.username or "Unknown"
    url = ' '.join(context.args) if context.args else ""
    
    print(f"Received /upload command from user {username}: {url}")
    
    if not url:
        await update.message.reply_text("Please provide a PDF URL after /upload\nExample: /upload https://example.com/document.pdf")
        return
    
    if not url.startswith('http'):
        await update.message.reply_text("Please provide a valid URL starting with http:// or https://")
        return
    
    await update.message.reply_text("📥 Downloading and processing PDF from URL...")
    
    try:
        print(f"Starting to process URL: {url}")
        # Process PDF from URL
        success = rag.process_pdf_url(url)
        
        if success:
            await update.message.reply_text("✅ PDF successfully downloaded and processed! You can now ask questions about it using /ask")
        else:
            await update.message.reply_text("❌ Failed to process PDF from URL. Please check the URL and try again.")
            
    except Exception as e:
        print(f"Error in handle_upload: {e}")
        import traceback
        traceback.print_exc()
        await update.message.reply_text(f"❌ Error processing PDF: {str(e)}")