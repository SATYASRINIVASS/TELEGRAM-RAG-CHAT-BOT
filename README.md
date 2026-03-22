# Mini-RAG Telegram Bot

A simple Telegram bot that answers questions about your PDF documents using RAG (Retrieval-Augmented Generation) technology.

## 🎯 What This Bot Does

- **Document Processing**: Automatically processes PDF files (local or from URLs)
- **Smart Search**: Uses AI embeddings to find relevant content in your documents
- **Question Answering**: Generates accurate answers using Groq's LLM based on document content
- **Conversation Memory**: Remembers your last 3 conversations
- **Smart Caching**: Caches responses to avoid reprocessing identical queries

## 🏗️ Architecture Overview

### Core Components

**1. RAG Pipeline (`app/rag_pipeline.py`)**
- **Purpose**: Main orchestrator that coordinates all RAG operations
- **What it does**:
  - Loads and processes PDF documents on startup
  - Splits documents into 500-character chunks for better retrieval
  - Generates embeddings for each chunk using sentence transformers
  - Stores embeddings in FAISS vector database
  - Processes user queries by finding relevant chunks and generating answers
- **Key Technologies**: Groq API (llama-3.1-8b-instant model), FAISS vector search

**2. PDF Loader (`app/pdf_loader.py`)**
- **Purpose**: Handles PDF text extraction from files and URLs
- **What it does**:
  - Loads PDFs from local file paths
  - Downloads and processes PDFs from URLs
  - Extracts text content using PyPDF library
  - Handles temporary file management for URL downloads
- **Key Technologies**: PyPDF, requests library

**3. Embedding Generator (`app/embeddings.py`)**
- **Purpose**: Converts text into numerical vectors for similarity search
- **What it does**:
  - Uses sentence-transformers model (all-MiniLM-L6-v2)
  - Converts text chunks and queries into 384-dimensional vectors
  - Enables semantic similarity matching
- **Key Technologies**: sentence-transformers, all-MiniLM-L6-v2 model

**4. Vector Store (`app/vector_store.py`)**
- **Purpose**: Stores and searches document embeddings efficiently
- **What it does**:
  - Uses FAISS (Facebook AI Similarity Search) for fast vector operations
  - Stores embeddings with associated metadata (document name, text chunk)
  - Performs cosine similarity search to find relevant content
  - Persists index and metadata to disk for reuse
- **Key Technologies**: FAISS, NumPy, pickle

**5. Cache Database (`app/cache_db.py`)**
- **Purpose**: Caches query responses to improve performance
- **What it does**:
  - Uses SQLite database for local storage
  - Caches query-response pairs with timestamps
  - Tracks processed documents to avoid reprocessing
  - Provides cache clearing functionality
- **Key Technologies**: SQLite, datetime

**6. History Manager (`app/history_manager.py`)**
- **Purpose**: Maintains conversation history per user
- **What it does**:
  - Stores last 3 interactions per user in memory
  - Provides conversation summaries
  - Manages user-specific conversation state
- **Key Technologies**: Python dictionaries, in-memory storage

**7. Telegram Handlers (`app/handlers.py`)**
- **Purpose**: Processes Telegram commands and user interactions
- **What it does**:
  - Handles `/ask` commands for questions
  - Handles `/upload` commands for PDF URLs
  - Manages `/help` and `/summarize` commands
  - Coordinates between Telegram API and RAG pipeline
- **Key Technologies**: python-telegram-bot library

**8. Bot Setup (`app/bot.py`)**
- **Purpose**: Configures Telegram bot command handlers
- **What it does**:
  - Registers all command handlers with Telegram application
  - Initializes RAG components after environment loading
- **Key Technologies**: python-telegram-bot

**9. Configuration (`config/settings.py`)**
- **Purpose**: Centralized configuration management
- **What it does**:
  - Defines file paths and directories
  - Sets RAG parameters (chunk size, top-k results)
  - Creates necessary directories automatically
- **Key Technologies**: Python os module

**10. Main Entry Point (`app.py`)**
- **Purpose**: Application startup and environment setup
- **What it does**:
  - Loads environment variables from .env file
  - Validates required API keys
  - Starts Telegram bot polling
