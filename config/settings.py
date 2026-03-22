import os

# Paths
DATA_DIR = "data"
DOCUMENTS_DIR = os.path.join(DATA_DIR, "documents")
VECTOR_STORE_DIR = os.path.join(DATA_DIR, "vector_store")
CACHE_DB_PATH = os.path.join(DATA_DIR, "cache.db")

# RAG settings
CHUNK_SIZE = 500
TOP_K_CHUNKS = 3
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# History settings
MAX_HISTORY_PER_USER = 3

# Create directories
os.makedirs(DOCUMENTS_DIR, exist_ok=True)
os.makedirs(VECTOR_STORE_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)