- **Key Technologies**: python-dotenv, python-telegram-bot

## 🔄 How RAG Works in This Bot

### 1. Document Processing Flow
```
PDF File/URL → Text Extraction → Text Chunking → Embedding Generation → Vector Storage
```

### 2. Query Processing Flow
```
User Question → Query Embedding → Vector Search → Context Retrieval → LLM Generation → Answer
```

### 3. Detailed Process

**Document Indexing:**
1. PDF text is extracted using PyPDF
2. Text is split into 500-character chunks with word boundaries
3. Each chunk is converted to a 384-dimensional vector using sentence-transformers
4. Vectors are stored in FAISS index with metadata (document name, original text)

**Question Answering:**
1. User question is converted to the same 384-dimensional vector space
2. FAISS performs cosine similarity search to find top 3 most relevant chunks
3. Retrieved chunks are combined into context
4. Context + question is sent to Groq's LLM (llama-3.1-8b-instant)
5. LLM generates answer based only on provided context

## 📦 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- Telegram Bot Token (from @BotFather)
- Groq API Key (from console.groq.com)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

**What gets installed:**
- `python-telegram-bot`: Telegram Bot API wrapper
- `sentence-transformers`: AI embeddings model
- `faiss-cpu`: Vector similarity search engine
- `pypdf`: PDF text extraction
- `groq`: Groq API client for LLM
- `sqlite-utils`: SQLite database utilities
- `transformers`: Transformer model support
- `torch`: PyTorch for ML operations
- `python-dotenv`: Environment variable management

### Step 2: Environment Setup

Create a `.env` file in the project root:
```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
GROQ_API_KEY=your_groq_api_key_here
```

**How to get these keys:**

**Telegram Bot Token:**
1. Open Telegram and search for @BotFather
2. Send `/newbot` command
3. Follow instructions to create your bot
4. Copy the token provided

**Groq API Key:**
1. Visit https://console.groq.com/
2. Sign up for a free account
3. Navigate to API Keys section
4. Create a new API key and copy it

### Step 3: Add Documents (Optional)

Place PDF files in the `data/documents/` folder:
```
data/documents/
├── document1.pdf
├── document2.pdf
└── ...
```

The bot will automatically process these files on startup.

### Step 4: Run the Bot
```bash
python app.py
```

**What happens when you start:**
1. Environment variables are loaded and validated
2. Telegram application is created
3. RAG pipeline initializes:
   - Embedding model downloads (first time only)
   - Existing PDFs in documents folder are processed
   - Vector store and cache database are set up
4. Bot starts polling for messages

## 🤖 Bot Commands

### `/ask <question>`
Ask questions about your processed documents.

**Examples:**
- `/ask What is the main topic of the documents?`
- `/ask What are the financial highlights?`
- `/ask How does the payment system work?`

**What happens:**
1. Checks cache for identical previous queries
2. If not cached, generates embedding for your question
3. Searches vector store for most relevant document chunks
4. Sends context to Groq LLM for answer generation
5. Returns clean answer without source citations
6. Caches response for future identical queries

### `/upload <pdf_url>`
Process a PDF document from a URL.

**Examples:**
- `/upload https://example.com/report.pdf`
- `/upload https://arxiv.org/pdf/2301.00001.pdf`

**What happens:**
1. Downloads PDF from provided URL
2. Extracts text content
3. Splits into chunks and generates embeddings
4. Adds to vector store for future queries
5. Confirms successful processing

### `/help`
Shows available commands and usage instructions.

### `/summarize`
Displays your last 3 conversation interactions.

## 🗂️ Project Structure

```
genai-rag-bot/
├── app/                        # Main application code
│   ├── __init__.py            # Makes app a Python package
│   ├── bot.py                 # Telegram bot setup and command registration
│   ├── handlers.py            # Command handlers and user interaction logic
│   ├── rag_pipeline.py        # Core RAG processing and orchestration
│   ├── pdf_loader.py          # PDF text extraction (files and URLs)
│   ├── embeddings.py          # Text-to-vector conversion using AI models
│   ├── vector_store.py        # FAISS vector database operations
│   ├── cache_db.py            # SQLite caching system
│   └── history_manager.py     # User conversation history management
├── config/
│   └── settings.py            # Configuration constants and directory setup
├── data/                      # Data storage (auto-created)
│   ├── documents/             # Local PDF files
│   ├── vector_store/          # FAISS index and metadata
│   └── cache.db              # SQLite database
├── .env                       # Environment variables (create this)
├── app.py                     # Main entry point
├── requirements.txt           # Python dependencies
└── README.md                  # This documentation
```

## 🔧 Technical Details

### Embedding Model
- **Model**: sentence-transformers/all-MiniLM-L6-v2
- **Dimensions**: 384
- **Purpose**: Converts text to numerical vectors for similarity search
- **Performance**: Fast inference, good quality for general text

### Vector Database
- **Technology**: FAISS (Facebook AI Similarity Search)
- **Index Type**: IndexFlatIP (Inner Product for cosine similarity)
- **Storage**: Persistent to disk (faiss_index + metadata.pkl)

### LLM Integration
- **Provider**: Groq
- **Model**: llama-3.1-8b-instant
- **Max Tokens**: 200 (for concise answers)
- **Temperature**: 0.1 (for consistent, factual responses)

### Caching Strategy
- **Database**: SQLite
- **Cache Key**: Exact query text
- **Purpose**: Avoid reprocessing identical questions
- **Clearing**: Automatic on bot restart to ensure fresh responses

### Text Processing
- **Chunk Size**: 500 characters
- **Chunking Method**: Word-boundary aware splitting
- **Retrieval**: Top 3 most relevant chunks per query

## 🚀 Usage Examples

### Basic Document Q&A
```
User: /ask What are the key financial metrics?
Bot: The key financial metrics include total revenues of $179,465 thousand in 2024, $165,835 thousand in 2023, and $148,549 thousand in 2022. The gross margin percentages are 70% in 2024, 69% in 2023, and 68% in 2022.
```

### URL Document Processing
```
User: /upload https://example.com/annual-report.pdf
Bot: 📥 Downloading and processing PDF from URL...
Bot: ✅ PDF successfully downloaded and processed! You can now ask questions about it using /ask

User: /ask What is the company's revenue growth?
Bot: Based on the annual report, the company's revenue grew from $148.5M in 2022 to $165.8M in 2023 (11.6% growth) and further to $179.5M in 2024 (8.2% growth).
```

### Conversation History
```
User: /summarize
Bot: 📝 Last conversation summary:

1. Q: What are the key financial metrics?
The key financial metrics include total revenues of $179,465 thousand...

2. Q: What is the company's revenue growth?
Based on the annual report, the company's revenue grew from $148.5M...
```

## 🔍 Troubleshooting

### Bot Not Responding
- Check if bot token is correct in .env file
- Verify bot is running (should show "Bot is ready! Starting polling...")
- Check console for error messages

### No Documents Found
- Ensure PDFs are in `data/documents/` folder
- Restart bot after adding new documents
- Check console for PDF processing messages

### Groq API Errors
- Verify Groq API key is correct
- Check if you have API quota remaining
- Ensure internet connection is stable

### Poor Answer Quality
- Try more specific questions
- Ensure documents contain relevant information
- Check if document text extraction was successful (console logs)

## 🎯 Key Features Summary

✅ **Local PDF Processing**: Automatically processes PDFs in documents folder  
✅ **URL PDF Support**: Download and process PDFs from web URLs  
✅ **Smart Caching**: Avoids reprocessing identical queries  
✅ **Conversation Memory**: Remembers last 3 interactions per user  
✅ **Fast Search**: FAISS vector database for millisecond similarity search  
✅ **Clean Answers**: Returns only the answer without source citations  
✅ **Error Handling**: Robust error handling with user-friendly messages  
✅ **Persistent Storage**: Vector store and cache survive bot restarts  

This bot provides a complete RAG solution in under 500 lines of code, making it easy to understand, modify, and extend for your specific needs.